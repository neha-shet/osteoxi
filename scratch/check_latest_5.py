import os, sys
from PIL import Image
import numpy as np

sys.path.insert(0, os.path.abspath('.'))
from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble

ens = Investigational5ClassEnsemble()
d = r'C:\Users\motilal\.gemini\antigravity-ide\brain\4ec109dc-69f8-433f-bc36-25ba1240056d\.tempmediaStorage'
latest = [
    ('media_1791775329470.png', 'Case 1'),
    ('media_1791775393712.png', 'Case 2'),
    ('media_1791775420903.png', 'Case 3'),
    ('media_1791775449602.png', 'Case 4'),
    ('media_1791775462736.png', 'Case 5')
]
for f, l in latest:
    p = os.path.join(d, f)
    im = Image.open(p)
    res = ens.predict(im)
    pdict = {k: round(v*100, 1) for k, v in res['probabilities'].items()}
    pred = res['predicted_class']
    conf = res['confidence'] * 100
    print(f"{l:8} ({f}): {pred:15} ({conf:5.1f}%) | {pdict}")
