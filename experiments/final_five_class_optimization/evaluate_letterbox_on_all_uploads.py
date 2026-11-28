import os
import sys
import glob
import numpy as np
import torch
from PIL import Image

PROJECT_ROOT = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system"
sys.path.insert(0, PROJECT_ROOT)

from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble, CLASS5_LABELS

def letterbox_pad(pil_img: Image.Image, target_size: int = 224) -> Image.Image:
    """Resize preserving aspect ratio and pad to square."""
    w, h = pil_img.size
    scale = target_size / max(w, h)
    nw, nh = max(1, int(w * scale)), max(1, int(h * scale))
    resized = pil_img.resize((nw, nh), Image.Resampling.BILINEAR)
    new_im = Image.new("RGB", (target_size, target_size), (0, 0, 0))
    new_im.paste(resized, ((target_size - nw) // 2, (target_size - nh) // 2))
    return new_im

def main():
    engine = Investigational5ClassEnsemble()
    user_upload_dir = r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded"
    files = sorted(glob.glob(os.path.join(user_upload_dir, "*.*")), key=os.path.getmtime, reverse=True)[:15]
    files = [f for f in files if f.lower().endswith(('.jpg', '.png', '.jpeg'))]

    print("=" * 95)
    print(f"{'Filename':<35} {'Size':<12} {'Direct Squash (Current)':<24} {'Letterbox (Aspect-Preserved)':<24}")
    print("=" * 95)

    for fp in files:
        fn = os.path.basename(fp)
        with Image.open(fp) as raw_im:
            res_sq = engine.predict(raw_im)
            im_lb = letterbox_pad(raw_im, 224)
            res_lb = engine.predict(im_lb)

            sq_str = f"{res_sq['predicted_class']} ({res_sq['confidence']*100:.1f}%)"
            lb_str = f"{res_lb['predicted_class']} ({res_lb['confidence']*100:.1f}%)"
            size_str = f"{raw_im.size[0]}x{raw_im.size[1]}"

            print(f"{fn[:34]:<35} {size_str:<12} {sq_str:<24} {lb_str:<24}")

if __name__ == "__main__":
    main()
