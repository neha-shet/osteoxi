import sys
for pkg in ["ultralytics", "segmentation_models_pytorch", "torchvision", "scipy", "sklearn"]:
    try:
        __import__(pkg)
        print(f"{pkg}: available", flush=True)
    except ImportError:
        print(f"{pkg}: NOT available", flush=True)
