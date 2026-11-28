import os
import sys
import glob
from PIL import Image
import numpy as np
import torch
import torch.nn.functional as F
import torchvision.transforms as T

PROJECT_ROOT = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system"
sys.path.insert(0, PROJECT_ROOT)

from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble, CLASS5_LABELS

def test_upgraded_engine():
    print("=" * 90)
    print("TESTING UPGRADED INFERENCE ENGINE (SMART ASPECT-RATIO + TTA)")
    print("=" * 90)

    base_engine = Investigational5ClassEnsemble()

    user_upload_dir = r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded"
    files = sorted(glob.glob(os.path.join(user_upload_dir, "*.*")), key=os.path.getmtime, reverse=True)[:15]
    files = [f for f in files if f.lower().endswith(('.jpg', '.png', '.jpeg'))]

    # Preprocessing with smart aspect preservation
    def upgraded_predict(pil_img: Image.Image, use_tta: bool = True):
        rgb_img = pil_img.convert("RGB")
        w, h = rgb_img.size
        ar = w / float(h)

        if ar > 1.15 or ar < 0.85:
            scale = 224.0 / max(w, h)
            nw, nh = max(1, int(w * scale)), max(1, int(h * scale))
            resized = rgb_img.resize((nw, nh), Image.Resampling.BILINEAR)
            padded = Image.new("RGB", (224, 224), (0, 0, 0))
            padded.paste(resized, ((224 - nw) // 2, (224 - nh) // 2))
            input_img = padded
        else:
            input_img = rgb_img

        t_orig = base_engine.transform(input_img).unsqueeze(0).to(base_engine.device)
        
        inputs = [t_orig]
        if use_tta:
            # Horizontal flip
            t_flip = torch.flip(t_orig, dims=[3])
            inputs.append(t_flip)

        with torch.no_grad():
            all_probs = []
            for inp in inputs:
                feat = base_engine.features(inp)
                pooled = torch.flatten(base_engine.avgpool(feat), 1)
                for (seed, fold), head in base_engine.heads.items():
                    logits = head(pooled)
                    probs = F.softmax(logits, dim=-1).cpu().numpy()[0]
                    all_probs.append(probs)

            ensemble_probs = np.mean(all_probs, axis=0)

        pred_idx = int(np.argmax(ensemble_probs))
        pred_class = CLASS5_LABELS[pred_idx]
        conf = float(ensemble_probs[pred_idx])
        return pred_class, conf, ensemble_probs

    print(f"\n{'Filename':<35} {'Size':<10} {'Current Baseline':<22} {'Upgraded Engine':<22}")
    print("-" * 90)

    for fp in files:
        fn = os.path.basename(fp)
        with Image.open(fp) as raw_im:
            r_base = base_engine.predict(raw_im)
            pred_up, conf_up, probs_up = upgraded_predict(raw_im, use_tta=True)

            base_str = f"{r_base['predicted_class']} ({r_base['confidence']*100:.1f}%)"
            up_str = f"{pred_up} ({conf_up*100:.1f}%)"
            size_str = f"{raw_im.size[0]}x{raw_im.size[1]}"

            print(f"{fn[:34]:<35} {size_str:<10} {base_str:<22} {up_str:<22}")

if __name__ == "__main__":
    test_upgraded_engine()
