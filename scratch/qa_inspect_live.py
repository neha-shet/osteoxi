import sys
import os
import time
from playwright.sync_api import sync_playwright

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

API_URL = "http://127.0.0.1:8001"
OUTPUT_DIR = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\scratch\qa_snapshots"
os.makedirs(OUTPUT_DIR, exist_ok=True)

TEST_FILES = {
    "normal": r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\frontend\assets\sample_cases\normal_sample.png",
    "ewing": r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\frontend\assets\sample_cases\ewing_sample.jpg",
    "chondrosarcoma": r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\frontend\assets\sample_cases\chondrosarcoma_sample.jpg",
    "osteosarcoma": r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\frontend\assets\sample_cases\osteosarcoma_sample.png",
    "benign": r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\frontend\assets\sample_cases\benign_sample.png",
    "non_xray_car": r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\scratch\test_images\non_xray_car_photo.jpg"
}

def run_qa_inspection():
    print("[QA] Launching Playwright browser for Real Visual & Interaction Inspection...", flush=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1600, "height": 900})
        page = context.new_page()

        page.goto(f"{API_URL}/", wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(3500)

        # Snapshot Scene 01 (Hero / Void)
        page.screenshot(path=os.path.join(OUTPUT_DIR, "01_scene_void.png"), full_page=False)
        print("  Captured Scene 01", flush=True)

        # Snapshot Scene 02 (Human Framework)
        page.click(".chapter-nav-item[data-chapter='02']")
        page.wait_for_timeout(1500)
        page.screenshot(path=os.path.join(OUTPUT_DIR, "02_scene_framework.png"), full_page=False)
        print("  Captured Scene 02", flush=True)

        # Snapshot Scene 03 (Discovery)
        page.click(".chapter-nav-item[data-chapter='03']")
        page.wait_for_timeout(1500)
        page.screenshot(path=os.path.join(OUTPUT_DIR, "03_scene_discovery.png"), full_page=False)
        print("  Captured Scene 03", flush=True)

        # Snapshot Scene 04 (Upload Workstation)
        page.click(".chapter-nav-item[data-chapter='04']")
        page.wait_for_timeout(1500)
        page.screenshot(path=os.path.join(OUTPUT_DIR, "04_scene_upload.png"), full_page=False)
        print("  Captured Scene 04", flush=True)

        # Perform Ewing Upload
        page.set_input_files("#hero-file-input", TEST_FILES["ewing"])
        page.wait_for_function(
            '() => { const b = document.getElementById("pred-confidence-badge"); return b && !b.textContent.includes("EVALUATING") && !b.textContent.includes("--"); }',
            timeout=35000
        )
        print("  Ewing Inference Complete", flush=True)

        # Snapshot Scene 05 (Transition)
        page.click(".chapter-nav-item[data-chapter='05']")
        page.wait_for_timeout(1500)
        page.screenshot(path=os.path.join(OUTPUT_DIR, "05_scene_transition.png"), full_page=False)
        print("  Captured Scene 05", flush=True)

        # Snapshot Scene 06 (PACS Evidence)
        page.click(".chapter-nav-item[data-chapter='06']")
        page.wait_for_timeout(1500)
        page.screenshot(path=os.path.join(OUTPUT_DIR, "06_scene_pacs.png"), full_page=False)
        print("  Captured Scene 06", flush=True)

        # Snapshot Scene 07 (Model Prediction)
        page.click(".chapter-nav-item[data-chapter='07']")
        page.wait_for_timeout(1500)
        page.screenshot(path=os.path.join(OUTPUT_DIR, "07_scene_prediction.png"), full_page=False)
        print("  Captured Scene 07", flush=True)

        # Snapshot Scene 08 (Grad-CAM++)
        page.click(".chapter-nav-item[data-chapter='08']")
        page.wait_for_timeout(1500)
        page.screenshot(path=os.path.join(OUTPUT_DIR, "08_scene_gradcampp.png"), full_page=False)
        print("  Captured Scene 08", flush=True)

        # Snapshot Scene 09 (Multi-XAI Stack)
        page.click(".chapter-nav-item[data-chapter='09']")
        page.wait_for_timeout(1500)
        page.screenshot(path=os.path.join(OUTPUT_DIR, "09_scene_multi_xai.png"), full_page=False)
        print("  Captured Scene 09", flush=True)

        # Snapshot Scene 10 (Connection)
        page.click(".chapter-nav-item[data-chapter='10']")
        page.wait_for_timeout(1500)
        page.screenshot(path=os.path.join(OUTPUT_DIR, "10_scene_connection.png"), full_page=False)
        print("  Captured Scene 10", flush=True)

        # Snapshot Scene 11 (Cases)
        page.click(".chapter-nav-item[data-chapter='11']")
        page.wait_for_timeout(1500)
        page.screenshot(path=os.path.join(OUTPUT_DIR, "11_scene_cases.png"), full_page=False)
        print("  Captured Scene 11", flush=True)

        # Snapshot Scene 12 (Research)
        page.click(".chapter-nav-item[data-chapter='12']")
        page.wait_for_timeout(1500)
        page.screenshot(path=os.path.join(OUTPUT_DIR, "12_scene_research.png"), full_page=False)
        print("  Captured Scene 12", flush=True)

        # Snapshot Scene 13 (Conclusion)
        page.click(".chapter-nav-item[data-chapter='13']")
        page.wait_for_timeout(1500)
        page.screenshot(path=os.path.join(OUTPUT_DIR, "13_scene_conclusion.png"), full_page=False)
        print("  Captured Scene 13", flush=True)

        browser.close()
        print("[QA] All 13 scene visual inspection snapshots captured!", flush=True)

if __name__ == "__main__":
    run_qa_inspection()
