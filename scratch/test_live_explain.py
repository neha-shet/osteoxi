import urllib.request
import json
import os
import mimetypes
import uuid

def post_multipart(url, file_path, fields=None):
    boundary = uuid.uuid4().hex
    headers = {"Content-Type": f"multipart/form-data; boundary={boundary}"}
    body = bytearray()
    if fields:
        for k, v in fields.items():
            body.extend(f"--{boundary}\r\n".encode("utf-8"))
            body.extend(f'Content-Disposition: form-data; name="{k}"\r\n\r\n'.encode("utf-8"))
            body.extend(f"{v}\r\n".encode("utf-8"))
    fname = os.path.basename(file_path)
    mime = mimetypes.guess_type(file_path)[0] or "application/octet-stream"
    body.extend(f"--{boundary}\r\n".encode("utf-8"))
    body.extend(f'Content-Disposition: form-data; name="file"; filename="{fname}"\r\n'.encode("utf-8"))
    body.extend(f"Content-Type: {mime}\r\n\r\n".encode("utf-8"))
    with open(file_path, "rb") as f:
        body.extend(f.read())
    body.extend(f"\r\n--{boundary}--\r\n".encode("utf-8"))
    req = urllib.request.Request(url, data=bytes(body), headers=headers)
    with urllib.request.urlopen(req, timeout=30) as res:
        return res.status, json.loads(res.read().decode("utf-8"))

brain = r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded"
for name in ["media_1790433199483.jpg", "media_1790433225776.jpg"]:
    p = os.path.join(brain, name)
    code, data = post_multipart("http://127.0.0.1:8001/investigational/5class/explain", p, {"method": "gradcam"})
    print(f"{name}: HTTP {code}")
    print("  Predicted class:", data.get("predicted_class_label"))
    print("  Target class:", data.get("target_class_label"))
    print("  Has overlay_image:", "overlay_image" in data or "overlay_b64" in data)
