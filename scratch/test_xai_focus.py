import urllib.request, json, base64
import numpy as np
from PIL import Image
import io

def post_file_explain(url, filepath, method="gradcam++", target_class=2):
    boundary = '----WebKitFormBoundary7MA4YWxkTrZu0gW'
    with open(filepath, 'rb') as f:
        file_bytes = f.read()
    body = (
        f'--{boundary}\r\n'
        f'Content-Disposition: form-data; name="file"; filename="{filepath}"\r\n'
        f'Content-Type: image/png\r\n\r\n'
    ).encode('utf-8') + file_bytes + (
        f'\r\n--{boundary}\r\n'
        f'Content-Disposition: form-data; name="method"\r\n\r\n{method}'
        f'\r\n--{boundary}\r\n'
        f'Content-Disposition: form-data; name="target_class"\r\n\r\n{target_class}'
        f'\r\n--{boundary}--\r\n'
    ).encode('utf-8')
    req = urllib.request.Request(url, data=body, headers={'Content-Type': f'multipart/form-data; boundary={boundary}'})
    with urllib.request.urlopen(req) as resp:
        return resp.status, json.loads(resp.read().decode())

status, res = post_file_explain('http://127.0.0.1:8001/investigational/5class/explain', 'frontend/assets/sample_cases/osteosarcoma_sample.png', method="gradcam++", target_class=2)
print("Explain HTTP:", status)
print("Target Class:", res.get("target_class"), res.get("target_class_index"))
print("Statistics:", res.get("saliency_statistics"))
print("Is Diffuse:", res.get("is_diffuse"))
