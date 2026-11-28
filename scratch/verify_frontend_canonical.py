import os
import time
from playwright.sync_api import sync_playwright

output_dir = "C:/Users/dell/.gemini/antigravity/brain/11d8158d-ed33-4e60-a3a8-82883081b494/screenshots"
os.makedirs(output_dir, exist_ok=True)

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, channel="msedge")
    # 1920x1080 viewport for high definition capture
    page = browser.new_page(viewport={"width": 1920, "height": 1080})

    console_messages = []
    page.on("console", lambda msg: console_messages.append(f"[{msg.type}] {msg.text}"))

    print("Navigating to http://127.0.0.1:8001/ ...")
    page.goto("http://127.0.0.1:8001/", wait_until="domcontentloaded")

    # Give Three.js and GLTF time to decode & render
    time.sleep(3)

    # 1. Capture Hero Section (Section 01)
    hero_el = page.locator("#sec-hero")
    hero_path = os.path.join(output_dir, "CANONICAL_01_HERO_VIEW.png")
    hero_el.screenshot(path=hero_path)
    print(f"Captured: {hero_path}")

    # 2. Capture Section 02 (Anatomy)
    sec2_el = page.locator("#sec-anatomy")
    sec2_el.scroll_into_view_if_needed()
    time.sleep(1)
    sec2_path = os.path.join(output_dir, "CANONICAL_02_ANATOMY.png")
    sec2_el.screenshot(path=sec2_path)
    print(f"Captured: {sec2_path}")

    # 3. Capture Section 03 (The Radiograph)
    sec3_el = page.locator("#sec-radiograph")
    sec3_el.scroll_into_view_if_needed()
    time.sleep(1)
    sec3_path = os.path.join(output_dir, "CANONICAL_03_RADIOGRAPH.png")
    sec3_el.screenshot(path=sec3_path)
    print(f"Captured: {sec3_path}")

    # 4. Capture Section 04 (Lesion Detection)
    sec4_el = page.locator("#sec-detection")
    sec4_el.scroll_into_view_if_needed()
    time.sleep(1)
    sec4_path = os.path.join(output_dir, "CANONICAL_04_DETECTION.png")
    sec4_el.screenshot(path=sec4_path)
    print(f"Captured: {sec4_path}")

    # 5. Capture Section 05 (Explainability Comparison Slider)
    sec5_el = page.locator("#sec-explainability")
    sec5_el.scroll_into_view_if_needed()
    time.sleep(1)
    sec5_path = os.path.join(output_dir, "CANONICAL_05_EXPLAINABILITY_SLIDER.png")
    sec5_el.screenshot(path=sec5_path)
    print(f"Captured: {sec5_path}")

    # 6. Test dragging the slider to 25% and 75%
    slider_container = page.locator("#comparisonSlider")
    box = slider_container.bounding_box()
    if box:
        # Drag to 25%
        page.mouse.move(box["x"] + box["width"] * 0.5, box["y"] + box["height"] * 0.5)
        page.mouse.down()
        page.mouse.move(box["x"] + box["width"] * 0.25, box["y"] + box["height"] * 0.5)
        page.mouse.up()
        time.sleep(0.5)
        slider_drag_path = os.path.join(output_dir, "CANONICAL_05_SLIDER_DRAGGED_25PCT.png")
        sec5_el.screenshot(path=slider_drag_path)
        print(f"Captured: {slider_drag_path}")

    # 7. Capture Section 06 (Understanding)
    sec6_el = page.locator("#sec-understanding")
    sec6_el.scroll_into_view_if_needed()
    time.sleep(1)
    sec6_path = os.path.join(output_dir, "CANONICAL_06_UNDERSTANDING.png")
    sec6_el.screenshot(path=sec6_path)
    print(f"Captured: {sec6_path}")

    # 8. Capture Full Page Story Stream (Default Reference Osteosarcoma Case)
    page.evaluate("window.scrollTo(0, 0)")
    time.sleep(1)
    full_path = os.path.join(output_dir, "CANONICAL_FULL_PAGE_FLOW.png")
    page.screenshot(path=full_path, full_page=True)
    print(f"Captured full page: {full_path}")

    # 9. Test Opening Cases Modal
    page.locator("#openCasesNav").click()
    time.sleep(1)
    cases_modal_path = os.path.join(output_dir, "CANONICAL_07_CASES_MODAL.png")
    page.screenshot(path=cases_modal_path)
    print(f"Captured: {cases_modal_path}")

    # Select Chondrosarcoma to test dynamic case switching
    page.locator(".case-card[data-case='chondrosarcoma']").click()
    time.sleep(2)
    # Ensure cases modal is closed
    if page.locator("#casesModal").is_visible():
        page.locator("#closeCasesModal").click()
        time.sleep(1)

    # 10. Test Opening Full Analysis Modal
    page.locator("#viewFullAnalysisBtn").scroll_into_view_if_needed()
    time.sleep(1)
    page.locator("#viewFullAnalysisBtn").click()
    time.sleep(1)
    analysis_modal_path = os.path.join(output_dir, "CANONICAL_08_ANALYSIS_MODAL.png")
    page.screenshot(path=analysis_modal_path)
    print(f"Captured: {analysis_modal_path}")

    browser.close()

    print("\n--- Browser Console Messages ---")
    for msg in console_messages:
        print(msg)
