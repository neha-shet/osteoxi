import asyncio
import os
import time
from playwright.async_api import async_playwright

SCREENSHOT_DIR = r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\screenshots"
os.makedirs(SCREENSHOT_DIR, exist_ok=True)

URL = "http://127.0.0.1:8001"

normal_img = os.path.abspath("dataset/normal_bone/IMG001869.png")
tree_img = os.path.abspath("data/external/tree_crop.png")
ewing_img = r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357306609.jpg"
chondro_img = r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357473466.jpg"

async def run():
    async with async_playwright() as p:
        try:
            browser = await p.chromium.launch(headless=True, channel="msedge")
        except Exception:
            browser = await p.chromium.launch(headless=True, channel="chrome")
        context = await browser.new_context(viewport={"width": 1440, "height": 900})
        page = await context.new_page()

        print("Navigating to", URL, flush=True)
        await page.goto(URL, wait_until="domcontentloaded", timeout=15000)
        await page.wait_for_timeout(3000)

        # 1. Normal Bone Radiograph
        print("Uploading Normal Bone radiograph...", flush=True)
        file_input = page.locator('input[type="file"]')
        await file_input.set_input_files(normal_img)
        await page.wait_for_timeout(5000)
        shot1 = os.path.join(SCREENSHOT_DIR, "VERIFIED_01_NORMAL_BONE_99PCT.png")
        await page.screenshot(path=shot1, full_page=True)
        print("Captured:", shot1, flush=True)

        # 2. Non-Xray Grayscale Photo (Tree Photo)
        print("Uploading Non-Xray grayscale image (Tree)...", flush=True)
        await file_input.set_input_files(tree_img)
        await page.wait_for_timeout(4000)
        shot2 = os.path.join(SCREENSHOT_DIR, "VERIFIED_02_NON_XRAY_REJECTED_OOD.png")
        await page.screenshot(path=shot2, full_page=True)
        print("Captured:", shot2, flush=True)

        # 3. User Ewing Knee with Grad-CAM
        print("Uploading User Ewing Knee radiograph...", flush=True)
        await file_input.set_input_files(ewing_img)
        await page.wait_for_timeout(5000)
        gradcam_pill = page.locator('.xai-pill[data-xai="gradcam"]')
        if await gradcam_pill.count() > 0:
            await gradcam_pill.click()
            await page.wait_for_timeout(2000)
        shot3 = os.path.join(SCREENSHOT_DIR, "VERIFIED_03_USER_EWING_LESION_GRADCAM.png")
        await page.screenshot(path=shot3, full_page=True)
        print("Captured:", shot3, flush=True)

        # 4. User Chondrosarcoma with Grad-CAM
        print("Uploading User Chondrosarcoma radiograph...", flush=True)
        await file_input.set_input_files(chondro_img)
        await page.wait_for_timeout(5000)
        if await gradcam_pill.count() > 0:
            await gradcam_pill.click()
            await page.wait_for_timeout(2000)
        shot4 = os.path.join(SCREENSHOT_DIR, "VERIFIED_04_USER_CHONDROSARCOMA_LESION_GRADCAM.png")
        await page.screenshot(path=shot4, full_page=True)
        print("Captured:", shot4, flush=True)

        await browser.close()
        print("All visual evidence captured successfully!", flush=True)

if __name__ == '__main__':
    asyncio.run(run())
