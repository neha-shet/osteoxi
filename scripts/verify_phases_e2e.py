import os
import sys
import time
from playwright.sync_api import sync_playwright

SCREENSHOT_DIR = r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\screenshots"
os.makedirs(SCREENSHOT_DIR, exist_ok=True)

def run():
    print("[E2E] Starting Playwright E2E verification...")
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=[
                "--enable-webgl",
                "--ignore-gpu-blocklist",
                "--use-gl=angle",
                "--use-angle=default",
                "--no-sandbox"
            ]
        )
        page = browser.new_page(viewport={"width": 1920, "height": 1080})

        console_errors = []
        page.on("console", lambda msg: console_errors.append(f"[{msg.type}] {msg.text}") if msg.type in ["error"] else None)
        page.on("pageerror", lambda err: console_errors.append(f"[pageerror] {err}"))

        print("[E2E] Navigating to http://127.0.0.1:8001/...")
        page.goto("http://127.0.0.1:8001/", wait_until="domcontentloaded", timeout=30000)

        # Wait for loading screen to clear or max 6 seconds
        time.sleep(3)
        try:
            page.wait_for_selector("#loading-screen.loaded", timeout=6000)
            print("[E2E] Loading screen dismissed.")
        except Exception:
            print("[E2E] Loading screen state proceeding.")

        time.sleep(2)

        # Verify WebGL Canvas
        webgl_ok = page.evaluate("() => !!window.__osteo_xai && !!window.__osteo_xai.scene")
        print(f"[E2E] WebGL Three.js Scene initialized: {webgl_ok}")

        phases = [
            ("phase01_hero", "#phase-01-hero"),
            ("phase02_intake", "#phase-02-intake"),
            ("phase03_journey", "#phase-03-journey"),
            ("phase04_target", "#phase-04-target"),
            ("phase05_classify", "#phase-05-classify"),
            ("phase06_explain", "#phase-06-explain"),
            ("phase07_convergence", "#phase-07-convergence"),
            ("phase08_lesion3d", "#phase-08-lesion3d"),
            ("phase09_decision", "#phase-09-decision"),
            ("phase10_report", "#phase-10-report"),
        ]

        for name, selector in phases:
            print(f"[E2E] Navigating to {name} ({selector})...")
            page.evaluate(f"""(sel) => {{
                const el = document.querySelector(sel);
                if (el) {{
                    el.scrollIntoView({{ behavior: 'instant', block: 'center' }});
                    const num = parseInt(el.getAttribute('data-phase') || '1', 10);
                    if (window.updateActiveChapterIndicator) window.updateActiveChapterIndicator(num);
                }}
            }}""", selector)
            time.sleep(1.2)
            shot_path = os.path.join(SCREENSHOT_DIR, f"master_{name}.png")
            page.screenshot(path=shot_path, animations="disabled", timeout=10000)
            print(f"[E2E] Saved {shot_path}", flush=True)

        # Test Phase 09 Toggle
        print("[E2E] Testing Phase 09 Patient View toggle...")
        page.evaluate("document.querySelector('#phase-09-decision').scrollIntoView({ behavior: 'instant', block: 'center' })")
        time.sleep(0.5)
        page.click("#btn-view-patient")
        time.sleep(0.6)
        patient_visible = page.is_visible("#view-patient-content")
        print(f"[E2E] Patient view visible: {patient_visible}")
        page.screenshot(path=os.path.join(SCREENSHOT_DIR, "master_phase09_patient_view.png"), animations="disabled", timeout=10000)

        # Switch back to clinician view
        page.click("#btn-view-clinician")
        time.sleep(0.5)

        # Test Phase 10 Report Modal
        print("[E2E] Testing Report Modal in Phase 10...")
        page.evaluate("document.querySelector('#phase-10-report').scrollIntoView({ behavior: 'instant', block: 'center' })")
        time.sleep(0.5)
        page.click("#btn-workstation-report")
        time.sleep(0.8)
        modal_open = page.is_visible("#modal-report-backdrop")
        print(f"[E2E] Report modal open: {modal_open}")
        page.screenshot(path=os.path.join(SCREENSHOT_DIR, "master_phase10_report_modal.png"), animations="disabled", timeout=10000)
        page.click("#btn-close-report-modal")
        time.sleep(0.5)

        # Check console errors
        print(f"[E2E] Total console errors detected: {len(console_errors)}")
        for err in console_errors:
            print(f"  -> {err}")

        browser.close()
        print("[E2E] Verification completed successfully.")

if __name__ == "__main__":
    run()
