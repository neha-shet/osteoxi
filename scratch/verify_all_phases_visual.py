# -*- coding: utf-8 -*-
import os
import time
from playwright.sync_api import sync_playwright

output_dir = os.path.abspath(r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\screenshots\e2e_rebuild")
os.makedirs(output_dir, exist_ok=True)

file_path = os.path.abspath(r"frontend\investigational_5class\index.html")
file_url = f"file:///{file_path.replace(os.sep, '/')}"

print(f"Loading {file_url} in Playwright Chromium...")

with sync_playwright() as p:
    browser = p.chromium.launch(
        headless=True,
        args=[
            '--no-sandbox',
            '--disable-setuid-sandbox',
            '--allow-file-access-from-files',
            '--disable-web-security'
        ]
    )
    page = browser.new_page(viewport={'width': 1920, 'height': 1080})

    # Abort external font requests so they don't block loading
    page.route("**/*fonts.gstatic.com*", lambda route: route.abort())
    page.route("**/*fonts.googleapis.com*", lambda route: route.abort())

    # Catch console logs and errors
    console_logs = []
    page.on("console", lambda msg: console_logs.append(f"[{msg.type}] {msg.text}"))

    page.goto(file_url, wait_until="domcontentloaded", timeout=15000)
    print("Page domcontentloaded! Waiting 3.5s for WebGL scene...")
    page.wait_for_timeout(3500)

    # Capture Phase 01: Hero Living Bone Cavern
    p01_path = os.path.join(output_dir, "phase01_rebuild.png")
    page.screenshot(path=p01_path)
    print(f"Captured Phase 01: {p01_path}")

    # Test Phase 03: Scroll to skeleton framework
    page.evaluate("if (typeof scrollToSection === 'function') scrollToSection('phase-03-journey') || scrollToSection('scene-02-framework');")
    page.wait_for_timeout(2500)
    p03_path = os.path.join(output_dir, "phase03_rebuild.png")
    page.screenshot(path=p03_path)
    print(f"Captured Phase 03: {p03_path}")

    # Test Phase 04: Scroll to anatomical target
    page.evaluate("if (typeof scrollToSection === 'function') scrollToSection('phase-04-target') || scrollToSection('scene-03-discovery');")
    page.wait_for_timeout(2000)
    p04_path = os.path.join(output_dir, "phase04_rebuild.png")
    page.screenshot(path=p04_path)
    print(f"Captured Phase 04: {p04_path}")

    # Test Phase 05: Scroll to classification
    page.evaluate("if (typeof scrollToSection === 'function') scrollToSection('phase-05-classify') || scrollToSection('scene-06-prediction');")
    page.wait_for_timeout(2000)
    p05_path = os.path.join(output_dir, "phase05_rebuild.png")
    page.screenshot(path=p05_path)
    print(f"Captured Phase 05: {p05_path}")

    # Test Phase 06: Scroll to XAI cards carousel
    page.evaluate("if (typeof scrollToSection === 'function') scrollToSection('phase-06-explain') || scrollToSection('scene-07-xai');")
    page.wait_for_timeout(2000)
    p06_path = os.path.join(output_dir, "phase06_rebuild.png")
    page.screenshot(path=p06_path)
    print(f"Captured Phase 06: {p06_path}")

    # Test Phase 07: Scroll to Evidence Convergence
    page.evaluate("if (typeof scrollToSection === 'function') scrollToSection('phase-07-convergence') || scrollToSection('scene-09-connect');")
    page.wait_for_timeout(2000)
    page.evaluate("if (typeof updatePhase07LaserConvergence === 'function') updatePhase07LaserConvergence();")
    page.wait_for_timeout(500)
    p07_path = os.path.join(output_dir, "phase07_rebuild.png")
    page.screenshot(path=p07_path)
    print(f"Captured Phase 07: {p07_path}")

    # Test Phase 08: Scroll to 3D Lesion Analysis
    page.evaluate("if (typeof scrollToSection === 'function') scrollToSection('phase-08-lesion3d') || scrollToSection('scene-08-lesion3d');")
    page.wait_for_timeout(2000)
    p08_path = os.path.join(output_dir, "phase08_rebuild.png")
    page.screenshot(path=p08_path)
    print(f"Captured Phase 08: {p08_path}")

    # Test Phase 09: Scroll to Clinical Decision Support
    page.evaluate("if (typeof scrollToSection === 'function') scrollToSection('phase-09-decision') || scrollToSection('scene-10-cases');")
    page.wait_for_timeout(2000)
    p09_path = os.path.join(output_dir, "phase09_rebuild.png")
    page.screenshot(path=p09_path)
    print(f"Captured Phase 09: {p09_path}")

    # Test Phase 10: Scroll to Case Report Dossier
    page.evaluate("if (typeof scrollToSection === 'function') scrollToSection('phase-10-report') || scrollToSection('scene-12-return');")
    page.wait_for_timeout(2000)
    p10_path = os.path.join(output_dir, "phase10_rebuild.png")
    page.screenshot(path=p10_path)
    print(f"Captured Phase 10: {p10_path}")

    browser.close()

    errors = [log for log in console_logs if "[error]" in log]
    print(f"\nCaptured all phases! Total console errors: {len(errors)}")
    for e in errors[:5]:
        print(" Error:", e)

print("Verification run completed!")
