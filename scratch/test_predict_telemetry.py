import urllib.request
import json

paths = [
    'frontend/investigational_5class/assets/sample_cases/osteosarcoma_sample.png',
    'frontend/investigational_5class/assets/sample_cases/ewing_sample.jpg',
    'frontend/investigational_5class/assets/sample_cases/chondrosarcoma_sample.jpg'
]
for path in paths:
    with open(path, 'rb') as f:
        img_bytes = f.read()
    b = '----WebKitFormBoundaryX'
    body = (
        f'--{b}\r\n'
        f'Content-Disposition: form-data; name="file"; filename="scan.png"\r\n'
        f'Content-Type: image/png\r\n\r\n'
    ).encode('latin1') + img_bytes + f'\r\n--{b}--\r\n'.encode('latin1')
    req = urllib.request.Request('http://127.0.0.1:8001/investigational/5class/predict', data=body, method='POST')
    req.add_header('Content-Type', f'multipart/form-data; boundary={b}')
    try:
        res = json.loads(urllib.request.urlopen(req).read().decode())
        print(path, '-> Pred:', res.get('predicted_class'), 'Conf:', res.get('confidence'), 'Sha:', res.get('image_sha256'), 'Decoded:', res.get('decoded_sha256'))
    except urllib.error.HTTPError as e:
        print(path, '-> HTTPError:', e.code, e.read().decode())
