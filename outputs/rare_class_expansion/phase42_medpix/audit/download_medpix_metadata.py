import urllib.request
import json
import os
import pandas as pd

meta_dir = 'outputs/rare_class_expansion/phase42_medpix/metadata'
os.makedirs(meta_dir, exist_ok=True)

# 1. Download images_overview.csv
csv_url = 'https://raw.githubusercontent.com/CHILab1/MedPix-2.0/main/MedPix-2-0/images_overview.csv'
csv_path = os.path.join(meta_dir, 'images_overview.csv')
print("Downloading images_overview.csv...")
req = urllib.request.Request(csv_url, headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req) as resp, open(csv_path, 'wb') as f:
    f.write(resp.read())
print(f"Saved images_overview.csv ({os.path.getsize(csv_path)} bytes)")

# 2. Download Case_topic.json
topic_url = 'https://raw.githubusercontent.com/CHILab1/MedPix-2.0/main/MedPix-2-0/Case_topic.json'
topic_path = os.path.join(meta_dir, 'Case_topic.json')
print("Downloading Case_topic.json...")
req = urllib.request.Request(topic_url, headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req) as resp, open(topic_path, 'wb') as f:
    f.write(resp.read())
print(f"Saved Case_topic.json ({os.path.getsize(topic_path)} bytes)")

# 3. Download Descriptions.json
desc_url = 'https://raw.githubusercontent.com/CHILab1/MedPix-2.0/main/MedPix-2-0/Descriptions.json'
desc_path = os.path.join(meta_dir, 'Descriptions.json')
print("Downloading Descriptions.json...")
req = urllib.request.Request(desc_url, headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req) as resp, open(desc_path, 'wb') as f:
    f.write(resp.read())
print(f"Saved Descriptions.json ({os.path.getsize(desc_path)} bytes)")
