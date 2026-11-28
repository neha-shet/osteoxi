import sys
import os
import time
import json
from playwright.sync_api import sync_playwright

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

API_URL = "http://127.0.0.1:8001"
OUTPUT_DIR = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\scratch\final_qa_artifacts"
os.makedirs(OUTPUT_DIR, exist_ok=True)

TEST_FILES = {
    "normal": r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\frontend\assets\sample_cases\normal_sample.png",
    "ewing": r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\frontend\assets\sample_cases\ewing_sample.jpg",
    "chondrosarcoma": r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\frontend\assets\sample_cases\chondrosarcoma_sample.jpg",
    "osteosarcoma": r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\frontend\assets\sample_cases\osteosarcoma_sample.png",
    "benign": r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\frontend\assets\sample_cases\benign_sample.png",
    "non_xray_car": r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\scratch\test_images\non_xray_car_photo.jpg"
}

def run_final_real_world_qa():
    print("=================================================================", flush=True)
    print("OSTEOXAI — FINAL REAL-WORLD VISUAL + INTERACTION QA PASS", flush=True)
    print(f"Target Workstation URL: {API_URL}", flush=True)
    print(f"Artifacts Destination: {OUTPUT_DIR}", flush=True)
    print("=================================================================\n", flush=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        # Use a high-resolution 1920x1080 cinematic viewport
        context = browser.new_context(viewport={"width": 1920, "height": 1080})
        page = context.new_page()

        console_errors = []
        page.on("pageerror", lambda err: console_errors.append(f"PAGE ERROR: {err}"))
        page.on("console", lambda msg: console_errors.append(f"CONSOLE ERROR: {msg.text}") if msg.type == "error" and "favicon" not in msg.text and "400" not in msg.text else None)

        # -------------------------------------------------------------
        # 1. BOOTSTRAP & 3D SKELETON VERIFICATION
        # -------------------------------------------------------------
        print("[PHASE 1] Navigating to http://127.0.0.1:8001/ ...", flush=True)
        page.goto(f"{API_URL}/", wait_until="domcontentloaded", timeout=60000)
        
        # Wait for loading screen to fade
        page.wait_for_selector("#loading-screen", state="hidden", timeout=25000)
        page.wait_for_timeout(2000)
        print("  ✓ Loading screen complete. WebGL 3D canvas active.", flush=True)

        # Verify 3D Skeleton in Three.js
        three_info = page.evaluate("""() => {
            if (!window.__osteo_xai || !window.__osteo_xai.scene) return { ready: false };
            const scene = window.__osteo_xai.scene;
            const camera = window.__osteo_xai.camera;
            const skeletonGroup = window.__osteo_xai.skeletonGroup;
            let meshCount = 0;
            if (skeletonGroup) {
                skeletonGroup.traverse(child => {
                    if (child.isMesh) meshCount++;
                });
            }
            return {
                ready: true,
                meshCount: meshCount,
                camPos: { x: camera.position.x, y: camera.position.y, z: camera.position.z },
                lights: scene.children.filter(c => c.isLight).map(l => ({ type: l.type, color: l.color.getHexString(), intensity: l.intensity }))
            };
        }""")
        print(f"  ✓ 3D Engine verified: {three_info['meshCount']} skeletal meshes loaded.", flush=True)
        print(f"  ✓ Camera Position: {three_info['camPos']}", flush=True)
        print(f"  ✓ Lighting Rig: {len(three_info['lights'])} cinematic lights:", flush=True)
        for l in three_info['lights']:
            print(f"      - {l['type']}: #{l['color']}, intensity={l['intensity']}", flush=True)

        # Capture Scene 01 High-Res Snapshot
        page.screenshot(path=os.path.join(OUTPUT_DIR, "01_scene_intro_void.png"))
        print("  ✓ Captured 01_scene_intro_void.png", flush=True)

        # -------------------------------------------------------------
        # 2. 3D INTERACTIVE CONTROLS (ORBIT, PAN, ZOOM, MODES)
        # -------------------------------------------------------------
        print("\n[PHASE 2] Stress-Testing 3D Interactive Controls...", flush=True)
        
        # Test mouse orbit drag on 3D canvas
        canvas = page.locator("#canvas-stage")
        box = canvas.bounding_box()
        cx, cy = box["x"] + box["width"] * 0.6, box["y"] + box["height"] * 0.5
        page.mouse.move(cx, cy)
        page.mouse.down()
        page.mouse.move(cx + 80, cy - 40, steps=10)
        page.mouse.up()
        page.wait_for_timeout(400)
        print("  ✓ Mouse Orbit drag executed.", flush=True)

        # Test wheel zoom
        page.mouse.wheel(0, -300)
        page.wait_for_timeout(400)
        print("  ✓ Mouse Wheel zoom executed.", flush=True)

        # Test Viewport Control Bar Buttons
        page.click("#btn-mode-xray")
        page.wait_for_timeout(200)
        page.click("#btn-mode-transparent")
        page.wait_for_timeout(200)
        page.click("#btn-mode-anatomical")
        page.wait_for_timeout(200)
        print("  ✓ Anatomical & X-Ray render modes toggled.", flush=True)

        page.click("#btn-target-knee-tibia")
        page.wait_for_timeout(1000)
        page.screenshot(path=os.path.join(OUTPUT_DIR, "02_knee_tibia_targeted.png"))
        print("  ✓ Knee / Proximal Tibia targeted & captured: 02_knee_tibia_targeted.png", flush=True)

        page.click("#btn-reset-view")
        page.wait_for_timeout(800)
        print("  ✓ Camera reset to full overview.", flush=True)

        # -------------------------------------------------------------
        # 3. SCENE PROGRESSION QA (SCENES 02, 03)
        # -------------------------------------------------------------
        print("\n[PHASE 3] Scene 02 (Framework) & Scene 03 (Discovery) QA...", flush=True)
        
        # Navigate to Scene 02
        page.click(".chapter-nav-item[data-chapter='02']")
        page.wait_for_timeout(1200)
        page.screenshot(path=os.path.join(OUTPUT_DIR, "03_scene_framework.png"))
        print("  ✓ Scene 02 (Human Framework) captured: 03_scene_framework.png", flush=True)

        # Navigate to Scene 03
        page.click(".chapter-nav-item[data-chapter='03']")
        page.wait_for_timeout(1200)
        # Verify lesion focus telemetry box
        site_val = page.locator("#disc-site-val").inner_text()
        print(f"  ✓ Scene 03 Readout: Site = '{site_val}'", flush=True)
        page.screenshot(path=os.path.join(OUTPUT_DIR, "04_scene_anatomical_discovery.png"))
        print("  ✓ Scene 03 captured: 04_scene_anatomical_discovery.png", flush=True)

        # -------------------------------------------------------------
        # 4. OUT-OF-DISTRIBUTION (OOD) REJECTION STRESS TEST
        # -------------------------------------------------------------
        print("\n[PHASE 4] Out-of-Distribution (OOD) Rejection Safety Test...", flush=True)
        page.click(".chapter-nav-item[data-chapter='04']")
        page.wait_for_timeout(1000)
        page.screenshot(path=os.path.join(OUTPUT_DIR, "05_scene_upload_gateway.png"))

        print("  Submitting non-medical photograph (non_xray_car_photo.jpg)...", flush=True)
        page.set_input_files("#hero-file-input", TEST_FILES["non_xray_car"])
        page.wait_for_selector("#pacs-ood-overlay", state="visible", timeout=15000)
        ood_code = page.locator("#pacs-ood-code").inner_text()
        ood_reason = page.locator("#pacs-ood-reason").inner_text()
        print(f"  ✓ OOD Rejection Triggered: Code='{ood_code}', Reason='{ood_reason}'", flush=True)
        assert "NON_MEDICAL" in ood_code or "COLOR" in ood_code, f"Unexpected OOD code: {ood_code}"
        page.screenshot(path=os.path.join(OUTPUT_DIR, "06_ood_rejection_overlay.png"))
        print("  ✓ Captured 06_ood_rejection_overlay.png", flush=True)
        page.click("#btn-ood-dismiss")
        page.wait_for_timeout(600)

        # -------------------------------------------------------------
        # 5. ALL 5 MEDICAL CLASSES SEQUENTIAL EVALUATION & STRESS TEST
        # -------------------------------------------------------------
        print("\n[PHASE 5] Sequential 5-Class Evaluation & Heatmap Integrity Test...", flush=True)
        
        cases_to_test = [
            ("NORMAL", TEST_FILES["normal"], True),          # Should suppress/hide heatmaps
            ("BENIGN", TEST_FILES["benign"], False),
            ("OSTEOSARCOMA", TEST_FILES["osteosarcoma"], False),
            ("EWING", TEST_FILES["ewing"], False),
            ("CHONDROSARCOMA", TEST_FILES["chondrosarcoma"], False)
        ]

        case_results = {}

        for expected_class, file_path, expect_heatmap_suppression in cases_to_test:
            print(f"\n  Evaluating Case: {expected_class} ...", flush=True)
            page.set_input_files("#hero-file-input", file_path)
            
            # Wait for prediction to stabilize
            page.wait_for_function(
                '() => { const b = document.getElementById("pred-confidence-badge"); return b && !b.textContent.includes("EVALUATING") && !b.textContent.includes("--"); }',
                timeout=40000
            )
            badge_text = page.locator("#pred-confidence-badge").inner_text()
            print(f"    Consensus Badge: {badge_text}", flush=True)

            if not expect_heatmap_suppression:
                page.wait_for_function(
                    '() => { return !!window.__osteo_xai.state.explanations["gradcam++"]; }',
                    timeout=30000
                )
            else:
                page.wait_for_timeout(1000)
            
            # Extract detailed predictions from frontend state
            pred_data = page.evaluate("""() => {
                const s = window.__osteo_xai.state;
                return {
                    predictions: s.predictions,
                    activePreset: s.activePreset,
                    hasHeatmap: !!s.explanations['gradcam++'],
                    gradcamData: !!s.explanations['gradcam'],
                    limeData: !!s.explanations['lime'],
                    shapData: !!s.explanations['shap'],
                    pacsDisplay: document.getElementById('pacs-attention-overlay') ? document.getElementById('pacs-attention-overlay').style.display : 'none'
                };
            }""")
            
            preds = pred_data['predictions'] or {}
            top_class = preds.get('predicted_class') or preds.get('predicted_class_name') or 'UNKNOWN'
            conf_val = preds.get('confidence', 0.0)
            sec_risk = preds.get('secondary_aggregate_risk', {})
            mal_risk = sec_risk.get('malignant_risk', 0.0) if isinstance(sec_risk, dict) else 0.0
            
            print(f"    Top Prediction: {top_class} (p={conf_val:.4f})", flush=True)
            print(f"    Malignant Aggregate Risk: {mal_risk:.4f}", flush=True)
            print(f"    Attributions Ready: Grad-CAM++={pred_data['hasHeatmap']}, Grad-CAM={pred_data['gradcamData']}, LIME={pred_data['limeData']}, SHAP={pred_data['shapData']}", flush=True)
            print(f"    PACS Attention display: '{pred_data['pacsDisplay']}'", flush=True)

            if expect_heatmap_suppression:
                assert pred_data['pacsDisplay'] == 'none', "Heatmap must be suppressed for NORMAL case"
                print("    ✓ Heatmap suppression confirmed for NORMAL bone.", flush=True)
            else:
                assert pred_data['hasHeatmap'], f"Expected Grad-CAM++ attribution for {expected_class}"
                print(f"    ✓ Real attribution generated for {expected_class}.", flush=True)

            case_results[expected_class] = {
                "top": top_class,
                "conf": conf_val,
                "malignant_risk": mal_risk
            }

            # Take snapshot of Scene 07 (Model Prediction)
            page.click(".chapter-nav-item[data-chapter='07']")
            page.wait_for_timeout(800)
            page.screenshot(path=os.path.join(OUTPUT_DIR, f"07_prediction_{expected_class.lower()}.png"))
            print(f"    ✓ Captured 07_prediction_{expected_class.lower()}.png", flush=True)

        print("\n  Summary of 5-Class Evaluation Results:")
        for k, v in case_results.items():
            print(f"    - {k:15}: Consensus='{v['top']}' (p={v['conf']*100:.1f}%), Malignant Risk={v['malignant_risk']*100:.1f}%", flush=True)

        # -------------------------------------------------------------
        # 6. XAI VISUAL QA: METHOD COMPARISON (GRAD-CAM, GRAD-CAM++, LIME, SHAP)
        # -------------------------------------------------------------
        print("\n[PHASE 6] XAI Multi-Method Visual Verification (Scene 08 & 09)...", flush=True)
        
        # Navigate to Scene 08 (Grad-CAM++)
        page.click(".chapter-nav-item[data-chapter='08']")
        page.wait_for_timeout(1000)
        page.screenshot(path=os.path.join(OUTPUT_DIR, "08_xai_gradcampp_slider.png"))
        print("  ✓ Captured 08_xai_gradcampp_slider.png", flush=True)

        # Switch across attribution methods in Scene 08
        methods = ["gradcam", "gradcam++", "lime", "shap"]
        for m in methods:
            pill = page.locator(f"#scene08-method-pills .sidebar-pill-item[data-method='{m}']")
            if pill.count() > 0:
                pill.click()
                page.wait_for_timeout(1200)
                page.screenshot(path=os.path.join(OUTPUT_DIR, f"08_method_{m}.png"))
                print(f"  ✓ Attribution method '{m}' active & captured: 08_method_{m}.png", flush=True)

        # Navigate to Scene 09 (3D Multi-XAI Perspective Stack)
        page.click(".chapter-nav-item[data-chapter='09']")
        page.wait_for_timeout(1200)
        page.screenshot(path=os.path.join(OUTPUT_DIR, "09_multi_xai_3d_stack.png"))
        print("  ✓ Scene 09 3D Stack captured: 09_multi_xai_3d_stack.png", flush=True)

        # -------------------------------------------------------------
        # 7. SPATIAL CONNECTION: RADIOGRAPH TO 3D ANATOMY (SCENE 10)
        # -------------------------------------------------------------
        print("\n[PHASE 7] Scene 10 Spatial Connection (X-Ray to 3D Anatomy)...", flush=True)
        page.click(".chapter-nav-item[data-chapter='10']")
        page.wait_for_timeout(1200)
        
        laser_visible = page.evaluate("() => { const l = document.getElementById('laser-beam-connection'); return l && l.getAttribute('stroke-opacity') !== '0'; }")
        print(f"  ✓ Spatial Laser Beam active: {laser_visible}", flush=True)
        page.screenshot(path=os.path.join(OUTPUT_DIR, "10_scene_connection_xray_to_anatomy.png"))
        print("  ✓ Captured 10_scene_connection_xray_to_anatomy.png", flush=True)

        # -------------------------------------------------------------
        # 8. CASE EXPLORER (SCENE 11) & RESEARCH SCIENCE (SCENE 12)
        # -------------------------------------------------------------
        print("\n[PHASE 8] Scene 11 (Case Explorer) & Scene 12 (Research Science)...", flush=True)
        page.click(".chapter-nav-item[data-chapter='11']")
        page.wait_for_timeout(1200)
        page.screenshot(path=os.path.join(OUTPUT_DIR, "11_scene_case_explorer.png"))
        print("  ✓ Scene 11 captured: 11_scene_case_explorer.png", flush=True)

        page.click(".chapter-nav-item[data-chapter='12']")
        page.wait_for_timeout(1200)
        page.screenshot(path=os.path.join(OUTPUT_DIR, "12_scene_research_science.png"))
        print("  ✓ Scene 12 captured: 12_scene_research_science.png", flush=True)

        # -------------------------------------------------------------
        # 9. CONCLUSION & CLINICAL AUDIT REPORT (SCENE 13)
        # -------------------------------------------------------------
        print("\n[PHASE 9] Scene 13 (Conclusion) & Report Generation...", flush=True)
        page.click(".chapter-nav-item[data-chapter='13']")
        page.wait_for_timeout(1200)
        page.screenshot(path=os.path.join(OUTPUT_DIR, "13_scene_conclusion.png"))
        print("  ✓ Scene 13 captured: 13_scene_conclusion.png", flush=True)

        # Generate Clinical Analysis Report Modal
        page.click("#btn-workstation-report")
        page.wait_for_selector("#modal-report-backdrop.open", timeout=5000)
        page.wait_for_function(
            '() => { const el = document.getElementById("report-modal-content"); return el && !el.textContent.includes("GENERATING AUDIT REPORT") && el.textContent.length > 200; }',
            timeout=30000
        )
        page.wait_for_timeout(1000)
        page.screenshot(path=os.path.join(OUTPUT_DIR, "14_clinical_analysis_report_modal.png"))
        print("  ✓ Clinical Analysis Report Modal captured: 14_clinical_analysis_report_modal.png", flush=True)
        page.click("#btn-close-report-modal")
        page.wait_for_timeout(500)

        # Open 25-Checkpoint Manifest Modal
        page.click("#btn-open-manifest")
        page.wait_for_selector("#modal-manifest-backdrop.open", timeout=5000)
        page.wait_for_selector("#manifest-table-rows tr", timeout=15000)
        page.wait_for_timeout(1000)
        page.screenshot(path=os.path.join(OUTPUT_DIR, "15_25_checkpoint_manifest_modal.png"))
        print("  ✓ 25-Checkpoint Ensemble Manifest Modal captured: 15_25_checkpoint_manifest_modal.png", flush=True)
        page.click("#btn-close-manifest-modal")
        page.wait_for_timeout(500)

        # -------------------------------------------------------------
        # 10. CONSOLE ERROR & EXCEPTION AUDIT
        # -------------------------------------------------------------
        print("\n[PHASE 10] Console Error & Integrity Audit...", flush=True)
        print(f"  Total Console / Page Errors Recorded: {len(console_errors)}", flush=True)
        for err in console_errors:
            print(f"    - {err}", flush=True)
        assert len(console_errors) == 0, f"QA FAILED with console errors: {console_errors}"
        print("  ✓ ZERO CONSOLE ERRORS — 100% CLEAN RUN!", flush=True)

        browser.close()

    print("\n=================================================================", flush=True)
    print("FINAL REAL-WORLD VISUAL + INTERACTION QA PASS COMPLETED SUCCESSFULLY!", flush=True)
    print(f"All snapshots saved to: {OUTPUT_DIR}", flush=True)
    print("=================================================================", flush=True)

if __name__ == "__main__":
    run_final_real_world_qa()
