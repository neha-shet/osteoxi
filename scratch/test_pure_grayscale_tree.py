import os
import sys
from PIL import Image

sys.path.insert(0, os.path.abspath('.'))
from backend.input_validator import InputValidator

validator = InputValidator()

# Force tree image into pure grayscale L mode so color checks are 100% bypassed
img_gray = Image.open('scratch/tree_crop.png').convert('L')
is_valid, code, msg, tele = validator.evaluate(img_gray)
prob = tele.get('deep_radiograph_prob', 'N/A')
status = "ACCEPTED" if is_valid else "REJECTED"
print(f"[{status}] Pure Grayscale Tree Photo -> code={code} | deep_prob={prob}")
print(f"       Message: {msg}")
