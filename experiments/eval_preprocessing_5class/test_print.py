import time
print("Step 1: starting", flush=True)
import sys
print("Step 2: imported sys", flush=True)
import os
print("Step 3: imported os", flush=True)
import torch
print("Step 4: imported torch", torch.__version__, flush=True)
import torchvision
print("Step 5: imported torchvision", torchvision.__version__, flush=True)
import pandas
print("Step 6: imported pandas", pandas.__version__, flush=True)
print("All imports succeeded!", flush=True)
