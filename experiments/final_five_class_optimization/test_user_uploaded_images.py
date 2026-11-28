import os
import sys
import glob
from PIL import Image

PROJECT_ROOT = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system"
sys.path.insert(0, PROJECT_ROOT)

from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble

def main():
    print("=" * 80, flush=True)
    print("TESTING USER-UPLOADED GOOGLE IMAGES ON THE ACTIVE ENSEMBLE", flush=True)
    print("=" * 80, flush=True)

    engine = Investigational5ClassEnsemble()

    user_upload_dir = r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded"
    recent_files = sorted(glob.glob(os.path.join(user_upload_dir, "*.*")), key=os.path.getmtime, reverse=True)[:15]

    for fp in recent_files:
        fn = os.path.basename(fp)
        if not fn.lower().endswith(('.jpg', '.png', '.jpeg')):
            continue
        try:
            with Image.open(fp) as im:
                res = engine.predict(im)
                pred = res["predicted_class"]
                conf = res["confidence"]
                p = res["probabilities"]
                print(f"\nFile: {fn} (Size={im.size})", flush=True)
                print(f"  PREDICTED: {pred:<16} Confidence={conf*100:.2f}%", flush=True)
                print(f"  Distribution: Normal={p['normal']*100:.1f}%, Benign={p['benign']*100:.1f}%, Osteo={p['osteosarcoma']*100:.1f}%, Ewing={p['ewing']*100:.1f}%, Chondro={p['chondrosarcoma']*100:.1f}%", flush=True)
        except Exception as e:
            print(f"Error on {fn}: {e}", flush=True)

if __name__ == "__main__":
    main()
