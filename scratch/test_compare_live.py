import urllib.request
import json
import time

with open('frontend/investigational_5class/assets/sample_cases/osteosarcoma_sample.png', 'rb') as f:
    img_data = f.read()

boundary = '----WebKitFormBoundary7MA4YWxkTrZu0gW'
body = (
    f'--{boundary}\r\n'
    f'Content-Disposition: form-data; name="file"; filename="sample.png"\r\n'
    f'Content-Type: image/png\r\n\r\n'
).encode('latin1') + img_data + (
    f'\r\n--{boundary}\r\n'
    f'Content-Disposition: form-data; name="target_class"\r\n\r\n'
    f'OSTEOSARCOMA\r\n'
    f'--{boundary}--\r\n'
).encode('latin1')

req = urllib.request.Request('http://127.0.0.1:8001/investigational/5class/compare', data=body, method='POST')
req.add_header('Content-Type', f'multipart/form-data; boundary={boundary}')

t0 = time.time()
resp = urllib.request.urlopen(req, timeout=60)
dt = time.time() - t0
data = json.loads(resp.read().decode())
print(f"Compare status: {resp.status} in {dt:.2f}s")
print("Methods:", list(data.get("methods", {}).keys()))
for m, d in data.get("methods", {}).items():
    print(f"  {m}: has overlay_b64={bool(d.get('overlay_b64'))}, shape={d.get('cam_width')}x{d.get('cam_height')}")
print("Image SHA256 digest:", data.get("image_sha256"))
print("Decoded SHA256 digest:", data.get("decoded_sha256"))
