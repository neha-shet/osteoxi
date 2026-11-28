import os
import sys
from PIL import Image

sys.path.insert(0, os.path.abspath('.'))
from backend.input_validator import InputValidator

validator = InputValidator()

test_images = {
    "Black & White Tree Photo": 'scratch/tree_crop.png',
    "User Ewing Case": r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357306609.jpg',
    "User Chondrosarcoma Case": r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357473466.jpg',
    "Normal Benchmark": 'frontend/investigational_5class/assets/sample_cases/normal_sample.png',
    "Benign Benchmark": 'frontend/investigational_5class/assets/sample_cases/benign_sample.png',
    "Osteosarcoma Benchmark": 'frontend/investigational_5class/assets/sample_cases/osteosarcoma_sample.png',
    "Ewing Benchmark": 'frontend/investigational_5class/assets/sample_cases/ewing_sample.jpg',
    "Chondrosarcoma Benchmark": 'frontend/investigational_5class/assets/sample_cases/chondrosarcoma_sample.jpg'
}

print("=== TESTING INPUT VALIDATOR WITH STAGE 8 DEEP RADIOGRAPH GATE ===")
for name, path in test_images.items():
    img = Image.open(path)
    is_valid, code, msg, tele = validator.evaluate(img)
    prob = tele.get('deep_radiograph_prob', 'N/A')
    status = "ACCEPTED" if is_valid else "REJECTED"
    print(f"[{status}] {name:28s} -> code={code} | prob={prob}")
    if not is_valid:
        print(f"       Message: {msg}")
