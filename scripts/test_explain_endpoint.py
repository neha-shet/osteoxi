import urllib.request
import json
import time

with open('frontend/investigational_5class/assets/sample_cases/osteosarcoma_sample.png', 'rb') as f:
    img_data = f.read()

boundary = '----WebKitFormBoundary7MA4YWxkTrZu0gW'
body = (
    f'--{boundary}\r\n'
    f'Content-Disposition: form-data; name="file"; filename="osteosarcoma_sample.png"\r\n'
    f'Content-Type: image/png\r\n\r\n'
).encode('latin1') + img_data + (
    f'\r\n--{boundary}\r\n'
    f'Content-Disposition: form-data; name="method"\r\n\r\n'
    f'gradcam++\r\n'
    f'--{boundary}\r\n'
    f'Content-Disposition: form-data; name="target_class"\r\n\r\n'
    f'OSTEOSARCOMA\r\n'
    f'--{boundary}\r\n'
    f'Content-Disposition: form-data; name="alpha"\r\n\r\n'
    f'0.65\r\n'
    f'--{boundary}--\r\n'
).encode('latin1')

req = urllib.request.Request('http://127.0.0.1:8001/investigational/5class/explain', data=body, method='POST')
req.add_header('Content-Type', f'multipart/form-data; boundary={boundary}')

print('Sending explain request...', flush=True)
t0 = time.time()
try:
    resp = urllib.request.urlopen(req, timeout=60)
    dt = time.time() - t0
    print(f'Response status: {resp.status} in {dt:.2f}s', flush=True)
    data = json.loads(resp.read().decode())
    print(f'Keys: {list(data.keys())} | Has overlay: {"overlay_b64" in data or "overlay_image" in data}', flush=True)
except Exception as e:
    print('Explain error:', e, flush=True)
