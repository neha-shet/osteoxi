"""
OsteoXAI Canonical Unified Preprocessing Module
Provides consistent, aspect-ratio preserving letterbox preprocessing and coordinate
mapping for Training, Validation, Testing, Inference, and Grad-CAM++ evaluation.
"""

import numpy as np
import torch
import torchvision.transforms.functional as TF
from PIL import Image
from typing import Tuple, Dict, Any, Union, List


def letterbox_image(
    image: Union[np.ndarray, Image.Image],
    target_size: int = 224,
    fill_value: float = 0.0
) -> Tuple[np.ndarray, Dict[str, Any]]:
    """
    Letterbox image preserving aspect ratio with centered padding.
    
    Args:
        image: Grayscale or RGB image (NumPy float32 in [0, 1] or uint8 in [0, 255], or PIL Image).
        target_size: Target square dimension (default 224).
        fill_value: Padding pixel value (default 0.0).
        
    Returns:
        padded_np: Grayscale float32 NumPy array of shape (target_size, target_size) in [0.0, 1.0].
        meta: Dictionary containing spatial transform parameters for inverse mapping.
    """
    if isinstance(image, Image.Image):
        gray_pil = image.convert("L")
        orig_w, orig_h = gray_pil.size
        img_np = np.array(gray_pil, dtype=np.float32) / 255.0
    elif isinstance(image, np.ndarray):
        if image.ndim == 3:
            if image.shape[2] == 1:
                img_np = image[:, :, 0].astype(np.float32)
            else:
                img_np = np.mean(image[:, :, :3], axis=2).astype(np.float32)
        else:
            img_np = image.astype(np.float32)

        if img_np.max() > 1.0:
            img_np = img_np / 255.0
        orig_h, orig_w = img_np.shape[:2]
    else:
        raise TypeError(f"Unsupported image type: {type(image)}")

    # Compute scale and padding dimensions
    scale = target_size / max(orig_h, orig_w)
    new_w = max(1, int(round(orig_w * scale)))
    new_h = max(1, int(round(orig_h * scale)))

    # Resize using high-quality bilinear interpolation
    pil_img = Image.fromarray((img_np * 255).astype(np.uint8))
    pil_resized = pil_img.resize((new_w, new_h), Image.Resampling.BILINEAR)
    resized_np = np.array(pil_resized, dtype=np.float32) / 255.0

    # Create padded square canvas
    pad_x = (target_size - new_w) // 2
    pad_y = (target_size - new_h) // 2

    padded_np = np.full((target_size, target_size), fill_value, dtype=np.float32)
    padded_np[pad_y:pad_y + new_h, pad_x:pad_x + new_w] = resized_np

    meta = {
        "orig_h": orig_h,
        "orig_w": orig_w,
        "orig_shape": (orig_h, orig_w),
        "target_size": target_size,
        "scale": scale,
        "new_h": new_h,
        "new_w": new_w,
        "pad_x": pad_x,
        "pad_y": pad_y
    }

    return padded_np, meta


def preprocess_xray_tensor(
    image: Union[np.ndarray, Image.Image],
    target_size: int = 224,
    device: Union[torch.device, str] = "cpu"
) -> Tuple[torch.Tensor, np.ndarray, Dict[str, Any]]:
    """
    Standard canonical preprocessing pipeline for PyTorch vision models.
    Produces both a 3-channel normalized PyTorch tensor [1, 3, target_size, target_size]
    and a 2D grayscale NumPy array [target_size, target_size].
    """
    padded_np, meta = letterbox_image(image, target_size=target_size)

    # 3-channel RGB tensor for EfficientNet-B0
    rgb_np = np.stack([padded_np, padded_np, padded_np], axis=0) # [3, H, W]
    tensor = torch.from_numpy(rgb_np).float().unsqueeze(0) # [1, 3, H, W]

    # Standard ImageNet normalization matching pretrained backbone weights
    mean = torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1)
    std = torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1)
    norm_tensor = (tensor - mean) / std

    if isinstance(device, str):
        device = torch.device(device)
    norm_tensor = norm_tensor.to(device)

    return norm_tensor, padded_np, meta


def unpad_cam_to_original(
    cam: np.ndarray,
    meta: Dict[str, Any]
) -> np.ndarray:
    """
    Invert letterbox padding and resize CAM activation map back to original X-ray dimensions.
    
    Args:
        cam: 2D activation array of shape (target_size, target_size).
        meta: Transform metadata returned by letterbox_image / preprocess_xray_tensor.
        
    Returns:
        unpadded_cam: 2D float32 array of shape (orig_h, orig_w) in [0.0, 1.0].
    """
    orig_h = meta["orig_h"]
    orig_w = meta["orig_w"]
    pad_x = meta["pad_x"]
    pad_y = meta["pad_y"]
    new_h = meta["new_h"]
    new_w = meta["new_w"]

    # 1. Crop valid unpadded region
    cropped = cam[pad_y:pad_y + new_h, pad_x:pad_x + new_w]
    if cropped.size == 0:
        return np.zeros((orig_h, orig_w), dtype=np.float32)

    # 2. Resize to original image resolution
    pil_cam = Image.fromarray((np.clip(cropped, 0.0, 1.0) * 255).astype(np.uint8))
    pil_orig = pil_cam.resize((orig_w, orig_h), Image.Resampling.BILINEAR)
    orig_cam = np.array(pil_orig, dtype=np.float32) / 255.0

    return np.clip(orig_cam, 0.0, 1.0)


def map_polygon_to_preprocessed(
    points: List[List[float]],
    meta: Dict[str, Any]
) -> List[Tuple[float, float]]:
    """
    Map ground-truth polygon coordinates from original image space to letterboxed preprocessed space.
    """
    scale = meta["scale"]
    pad_x = meta["pad_x"]
    pad_y = meta["pad_y"]

    mapped_points = []
    for pt in points:
        x, y = pt[0], pt[1]
        mx = x * scale + pad_x
        my = y * scale + pad_y
        mapped_points.append((mx, my))

    return mapped_points
