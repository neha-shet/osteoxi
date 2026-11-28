import sys, os
sys.path.insert(0, os.path.abspath('.'))
import json
from PIL import Image
from backend.input_validator import InputValidator
from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble

validator = InputValidator()
ensemble = Investigational5ClassEnsemble()

images = {
    'Tree (BW Photo)': r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357157711.png',
    'Ewing Knee Case': r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357306609.jpg',
    'Chondrosarcoma Distal Femur': r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357473466.jpg'
}

for name, path in images.items():
    print(f'=== Testing: {name} ===')
    img = Image.open(path)
    val_ok, code, msg, telem = validator.evaluate(img)
    print(f'Validator: ok={val_ok}, code={code}')
    if val_ok:
        res = ensemble.predict(img)
        print(f'Predicted: {res["predicted_class"]} ({res["confidence"]*100:.1f}%)')
        print(f'Probabilities: {json.dumps(res["probabilities"], indent=2)}')
        print(f'Secondary Malignant Risk: {res["malignant_risk_research"]*100:.1f}%')
    else:
        print(f'Validation failed: {msg}')
    print()
