import urllib.request
import json
import os
import mimetypes
import uuid

def post_multipart(url, file_path):
    boundary = uuid.uuid4().hex
    headers = {"Content-Type": f"multipart/form-data; boundary={boundary}"}
    body = bytearray()
    fname = os.path.basename(file_path)
    mime = mimetypes.guess_type(file_path)[0] or "application/octet-stream"
    body.extend(f"--{boundary}\r\n".encode("utf-8"))
    body.extend(f'Content-Disposition: form-data; name="file"; filename="{fname}"\r\n'.encode("utf-8"))
    body.extend(f"Content-Type: {mime}\r\n\r\n".encode("utf-8"))
    with open(file_path, "rb") as f:
        body.extend(f.read())
    body.extend(f"\r\n--{boundary}--\r\n".encode("utf-8"))
    req = urllib.request.Request(url, data=bytes(body), headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as res:
            return res.status, json.loads(res.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode("utf-8"))
    except Exception as e:
        return 0, str(e)

brain = r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded"
imgs = [
    ("Knee AP/Lat Blue (Cleveland Clinic)", "media_1790433098968.jpg"),
    ("Wrist/Carpal horizontal (Healthy)", "media_1790433199483.jpg"),
    ("Forearm/Hand (Shutterstock Healthy)", "media_1790433225776.jpg")
]

for label, name in imgs:
    path = os.path.join(brain, name)
    code, data = post_multipart("http://127.0.0.1:8001/investigational/5class/predict", path)
    if code == 200:
        cls = data.get("predicted_class")
        conf = data.get("confidence", 0) * 100
        probs = {k: round(v * 100, 2) for k, v in data.get("probabilities", {}).items()}
        print(f"[{cls:15s} {conf:5.1f}%] {label:35s} | {probs}")
    else:
        print(f"[HTTP {code}] {label:35s} | {data}")
