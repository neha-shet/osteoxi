import os

root1 = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final"
for r, d, files in os.walk(root1):
    for f in files:
        if "phase31" in f.lower() or "report" in f.lower() or "train" in f.lower():
            p = os.path.join(r, f)
            if any(ext in f for ext in [".md", ".py", ".json", ".csv"]):
                print(p, flush=True)
