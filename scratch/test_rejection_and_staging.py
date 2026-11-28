import urllib.request, urllib.error, json

def post_file(url, filepath):
    boundary = '----WebKitFormBoundary7MA4YWxkTrZu0gW'
    with open(filepath, 'rb') as f:
        file_bytes = f.read()
    content_type = 'image/jpeg' if filepath.endswith('.jpg') else 'image/png'
    body = (
        f'--{boundary}\r\n'
        f'Content-Disposition: form-data; name="file"; filename="{filepath}"\r\n'
        f'Content-Type: {content_type}\r\n\r\n'
    ).encode('utf-8') + file_bytes + f'\r\n--{boundary}--\r\n'.encode('utf-8')
    req = urllib.request.Request(url, data=body, headers={'Content-Type': f'multipart/form-data; boundary={boundary}'})
    try:
        with urllib.request.urlopen(req) as resp:
            return resp.status, json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode())

print("Testing 1: B&W Natural Face Photo")
code1, res1 = post_file('http://127.0.0.1:8001/investigational/5class/predict', 'scratch/test_face_bw.jpg')
print(f"HTTP Status: {code1}")
print(f"Response: {res1}")

print("\nTesting 2: Authentic Osteosarcoma Bone Radiograph")
code2, res2 = post_file('http://127.0.0.1:8001/investigational/5class/predict', 'frontend/assets/sample_cases/osteosarcoma_sample.png')
print(f"HTTP Status: {code2}")
print(f"Predicted Class: {res2.get('predicted_class')}")
print(f"Confidence: {res2.get('confidence')}")
print(f"Probabilities: {res2.get('probabilities')}")
