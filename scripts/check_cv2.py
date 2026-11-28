import sys
try:
    import cv2
    print("cv2 available: True", flush=True)
except ImportError:
    print("cv2 available: False", flush=True)

try:
    import skimage
    print("skimage available: True", flush=True)
except ImportError:
    print("skimage available: False", flush=True)
