import hashlib
import os

PROJECT_ROOT = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system"
files = [
    os.path.join(PROJECT_ROOT, "backend", "server.py"),
    os.path.join(PROJECT_ROOT, "backend", "hybrid_classifier.py"),
    os.path.join(PROJECT_ROOT, "backend", "weights", "bone_tumor_efficientnet.pth"),
    os.path.join(PROJECT_ROOT, "outputs", "splits", "test_split_LOCKED.csv")
]

for f in files:
    with open(f, "rb") as fp:
        digest = hashlib.sha256(fp.read()).hexdigest()
    print(f"{os.path.relpath(f, PROJECT_ROOT)}: {digest}")
