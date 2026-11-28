import urllib.request
import json

hf_repos = [
    'architojha/medpix-2.0-dataset',
    'chaoyi-wu/MedPix-Images',
    'mmoukouba/MedPix-VQA',
    'adishourya/MEDPIX-ShortQA'
]

for repo in hf_repos:
    url = f'https://huggingface.co/api/datasets/{repo}'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            print(f"=== {repo} ===")
            print("Description:", data.get('description', '')[:100])
            print("Downloads:", data.get('downloads'))
            print("Tags:", data.get('tags', [])[:10])
            siblings = data.get('siblings', [])
            print(f"Total files: {len(siblings)}")
            for s in siblings[:8]:
                print("  File:", s.get('rfilename'))
    except Exception as e:
        print(f"Error for {repo}:", e)
