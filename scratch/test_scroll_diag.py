from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    page = b.new_page(viewport={'width': 1920, 'height': 1080})
    page.goto('http://127.0.0.1:8001/', wait_until='networkidle')
    page.wait_for_timeout(2000)

    # Click chapter 3 item
    page.click(".chapter-nav-item[data-chapter='03']")
    page.wait_for_timeout(2000)

    page.screenshot(path="scratch/final_qa_artifacts/test_scene03.png")
    print("Saved test_scene03.png")
    b.close()
