import os
import re
import urllib.request
import time

out_dir = "data/external/normal_expansion"
os.makedirs(out_dir, exist_ok=True)

md_path = r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.system_generated\steps\22494\content.md"
with open(md_path, "r", encoding="utf-8") as f:
    text = f.read()

# Match href="images/..."
matches = list(set(re.findall(r'href=["\'](images/[a-zA-Z0-9_\-]+\.png)["\']', text)))
print(f"Found {len(matches)} distinct normal pediatric/skeletal X-ray images.")

success = 0
for rel in sorted(matches):
    url = f"http://bones.getthediagnosis.org/{rel}"
    fname = os.path.basename(rel)
    dst = os.path.join(out_dir, fname)
    if not os.path.exists(dst):
        try:
            urllib.request.urlretrieve(url, dst)
            success += 1
            if success % 10 == 0:
                print(f"Downloaded {success}/{len(matches)} images...")
        except Exception as e:
            print(f"Failed {url}: {e}")
    else:
        success += 1

print(f"Successfully collected {success} diverse normal skeletal radiographs in {out_dir}!")
