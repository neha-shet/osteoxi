import os
import sys
from PIL import Image
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.abspath('.'))

from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble

ens = Investigational5ClassEnsemble()
brain = r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded"

test_cases = [
    # 1. NORMAL CASES (User Scans)
    ("User Cleveland Clinic Knee AP/Lat", os.path.join(brain, "media_1790433098968.jpg"), "NORMAL"),
    ("User Wrist/Carpal Horizontal", os.path.join(brain, "media_1790433199483.jpg"), "NORMAL"),
    ("User Forearm & Hand Horizontal", os.path.join(brain, "media_1790433225776.jpg"), "NORMAL"),
    ("User Pediatric Ankle (Growth Plate)", os.path.join(brain, "media_1790368598226.jpg"), "NORMAL"),
    ("User Bilateral Skeletal Hands", os.path.join(brain, "media_1790368605780.jpg"), "NORMAL"),
    ("User Pediatric Knee (Growth Plate)", os.path.join(brain, "media_1790368612379.jpg"), "NORMAL"),
    ("User Blue PACS Monitor Knee", os.path.join(brain, "media_1790372429234.jpg"), "NORMAL"),
    
    # 2. BENIGN LESIONS
    ("User Tibia NOF (Benign)", os.path.join(brain, "media_1789328266258.jpg"), "BENIGN"),
    ("User Pediatric Tibia Lucency", os.path.join(brain, "media_1789328282742.jpg"), "BENIGN"),
    ("User Hand Polydactyly Variation", os.path.join(brain, "media_1790372236490.jpg"), "BENIGN"),
    
    # 3. CHONDROSARCOMA
    ("Screened Calcaneus Chondrosarcoma", "scratch/screened_images/PMC10046282_cancers-15-01703-g006.jpg", "CHONDROSARCOMA"),
    ("Screened Femur Gr2 Chondrosarcoma", "scratch/screened_images/PMC10046282_cancers-15-01703-g005.jpg", "CHONDROSARCOMA"),
    ("User Distal Femur Chondrosarcoma", os.path.join(brain, "media_1790357473466.jpg"), "CHONDROSARCOMA"),
    
    # 4. EWING SARCOMA
    ("Screened Ewing Pelvis / Femoral Neck", "scratch/screened_images/PMC9372841_WJCC-10-7960-g001.jpg", "EWING"),
    ("User Ewing Knee Case", os.path.join(brain, "media_1790357306609.jpg"), "EWING"),
]

print("=" * 110)
print(f"{'CASE DESCRIPTION':40s} | {'PREDICTED':15s} | {'CONF':7s} | {'EXPECTED':15s} | {'STATUS':6s} | {'PROBABILITIES'}")
print("=" * 110)

passed = 0
for desc, path, expected in test_cases:
    if os.path.exists(path):
        img = Image.open(path)
        res = ens.predict(img)
        pred = res['predicted_class']
        conf = res['confidence'] * 100.0
        p = res['probabilities']
        
        # Clean expected match
        is_pass = (pred == expected)
        if is_pass: passed += 1
        status = "PASS" if is_pass else "FAIL"
        
        dist = f"N:{p.get('normal',0)*100:4.1f}% B:{p.get('benign',0)*100:4.1f}% O:{p.get('osteosarcoma',0)*100:4.1f}% E:{p.get('ewing',0)*100:4.1f}% C:{p.get('chondrosarcoma',0)*100:4.1f}%"
        print(f"{desc:40s} | {pred:15s} | {conf:5.1f}%  | {expected:15s} | {status:6s} | {dist}")
    else:
        print(f"{desc:40s} | MISSING FILE: {path}")

print("=" * 110)
print(f"OVERALL EVALUATION SCORE: {passed}/{len(test_cases)} ({passed/len(test_cases)*100:.1f}%)")
print("=" * 110)
