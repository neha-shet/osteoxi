import os
import sys
import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image
import cv2

PROJECT_ROOT = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system"
sys.path.insert(0, PROJECT_ROOT)

from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble, CLASS5_LABELS

def letterbox_image(pil_img: Image.Image, target_size: int = 224) -> Image.Image:
    """Resize image preserving aspect ratio with black padding."""
    w, h = pil_img.size
    scale = target_size / max(w, h)
    nw, nh = int(w * scale), int(h * scale)
    resized = pil_img.resize((nw, nh), Image.Resampling.BILINEAR)
    new_im = Image.new("RGB", (target_size, target_size), (0, 0, 0))
    new_im.paste(resized, ((target_size - nw) // 2, (target_size - nh) // 2))
    return new_im

def preprocess_clinical(pil_img: Image.Image, target_size: int = 224) -> Image.Image:
    """Applies crop, text suppression, CLAHE, and letterbox."""
    img_np = np.array(pil_img.convert("RGB"))
    gray = cv2.cvtColor(img_np, cv2.COLOR_RGB2GRAY)
    h, w = gray.shape
    
    # Border crop
    thresh = cv2.threshold(gray, 15, 255, cv2.THRESH_BINARY)[1]
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if contours:
        c = max(contours, key=cv2.contourArea)
        x, y, cw, ch = cv2.boundingRect(c)
        if cw > 0.35 * w and ch > 0.35 * h:
            img_np = img_np[y:y+ch, x:x+cw]
            gray = gray[y:y+ch, x:x+cw]
            
    # Polarity check
    cur_h, cur_w = gray.shape
    corners = [gray[:8, :8], gray[:8, -8:], gray[-8:, :8], gray[-8:, -8:]]
    mean_corner = np.mean([np.mean(c) for c in corners])
    mean_center = np.mean(gray[cur_h//4:3*cur_h//4, cur_w//4:3*cur_w//4])
    if mean_corner > 140 and mean_corner > mean_center:
        img_np = 255 - img_np
        
    # CLAHE
    lab = cv2.cvtColor(img_np, cv2.COLOR_RGB2LAB)
    l, a, b = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    l = clahe.apply(l)
    clahe_rgb = cv2.cvtColor(cv2.merge((l, a, b)), cv2.COLOR_LAB2RGB)
    
    return letterbox_image(Image.fromarray(clahe_rgb), target_size)

def main():
    print("=" * 80)
    print("DIAGNOSING REAL-WORLD BENIGN & EWING INFERENCE DEFECTS")
    print("=" * 80)
    
    engine = Investigational5ClassEnsemble()
    
    # Select 5 Benign and 5 Ewing test images from dataset
    dataset_dir = os.path.join(PROJECT_ROOT, "dataset")
    benign_dir = os.path.join(dataset_dir, "benign_bone_lesion")
    ewing_dir = os.path.join(dataset_dir, "ewings_sarcoma")
    
    benign_files = [os.path.join(benign_dir, f) for f in os.listdir(benign_dir) if f.lower().endswith(('.png', '.jpg'))][:8]
    ewing_files = [os.path.join(ewing_dir, f) for f in os.listdir(ewing_dir) if f.lower().endswith(('.png', '.jpg'))][:8]
    
    print("\n--- Testing BENIGN Cases (Target = BENIGN) ---")
    for fp in benign_files:
        fn = os.path.basename(fp)
        with Image.open(fp) as im:
            # 1. Raw default predict
            res_raw = engine.predict(im)
            
            # 2. Letterbox predict
            im_lb = letterbox_image(im)
            res_lb = engine.predict(im_lb)
            
            # 3. Clinical preprocessing predict
            im_clin = preprocess_clinical(im)
            res_clin = engine.predict(im_clin)
            
            print(f"\nImage: {fn} (Size={im.size})")
            print(f"  Raw Direct Squash : Pred={res_raw['predicted_class']:<14} Conf={res_raw['confidence']*100:.1f}% | Benign={res_raw['probabilities']['benign']*100:.1f}%, Ewing={res_raw['probabilities']['ewing']*100:.1f}%, Osteo={res_raw['probabilities']['osteosarcoma']*100:.1f}%")
            print(f"  Aspect Letterbox  : Pred={res_lb['predicted_class']:<14} Conf={res_lb['confidence']*100:.1f}% | Benign={res_lb['probabilities']['benign']*100:.1f}%, Ewing={res_lb['probabilities']['ewing']*100:.1f}%, Osteo={res_lb['probabilities']['osteosarcoma']*100:.1f}%")
            print(f"  Clinical (CLAHE)  : Pred={res_clin['predicted_class']:<14} Conf={res_clin['confidence']*100:.1f}% | Benign={res_clin['probabilities']['benign']*100:.1f}%, Ewing={res_clin['probabilities']['ewing']*100:.1f}%, Osteo={res_clin['probabilities']['osteosarcoma']*100:.1f}%")

    print("\n\n--- Testing EWING Cases (Target = EWING) ---")
    for fp in ewing_files:
        fn = os.path.basename(fp)
        with Image.open(fp) as im:
            res_raw = engine.predict(im)
            im_lb = letterbox_image(im)
            res_lb = engine.predict(im_lb)
            im_clin = preprocess_clinical(im)
            res_clin = engine.predict(im_clin)
            
            print(f"\nImage: {fn} (Size={im.size})")
            print(f"  Raw Direct Squash : Pred={res_raw['predicted_class']:<14} Conf={res_raw['confidence']*100:.1f}% | Ewing={res_raw['probabilities']['ewing']*100:.1f}%, Benign={res_raw['probabilities']['benign']*100:.1f}%, Osteo={res_raw['probabilities']['osteosarcoma']*100:.1f}%, Chondro={res_raw['probabilities']['chondrosarcoma']*100:.1f}%")
            print(f"  Aspect Letterbox  : Pred={res_lb['predicted_class']:<14} Conf={res_lb['confidence']*100:.1f}% | Ewing={res_lb['probabilities']['ewing']*100:.1f}%, Benign={res_lb['probabilities']['benign']*100:.1f}%, Osteo={res_lb['probabilities']['osteosarcoma']*100:.1f}%, Chondro={res_lb['probabilities']['chondrosarcoma']*100:.1f}%")
            print(f"  Clinical (CLAHE)  : Pred={res_clin['predicted_class']:<14} Conf={res_clin['confidence']*100:.1f}% | Ewing={res_clin['probabilities']['ewing']*100:.1f}%, Benign={res_clin['probabilities']['benign']*100:.1f}%, Osteo={res_clin['probabilities']['osteosarcoma']*100:.1f}%, Chondro={res_clin['probabilities']['chondrosarcoma']*100:.1f}%")

if __name__ == "__main__":
    main()
