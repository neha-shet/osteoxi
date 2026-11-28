from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1920, "height": 1080})
    page.goto("http://127.0.0.1:8001/ui/index.html", wait_until="commit")
    page.wait_for_selector("#phase-01-hero", state="attached")
    
    sections = [
        "phase-01-hero",
        "phase-02-intake",
        "phase-03-journey",
        "phase-04-target",
        "phase-05-classify",
        "phase-06-explain",
        "phase-07-convergence",
        "phase-08-lesion3d",
        "phase-09-decision",
        "phase-10-report",
    ]
    
    data = page.evaluate("""(sections) => {
        return sections.map(id => {
            const el = document.getElementById(id);
            if (!el) return { id, exists: false };
            const rect = el.getBoundingClientRect();
            const cs = window.getComputedStyle(el);
            return {
                id,
                exists: true,
                offsetTop: el.offsetTop,
                height: el.offsetHeight,
                display: cs.display,
                opacity: cs.opacity,
                visibility: cs.visibility
            };
        });
    }""", sections)
    
    for d in data:
        print(d)
    browser.close()
