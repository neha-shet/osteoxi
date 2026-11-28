import os
import sys
from PIL import Image

sys.path.insert(0, os.path.abspath('.'))
from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble
from backend.input_validator import InputValidator

v = InputValidator()
ens = Investigational5ClassEnsemble()

imgs = [
    ('User Ankle', r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790368598226.jpg'),
    ('User Hands', r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790368605780.jpg'),
    ('User Knee',  r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790368612379.jpg')
]

for name, path in imgs:
    img = Image.open(path)
    is_valid, code, msg, telem = v.evaluate(img)
    pred = ens.predict(img)
    print(f"=== {name} ===")
    print(f"Valid: {is_valid} ({code})")
    print(f"Pred: {pred['predicted_class']} (Confidence: {pred['confidence']*100:.1f}%)")
    print("Distribution:", {k: f"{v*100:.1f}%" for k, v in pred['probabilities'].items()})
    print()
