import os
import shutil
from playwright.sync_api import sync_playwright

OUT_DIR = "scratch/final_qa_artifacts"
ARTIFACT_DIR = r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\screenshots"

os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(ARTIFACT_DIR, exist_ok=True)

scenes = [
    ("01", "scene-01-void", "clean_scene01_void.png"),
    ("02", "scene-02-framework", "clean_scene02_framework.png"),
    ("03", "scene-03-discovery", "clean_scene03_discovery.png"),
    ("04", "scene-04-upload", "clean_scene04_upload.png"),
    ("05", "scene-05-xray", "clean_scene05_xray.png"),
    ("06", "scene-06-prediction", "clean_scene06_prediction.png"),
    ("07", "scene-07-xai", "clean_scene07_gradcampp.png"),
    ("08", "scene-08-explorer", "clean_scene08_multi_xai.png"),
    ("09", "scene-09-connect", "clean_scene09_connection.png"),
    ("10", "scene-10-cases", "clean_scene10_cases.png"),
    ("11", "scene-11-research", "clean_scene11_research.png"),
    ("12", "scene-12-return", "clean_scene12_conclusion.png")
]

sample_file = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\frontend\assets\images\knee_ap_radiograph.png"

try:
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True)
        page = b.new_page(viewport={'width': 1920, 'height': 1080})
        page.on("console", lambda msg: print(f"[BROWSER CONSOLE] {msg.type}: {msg.text}"))
        page.on("pageerror", lambda err: print(f"[PAGE ERROR] {err}"))
        print("Navigating to http://127.0.0.1:8001/ ...", flush=True)
        page.goto('http://127.0.0.1:8001/', wait_until='load', timeout=90000)
        
        # Wait for skeleton 3D asset to be fully loaded into the scene
        print("Waiting for 3D skeleton asset to load...", flush=True)
        try:
            page.wait_for_function("() => window.__osteo_xai && window.__osteo_xai.skeletonGroup && window.__osteo_xai.skeletonGroup.children.length > 0", timeout=30000)
            print("3D skeleton ready!", flush=True)
        except Exception as e:
            print(f"Skeleton wait notice: {e}", flush=True)
        page.wait_for_timeout(2000)

        # Wait for app's automatic benchmark case evaluation to complete
        print("Waiting for auto-loaded benchmark prediction to complete...", flush=True)
        try:
            page.wait_for_function(
                '() => { const b = document.getElementById("pred-confidence-badge"); return b && !b.textContent.includes("EVALUATING") && !b.textContent.includes("--"); }',
                timeout=45000
            )
            print("Auto-loaded prediction completed!", flush=True)
        except Exception as e:
            print(f"Prediction wait notice: {e}", flush=True)
        page.wait_for_timeout(2000)

        for ch, sid, fname in scenes:
            page.evaluate(f"""() => {{
                const el = document.getElementById('{sid}');
                if (el) {{
                    window.scrollTo(0, el.offsetTop);
                    const scNum = parseInt('{ch}', 10);
                    if (window.updateActiveChapterIndicator) window.updateActiveChapterIndicator(scNum);
                }}
            }}""")
            page.wait_for_timeout(2000)
            local_path = os.path.join(OUT_DIR, fname)
            page.screenshot(path=local_path)
            art_path = os.path.join(ARTIFACT_DIR, fname)
            shutil.copy2(local_path, art_path)
            print(f"Captured {fname} (ch {ch}) -> {local_path} and synced to artifact dir")

        b.close()
        print("All 12 scene screenshots captured successfully!")
except Exception as e:
    import traceback
    traceback.print_exc()
