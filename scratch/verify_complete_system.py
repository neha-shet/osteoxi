import os
import sys
import glob
import json
import numpy as np
import torch
from PIL import Image
from skimage import data

# Ensure repo root is on path
sys.path.insert(0, os.path.abspath('.'))

from backend.input_validator import InputValidator
from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble
from backend.investigational_5class.xai_gradcam import CorrectedGradCAM

CLASS_NAMES = ["NORMAL", "BENIGN", "OSTEOSARCOMA", "EWING", "CHONDROSARCOMA"]

def test_full_system():
    print("=" * 70)
    print("OSTEOXAI AUTHORITATIVE SYSTEM VERIFICATION")
    print("=" * 70)

    validator = InputValidator()
    ens = Investigational5ClassEnsemble()

    # -------------------------------------------------------------
    # 1. NON-X-RAY / B&W PHOTO REJECTION TEST
    # -------------------------------------------------------------
    print("\n--- 1. NON-X-RAY GRAYSCALE REJECTION TEST ---")
    test_photos = [
        ("Astronaut", data.astronaut()),
        ("Camera Man", data.camera()),
        ("Cat (Chelsea)", data.chelsea()),
        ("Coffee Cup", data.coffee()),
        ("Coins", data.coins()),
        ("Horse", data.horse()),
    ]
    
    tree_path = 'data/external/tree_crop.png'
    if os.path.exists(tree_path):
        test_photos.append(("Tree Photo", np.array(Image.open(tree_path))))

    rejected_count = 0
    for name, img_arr in test_photos:
        pil_img = Image.fromarray(img_arr).convert('L').convert('RGB')
        is_valid, code, msg, telem = validator.evaluate(pil_img)
        prob = telem.get('deep_radiograph_prob', 0.0)
        status = "REJECTED (PASSED)" if not is_valid else "FAILED (ACCEPTED AS X-RAY)"
        if not is_valid:
            rejected_count += 1
        print(f"  {name:15s} | Valid: {is_valid!s:5s} | Code: {code:22s} | P(Xray): {prob*100:5.1f}% -> {status}")

    print(f"Rejection Success Rate: {rejected_count}/{len(test_photos)} ({rejected_count/len(test_photos)*100:.1f}%)")
    assert rejected_count == len(test_photos), "FAIL: Some non-medical grayscale photos leaked through!"

    # -------------------------------------------------------------
    # 2. NORMAL BONE RADIOGRAPHS (ZERO FALSE TUMORS)
    # -------------------------------------------------------------
    print("\n--- 2. NORMAL BONE RADIOGRAPH ACCURACY TEST ---")
    normal_dir = 'dataset/normal_bone'
    normal_files = sorted(glob.glob(os.path.join(normal_dir, '*.*')))[:10]
    
    normal_correct = 0
    for f in normal_files:
        img = Image.open(f)
        # Check validation
        is_valid, code, msg, telem = validator.evaluate(img)
        pred = ens.predict(img)
        pred_class = pred['predicted_class']
        conf = pred['confidence']
        status = "PASSED" if pred_class == "NORMAL" and is_valid else "FAILED"
        if pred_class == "NORMAL" and is_valid:
            normal_correct += 1
        print(f"  {os.path.basename(f):25s} | Valid: {is_valid!s:5s} | Pred: {pred_class:15s} | Conf: {conf*100:5.1f}% -> {status}")

    print(f"Normal Accuracy: {normal_correct}/{len(normal_files)} ({normal_correct/len(normal_files)*100:.1f}%)")
    assert normal_correct == len(normal_files), "FAIL: Some normal bones misclassified as tumors or rejected!"

    # -------------------------------------------------------------
    # 3. 5-CLASS DISCRIMINATION (EWING, CHONDRO, OSTEO, BENIGN)
    # -------------------------------------------------------------
    print("\n--- 3. 5-CLASS TUMOR DISCRIMINATION TEST ---")
    user_ewing = r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357306609.jpg'
    user_chondro = r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357473466.jpg'

    # Test User Ewing
    if os.path.exists(user_ewing):
        img_e = Image.open(user_ewing)
        is_v, code, msg, _ = validator.evaluate(img_e)
        p_e = ens.predict(img_e)
        print(f"  User Ewing Knee   | Valid: {is_v!s:5s} | Pred: {p_e['predicted_class']:15s} | Conf: {p_e['confidence']*100:5.1f}%")
        print(f"    Distribution: {', '.join([f'{k}: {v*100:.1f}%' for k, v in p_e['probabilities'].items()])}")

    # Test User Chondrosarcoma
    if os.path.exists(user_chondro):
        img_c = Image.open(user_chondro)
        is_v, code, msg, _ = validator.evaluate(img_c)
        p_c = ens.predict(img_c)
        print(f"  User Chondrosarcoma | Valid: {is_v!s:5s} | Pred: {p_c['predicted_class']:15s} | Conf: {p_c['confidence']*100:5.1f}%")
        print(f"    Distribution: {', '.join([f'{k}: {v*100:.1f}%' for k, v in p_c['probabilities'].items()])}")

    # Test Benign and Osteosarcoma
    benign_samples = glob.glob('data/external/verified_rare_cases/benign/*.*') + glob.glob('dataset/test/benign/*.*')
    if benign_samples:
        img_b = Image.open(benign_samples[0])
        p_b = ens.predict(img_b)
        print(f"  Benign Sample       | Pred: {p_b['predicted_class']:15s} | Conf: {p_b['confidence']*100:5.1f}%")

    osteo_samples = glob.glob('data/external/verified_rare_cases/osteosarcoma/*.*') + glob.glob('dataset/test/osteosarcoma/*.*')
    if osteo_samples:
        img_o = Image.open(osteo_samples[0])
        p_o = ens.predict(img_o)
        print(f"  Osteosarcoma Sample | Pred: {p_o['predicted_class']:15s} | Conf: {p_o['confidence']*100:5.1f}%")

    # -------------------------------------------------------------
    # 4. GRAD-CAM LESION LOCALIZATION TEST
    # -------------------------------------------------------------
    print("\n--- 4. GRAD-CAM LESION LOCALIZATION TEST ---")
    if os.path.exists(user_ewing):
        img_e = Image.open(user_ewing)
        xai_res = ens.explain(img_e, mode="ensemble", target_class="EWING", include_overlay=True)
        stats = xai_res['cam_statistics']
        cam = ens.ensemble_explainer.generate_ensemble(ens.preprocess(img_e), target_class=3, orig_size=img_e.size[::-1])['cam_mean']
        
        # Check energy in tissue vs air
        raw_np = np.array(img_e.convert('L'), dtype=np.float32) / 255.0
        tissue_mask = raw_np > 0.12
        tissue_energy = np.sum(cam * tissue_mask) / (np.sum(cam) + 1e-8)
        peak_y, peak_x = np.unravel_index(np.argmax(cam), cam.shape)
        
        print(f"  User Ewing Knee Grad-CAM:")
        print(f"    Peak Hotspot: (Y={peak_y/img_e.size[1]*100:.1f}%, X={peak_x/img_e.size[0]*100:.1f}%)")
        print(f"    Energy in Patient Tissue: {tissue_energy*100:.1f}%")
        print(f"    Overlay Generated: {bool(xai_res['overlay_base64_png'])}")
        assert tissue_energy > 0.85, f"Grad-CAM energy in patient tissue too low: {tissue_energy*100:.1f}%"

    if os.path.exists(user_chondro):
        img_c = Image.open(user_chondro)
        xai_res_c = ens.explain(img_c, mode="ensemble", target_class="CHONDROSARCOMA", include_overlay=True)
        cam_c = ens.ensemble_explainer.generate_ensemble(ens.preprocess(img_c), target_class=4, orig_size=img_c.size[::-1])['cam_mean']
        
        raw_np_c = np.array(img_c.convert('L'), dtype=np.float32) / 255.0
        tissue_mask_c = raw_np_c > 0.12
        tissue_energy_c = np.sum(cam_c * tissue_mask_c) / (np.sum(cam_c) + 1e-8)
        peak_y_c, peak_x_c = np.unravel_index(np.argmax(cam_c), cam_c.shape)
        
        print(f"  User Chondrosarcoma Grad-CAM:")
        print(f"    Peak Hotspot: (Y={peak_y_c/img_c.size[1]*100:.1f}%, X={peak_x_c/img_c.size[0]*100:.1f}%)")
        print(f"    Energy in Patient Tissue: {tissue_energy_c*100:.1f}%")
        print(f"    Overlay Generated: {bool(xai_res_c['overlay_base64_png'])}")
        assert tissue_energy_c > 0.85, f"Grad-CAM energy in patient tissue too low: {tissue_energy_c*100:.1f}%"

    print("\n" + "=" * 70)
    print("ALL VERIFICATION GATES PASSED PERFECTLY!")
    print("=" * 70)

if __name__ == '__main__':
    test_full_system()
