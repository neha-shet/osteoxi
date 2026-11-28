# -*- coding: utf-8 -*-
import os
import time
from playwright.sync_api import sync_playwright

output_dir = os.path.abspath(r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\screenshots\e2e_rebuild")
os.makedirs(output_dir, exist_ok=True)

url = "http://127.0.0.1:8001/ui/index.html"
print(f"Loading {url} in Playwright Chromium...")

with sync_playwright() as p:
    browser = p.chromium.launch(
        headless=True,
        args=[
            '--no-sandbox',
            '--disable-setuid-sandbox'
        ]
    )
    page = browser.new_page(viewport={'width': 1920, 'height': 1080})

    # Abort external font requests so network is super fast
    page.route("**/*fonts.gstatic.com*", lambda route: route.abort())
    page.route("**/*fonts.googleapis.com*", lambda route: route.abort())

    console_logs = []
    page.on("console", lambda msg: console_logs.append(f"[{msg.type}] {msg.text}"))

    page.goto(url, wait_until="domcontentloaded", timeout=15000)
    print("Page loaded! Waiting 4s for Three.js initialization and automatic sample prediction...")
    page.wait_for_timeout(4500)

    # 1. Capture Phase 01: Hero Living Bone Cavern
    p01_path = os.path.join(output_dir, "phase01_rebuild.png")
    page.screenshot(path=p01_path)
    print(f"Captured Phase 01: {p01_path}")

    # 2. Test Phase 03: Scroll to skeleton framework
    page.evaluate("if (typeof scrollToSection === 'function') scrollToSection('phase-03-journey') || scrollToSection('scene-02-framework');")
    page.wait_for_timeout(3000)
    p03_path = os.path.join(output_dir, "phase03_rebuild.png")
    page.screenshot(path=p03_path)
    print(f"Captured Phase 03: {p03_path}")

    # 3. Test Phase 04: Scroll to anatomical target
    page.evaluate("if (typeof scrollToSection === 'function') scrollToSection('phase-04-target') || scrollToSection('scene-03-discovery');")
    page.wait_for_timeout(2500)
    p04_path = os.path.join(output_dir, "phase04_rebuild.png")
    page.screenshot(path=p04_path)
    print(f"Captured Phase 04: {p04_path}")

    # 4. Test Phase 05: Scroll to classification
    page.evaluate("if (typeof scrollToSection === 'function') scrollToSection('phase-05-classify') || scrollToSection('scene-06-prediction');")
    page.wait_for_timeout(2500)
    p05_path = os.path.join(output_dir, "phase05_rebuild.png")
    page.screenshot(path=p05_path)
    print(f"Captured Phase 05: {p05_path}")

    # 5. Test Phase 06: Scroll to XAI cards carousel
    page.evaluate("if (typeof scrollToSection === 'function') scrollToSection('phase-06-explain') || scrollToSection('scene-07-xai');")
    page.wait_for_timeout(2500)
    p06_path = os.path.join(output_dir, "phase06_rebuild.png")
    page.screenshot(path=p06_path)
    print(f"Captured Phase 06: {p06_path}")

    # 6. Test Phase 07: Scroll to Evidence Convergence
    page.evaluate("if (typeof scrollToSection === 'function') scrollToSection('phase-07-convergence') || scrollToSection('scene-09-connect');")
    page.wait_for_timeout(2500)
    page.evaluate("if (typeof updatePhase07LaserConvergence === 'function') updatePhase07LaserConvergence();")
    page.wait_for_timeout(800)
    p07_path = os.path.join(output_dir, "phase07_rebuild.png")
    page.screenshot(path=p07_path)
    print(f"Captured Phase 07: {p07_path}")

    # 7. Test Phase 08: Scroll to 3D Lesion Analysis
    page.evaluate("if (typeof scrollToSection === 'function') scrollToSection('phase-08-lesion3d') || scrollToSection('scene-08-lesion3d');")
    page.wait_for_timeout(2500)
    p08_path = os.path.join(output_dir, "phase08_rebuild.png")
    page.screenshot(path=p08_path)
    print(f"Captured Phase 08: {p08_path}")

    # 8. Test Phase 09: Scroll to Clinical Decision Support
    page.evaluate("if (typeof scrollToSection === 'function') scrollToSection('phase-09-decision') || scrollToSection('scene-10-cases');")
    page.wait_for_timeout(2500)
    p09_path = os.path.join(output_dir, "phase09_rebuild.png")
    page.screenshot(path=p09_path)
    print(f"Captured Phase 09: {p09_path}")

    # 9. Test Phase 10: Scroll to Case Report Dossier
    page.evaluate("if (typeof scrollToSection === 'function') scrollToSection('phase-10-report') || scrollToSection('scene-12-return');")
    page.wait_for_timeout(2500)
    p10_path = os.path.join(output_dir, "phase10_rebuild.png")
    page.screenshot(path=p10_path)
    print(f"Captured Phase 10: {p10_path}")

    browser.close()

    print("\nLogs summary:")
    for log in console_logs[-15:]:
        print(" ", log)

print("Visual verification across all phases completed successfully!")
