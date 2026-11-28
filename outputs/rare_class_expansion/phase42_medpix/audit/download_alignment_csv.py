import urllib.request
import os
import pandas as pd

meta_dir = 'outputs/rare_class_expansion/phase42_medpix/metadata'
out_csv = os.path.join(meta_dir, 'alignment.csv')
url = 'https://huggingface.co/datasets/adishourya/MEDPIX-ClinQA/raw/main/alignment.csv'

print(f"Downloading {url}...")
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req) as resp, open(out_csv, 'wb') as f:
    f.write(resp.read())

print(f"Saved {out_csv}, size: {os.path.getsize(out_csv)} bytes")

df = pd.read_csv(out_csv)
print("Columns:", df.columns.tolist())
print(f"Total rows: {len(df)}")
print("\nFirst 3 rows:")
print(df.head(3))
