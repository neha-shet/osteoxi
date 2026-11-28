import urllib.request
import os

pdf_url = 'https://www.ncbi.nlm.nih.gov/pmc/articles/instance/11904180/bin/41698_2025_855_MOESM1_ESM.pdf'
out_path = 'outputs/rare_class_expansion/phase41_public_access/audit/deeptirp_supp1.pdf'

req = urllib.request.Request(pdf_url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
with urllib.request.urlopen(req) as resp, open(out_path, 'wb') as f:
    f.write(resp.read())

print("Downloaded supplementary PDF, size:", os.path.getsize(out_path))

# Try extracting text using pypdf or pypdf2 or pdfminer or re
try:
    import pypdf
    reader = pypdf.PdfReader(out_path)
    print("Total pages:", len(reader.pages))
    text = ""
    for idx, page in enumerate(reader.pages):
        t = page.extract_text() or ""
        text += f"\n--- Page {idx+1} ---\n" + t
    with open('outputs/rare_class_expansion/phase41_public_access/audit/deeptirp_supp1_text.txt', 'w', encoding='utf-8') as f:
        f.write(text)
    print("Extracted text, length:", len(text))
    # Look for Ewing and Chondrosarcoma
    for line in text.split('\n'):
        if any(w in line.lower() for w in ['ewing', 'chondrosarcoma', 'sarcoma', 'osteosarcoma']):
            print("  ", line[:100])
except Exception as e:
    print("Error parsing PDF:", e)
