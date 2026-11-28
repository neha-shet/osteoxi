import os, sys
from PIL import Image
import numpy as np

sys.path.insert(0, os.path.abspath('.'))
from backend.input_validator import InputValidator

v = InputValidator()
im4 = Image.open('scratch/real_user_4.png')

# 1. Raw
ok, code, msg, telem = v.evaluate(im4)
print("Raw real_user_4:", ok, code, telem.get("deep_radiograph_prob"))

# 2. Autocropped
gray = np.array(im4.convert("L"))
h, w = gray.shape
active = (gray > 18) & (gray < 250)
rows = np.any(active, axis=1)
cols = np.any(active, axis=0)
y0, y1 = np.where(rows)[0][[0, -1]]
x0, x1 = np.where(cols)[0][[0, -1]]
cropped = im4.crop((x0, y0, x1, y1))
ok_c, code_c, msg_c, telem_c = v.evaluate(cropped)
print("Cropped real_user_4:", ok_c, code_c, telem_c.get("deep_radiograph_prob"))
