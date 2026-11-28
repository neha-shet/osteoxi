from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    page = b.new_page()
    page.goto('http://127.0.0.1:8001/', wait_until='load')
    rules = page.evaluate('''() => {
        const el = document.getElementById("scene-01-void");
        const matched = [];
        for (const sheet of document.styleSheets) {
            try {
                for (const rule of sheet.cssRules) {
                    try {
                        if (rule.selectorText && el.matches(rule.selectorText)) {
                            matched.push({
                                selector: rule.selectorText,
                                bg: rule.style.background,
                                bgImage: rule.style.backgroundImage,
                                bgColor: rule.style.backgroundColor
                            });
                        }
                    } catch(e) {}
                }
            } catch(e) {}
        }
        return matched;
    }''')
    for r in rules:
        print(r)
    b.close()
