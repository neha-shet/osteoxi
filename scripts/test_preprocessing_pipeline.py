import os
import cv2
import numpy as np
from PIL import Image

def crop_borders_and_text(img_np: np.ndarray) -> np.ndarray:
    """Crops dark borders and high-contrast peripheral text/markers."""
    if img_np.ndim == 3:
        gray = cv2.cvtColor(img_np, cv2.COLOR_RGB2GRAY)
    else:
        gray = img_np.copy()
        img_np = cv2.cvtColor(gray, cv2.COLOR_GRAY2RGB)

    h, w = gray.shape
    # 1. Detect active anatomical field (non-empty bounding box)
    # Background air is usually < 15 or > 240 if inverted
    thresh = cv2.threshold(gray, 15, 255, cv2.THRESH_BINARY)[1]
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if contours:
        c = max(contours, key=cv2.contourArea)
        x, y, cw, ch = cv2.boundingRect(c)
        # Only crop if valid bounding box contains at least 30% of image
        if cw > 0.3 * w and ch > 0.3 * h:
            # 2% margin padding
            pad_x = int(cw * 0.02)
            pad_y = int(ch * 0.02)
            x0 = max(0, x - pad_x)
            y0 = max(0, y - pad_y)
            x1 = min(w, x + cw + pad_x)
            y1 = min(h, y + ch + pad_y)
            img_np = img_np[y0:y1, x0:x1]
            gray = gray[y0:y1, x0:x1]

    # 2. Suppress high-contrast peripheral text markers (e.g. 'L', 'R', hospital stamps)
    # Marker mask: very bright pixels (> 245) in the outer 12% perimeter
    cur_h, cur_w = gray.shape
    border_mask = np.zeros_like(gray, dtype=bool)
    m_h, m_w = int(cur_h * 0.12), int(cur_w * 0.12)
    border_mask[:m_h, :] = True
    border_mask[-m_h:, :] = True
    border_mask[:, :m_w] = True
    border_mask[:, -m_w:] = True

    text_cand = (gray > 245) & border_mask
    if np.any(text_cand):
        # Inpaint or replace with median border intensity
        med_val = int(np.median(gray[border_mask & (gray < 200)])) if np.any(border_mask & (gray < 200)) else 0
        img_np[text_cand] = [med_val, med_val, med_val]

    return img_np

def normalize_polarity(img_np: np.ndarray) -> np.ndarray:
    """Normalizes radiographic polarity so bone is radiopaque (bright) and air is radiolucent (dark)."""
    if img_np.ndim == 3:
        gray = cv2.cvtColor(img_np, cv2.COLOR_RGB2GRAY)
    else:
        gray = img_np

    h, w = gray.shape
    # Check 4 corner regions (5x5 pixels)
    corners = [
        gray[:10, :10], gray[:10, -10:],
        gray[-10:, :10], gray[-10:, -10:]
    ]
    mean_corner = np.mean([np.mean(c) for c in corners])
    mean_center = np.mean(gray[h//4:3*h//4, w//4:3*w//4])

    # If corners are significantly brighter than center, radiograph is inverted (white air)
    if mean_corner > 140 and mean_corner > mean_center:
        img_np = 255 - img_np

    return img_np

def apply_clahe(img_np: np.ndarray, clip_limit: float = 2.0, tile_grid_size: tuple = (8, 8)) -> np.ndarray:
    """Applies Contrast Limited Adaptive Histogram Equalization (CLAHE)."""
    if img_np.ndim == 3:
        # Convert RGB to LAB, apply CLAHE to L channel
        lab = cv2.cvtColor(img_np, cv2.COLOR_RGB2LAB)
        l, a, b = cv2.split(lab)
        clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=tile_grid_size)
        l_clahe = clahe.apply(l)
        lab_clahe = cv2.merge((l_clahe, a, b))
        return cv2.cvtColor(lab_clahe, cv2.COLOR_LAB2RGB)
    else:
        clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=tile_grid_size)
        return clahe.apply(img_np)

print("Preprocessing functions defined successfully.", flush=True)

# Test on a real dataset image
test_p = "dataset/chondrosarcoma/IMG000001.png"
if os.path.exists(test_p):
    im = Image.open(test_p).convert("RGB")
    im_np = np.array(im)
    cropped = crop_borders_and_text(im_np)
    polarized = normalize_polarity(cropped)
    clahe_im = apply_clahe(polarized)
    print(f"Original shape: {im_np.shape}, Preprocessed shape: {clahe_im.shape}", flush=True)
    res_384 = cv2.resize(clahe_im, (384, 384), interpolation=cv2.INTER_LINEAR)
    print(f"Resized to 384x384: {res_384.shape}", flush=True)
