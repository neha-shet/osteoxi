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
    try:
        with urllib.request.urlopen(req, timeout=30) as res:
            return res.status, json.loads(res.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode("utf-8"))
    except Exception as e:
        return 0, str(e)

test_cases = [
    ("User Tibia NOF (Benign)", r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1789328266258.jpg", "BENIGN"),
    ("User Blue PACS Knee (Normal)", r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790372429234.jpg", "NORMAL"),
    ("User Chondrosarcoma Distal Femur", r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357473466.jpg", "CHONDROSARCOMA"),
    ("User Ewing Knee Case", r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357306609.jpg", "EWING"),
    ("Screened Chondrosarcoma Calcaneus", "scratch/screened_images/PMC10046282_cancers-15-01703-g006.jpg", "CHONDROSARCOMA"),
    ("Screened Chondrosarcoma Femur Gr2", "scratch/screened_images/PMC10046282_cancers-15-01703-g005.jpg", "CHONDROSARCOMA"),
    ("Screened Ewing Pelvis", "scratch/screened_images/PMC9372841_WJCC-10-7960-g001.jpg", "EWING"),
    ("Non-Medical Color Tree Photo", r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357157711.png", "REJECTED_400")
]

print("=" * 80)
print("TESTING LIVE SERVER API (http://127.0.0.1:8001/investigational/5class/predict)")
print("=" * 80)

for label, path, expected in test_cases:
    code, data = post_multipart("http://127.0.0.1:8001/investigational/5class/predict", path)
    if code == 200:
        pred = data.get("predicted_class")
        conf = data.get("confidence", 0) * 100
        probs = data.get("probabilities", {})
        dist = f"Beni:{probs.get('benign',0)*100:4.1f}% | Chon:{probs.get('chondrosarcoma',0)*100:4.1f}% | Ewin:{probs.get('ewing',0)*100:4.1f}% | Oste:{probs.get('osteosarcoma',0)*100:4.1f}% | Norm:{probs.get('normal',0)*100:4.1f}%"
        status = "PASS" if pred == expected else "FAIL"
        print(f"[{status}] {label:35s} -> Pred: {pred:15s} ({conf:5.1f}%) | [{dist}]")
    else:
        err_code = data.get("detail", {}).get("error_code", "ERROR") if isinstance(data, dict) else str(data)
        status = "PASS" if expected == "REJECTED_400" and code == 400 else "FAIL"
        print(f"[{status}] {label:35s} -> HTTP {code}: {err_code}")

print("=" * 80)
