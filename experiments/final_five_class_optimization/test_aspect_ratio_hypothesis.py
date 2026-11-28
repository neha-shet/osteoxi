import os
import sys
import glob
import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image
import torchvision.transforms as T

PROJECT_ROOT = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system"
sys.path.insert(0, PROJECT_ROOT)

from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble, CLASS5_LABELS

def letterbox_preserve_aspect(pil_img: Image.Image, target_size: int = 224) -> Image.Image:
    """Pad to square with edge/mirror reflection or constant to avoid aspect distortion."""
    w, h = pil_img.size
    scale = target_size / max(w, h)
    nw, nh = max(1, int(w * scale)), max(1, int(h * scale))
    resized = pil_img.resize((nw, nh), Image.Resampling.BILINEAR)
    
    # Pad to square
    new_im = Image.new("RGB", (target_size, target_size), (0, 0, 0))
    paste_x = (target_size - nw) // 2
    paste_y = (target_size - nh) // 2
    new_im.paste(resized, (paste_x, paste_y))
    return new_im

def center_crop_square(pil_img: Image.Image, target_size: int = 224) -> Image.Image:
    """Crop square from center to avoid squashing."""
    w, h = pil_img.size
    min_dim = min(w, h)
    left = (w - min_dim) // 2
    top = (h - min_dim) // 2
    cropped = pil_img.crop((left, top, left + min_dim, top + min_dim))
    return cropped.resize((target_size, target_size), Image.Resampling.BILINEAR)

def main():
    print("=" * 80, flush=True)
    print("TESTING ASPECT-RATIO IMPACT ON USER'S EWING-BIASED UPLOADS", flush=True)
    print("=" * 80, flush=True)

    engine = Investigational5ClassEnsemble()
    user_upload_dir = r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded"

    test_files = [
        "media_1791618673700_52d6691b.jpg",
        "media_1791578670694_b015bc49.png",
        "media_1791571242384_15d4c228.jpg",
        "media_1791565337095_50137fdb.jpg",
        "media_1791555248475_70f4d8dc.jpg"
    ]

    for fn in test_files:
        fp = os.path.join(user_upload_dir, fn)
        if not os.path.exists(fp): continue
        with Image.open(fp) as raw_im:
            print(f"\n--- Analyzing {fn} (Original Size = {raw_im.size}) ---", flush=True)
            
            # 1. Default Squashed Resize (224x224)
            res_squashed = engine.predict(raw_im)
            p_sq = res_squashed["probabilities"]
            print(f"  A. Direct Squash (224x224) : Pred={res_squashed['predicted_class']:<14} (Conf={res_squashed['confidence']*100:.1f}%) | Normal={p_sq['normal']*100:.1f}%, Benign={p_sq['benign']*100:.1f}%, Osteo={p_sq['osteosarcoma']*100:.1f}%, Ewing={p_sq['ewing']*100:.1f}%, Chondro={p_sq['chondrosarcoma']*100:.1f}%")

            # 2. Letterboxed (Padded)
            im_lb = letterbox_preserve_aspect(raw_im, 224)
            res_lb = engine.predict(im_lb)
            p_lb = res_lb["probabilities"]
            print(f"  B. Letterbox Pad (224x224) : Pred={res_lb['predicted_class']:<14} (Conf={res_lb['confidence']*100:.1f}%) | Normal={p_lb['normal']*100:.1f}%, Benign={p_lb['benign']*100:.1f}%, Osteo={p_lb['osteosarcoma']*100:.1f}%, Ewing={p_lb['ewing']*100:.1f}%, Chondro={p_lb['chondrosarcoma']*100:.1f}%")

            # 3. Center Crop Square
            im_crop = center_crop_square(raw_im, 224)
            res_crop = engine.predict(im_crop)
            p_cr = res_crop["probabilities"]
            print(f"  C. Center Crop   (224x224) : Pred={res_crop['predicted_class']:<14} (Conf={res_crop['confidence']*100:.1f}%) | Normal={p_cr['normal']*100:.1f}%, Benign={p_cr['benign']*100:.1f}%, Osteo={p_cr['osteosarcoma']*100:.1f}%, Ewing={p_cr['ewing']*100:.1f}%, Chondro={p_cr['chondrosarcoma']*100:.1f}%")

if __name__ == "__main__":
    main()
