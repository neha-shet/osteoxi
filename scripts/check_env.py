import torch
print("CUDA available:", torch.cuda.is_available(), flush=True)
if torch.cuda.is_available():
    print("Device name:", torch.cuda.get_device_name(0), flush=True)
else:
    print("Running on CPU", flush=True)
