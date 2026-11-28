import urllib.request, json
from test_internal_detector import create_tibia_fibula_with_soap_bubble_lesion
from PIL import Image
import io, base64
import numpy as np

img, gt = create_tibia_fibula_with_soap_bubble_lesion()
pil_img = Image.fromarray((img * 255).astype(np.uint8))
buf = io.BytesIO()
pil_img.save(buf, format='PNG')
img_bytes = buf.getvalue()

boundary = '----WebKitFormBoundary7MA4YWxkTrZu0gW'
body = bytearray()
body.extend(f'--{boundary}\r\n'.encode('utf-8'))
body.extend(b'Content-Disposition: form-data; name="file"; filename="bone.png"\r\n')
body.extend(b'Content-Type: image/png\r\n\r\n')
body.extend(img_bytes)
body.extend(f'\r\n--{boundary}--\r\n'.encode('utf-8'))

req = urllib.request.Request(
    'https://osteoxai.onrender.com/api/analyze',
    data=bytes(body),
    headers={'Content-Type': f'multipart/form-data; boundary={boundary}', 'User-Agent': 'Mozilla/5.0'}
)
try:
    resp = urllib.request.urlopen(req)
    res = json.loads(resp.read().decode('utf-8'))
    # Decode heatmap base64
    b64_str = res['xai']['heatmaps']['grad_cam_b64'].split(',')[1]
    cam_img = Image.open(io.BytesIO(base64.b64decode(b64_str))).convert('RGB')
    cam_np = np.array(cam_img)
    # Red channel peak
    redness = cam_np[:, :, 0].astype(np.float32) - cam_np[:, :, 2].astype(np.float32)
    py, px = np.unravel_index(np.argmax(redness), redness.shape)
    print(f'Server Heatmap Red Peak: ({py}, {px})')
    print(f'Predicted class: {res["diagnosis"]["predicted_class"]}')
    print(f'Confidence: {res["diagnosis"]["confidence"]*100:.1f}%')
    print(f'Is on Tibia Tumor (px > 150): {px > 150}')
except Exception as e:
    print('Error testing server:', e)
