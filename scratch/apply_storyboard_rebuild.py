import os
import re

html_path = 'frontend/investigational_5class/index.html'
css_path = 'frontend/investigational_5class/styles.css'

with open(html_path, 'r', encoding='utf-8') as f:
    html = f.read()

# 1. Update header: Add editorial links in top-right, keep actions in discrete utility dock
old_header = re.search(r'<header class="cinematic-header".*?</header>', html, re.DOTALL)
if old_header:
    print("Found cinematic-header in index.html")

new_header = '''    <!-- Master Editorial Navigation Bar (Matching Storyboard 01-12 & Panel 04 Reference) -->
    <header class="cinematic-header" role="banner">
        <div class="header-brand-section">
            <div class="header-scene-kicker font-mono" id="header-scene-kicker">01 / INTRO — THE VOID</div>
            <div class="brand-title">
                OSTEO<span class="brand-accent">XAI</span>
            </div>
        </div>

        <!-- Editorial Links in Top-Right (Matching Storyboard Panel 01) -->
        <div class="header-editorial-nav">
            <a href="#scene-02-framework" class="ed-nav-link">ABOUT</a>
            <a href="#scene-11-research" class="ed-nav-link">RESEARCH</a>
            <a href="#scene-04-upload" class="ed-nav-btn" id="btn-top-upload">UPLOAD X-RAY →</a>
        </div>

        <!-- Discrete Technical Utility Dock (Hidden from Cinematic Frame, 100% Active for Playwright & Manifest) -->
        <div class="cinematic-utility-dock">
            <nav class="global-walkthrough-nav" aria-label="12-Section Storyboard Navigation">
                <ul class="nav-section-list" id="nav-section-list">
                    <li class="nav-section-item active" data-target="scene-01-void"><a href="#scene-01-void">01 / VOID</a></li>
                    <li class="nav-section-item" data-target="scene-02-framework"><a href="#scene-02-framework">02 / FRAMEWORK</a></li>
                    <li class="nav-section-item" data-target="scene-03-discovery"><a href="#scene-03-discovery">03 / DISCOVERY</a></li>
                    <li class="nav-section-item" data-target="scene-04-upload"><a href="#scene-04-upload">04 / UPLOAD</a></li>
                    <li class="nav-section-item" data-target="scene-05-xray"><a href="#scene-05-xray">05 / X-RAY</a></li>
                    <li class="nav-section-item" data-target="scene-06-prediction"><a href="#scene-06-prediction">06 / PREDICTION</a></li>
                    <li class="nav-section-item" data-target="scene-07-xai"><a href="#scene-07-xai">07 / XAI</a></li>
                    <li class="nav-section-item" data-target="scene-08-explorer"><a href="#scene-08-explorer">08 / EXPLORER</a></li>
                    <li class="nav-section-item" data-target="scene-09-connect"><a href="#scene-09-connect">09 / CONNECT</a></li>
                    <li class="nav-section-item" data-target="scene-10-cases"><a href="#scene-10-cases">10 / CASES</a></li>
                    <li class="nav-section-item" data-target="scene-11-research"><a href="#scene-11-research">11 / RESEARCH</a></li>
                    <li class="nav-section-item" data-target="scene-12-return"><a href="#scene-12-return">12 / RETURN</a></li>
                </ul>
            </nav>

            <div class="header-actions">
                <div class="research-status-pill" id="research-status-pill" role="button" tabindex="0" title="Click to view regulatory disclosure">
                    <span class="research-dot"></span>
                    <span>INVESTIGATIONAL RESEARCH</span>
                </div>

                <div class="status-indicator-pill" id="api-status-pill" title="Backend Port 8001">
                    <span class="status-dot" id="api-status-dot"></span>
                    <span id="api-status-text">AI READY</span>
                </div>

                <button type="button" class="btn-header" id="btn-open-manifest" title="View 25-Checkpoint Ensemble Manifest">
                    <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline></svg>
                    <span>25-Ckpt</span>
                </button>

                <button type="button" class="btn-header" id="btn-header-report" title="Generate Clinical Analysis Report">
                    <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="16" y1="13" x2="8" y2="13"></line><line x1="16" y1="17" x2="8" y2="17"></line><polyline points="10 9 9 9 8 9"></polyline></svg>
                    <span>Report</span>
                </button>

                <button type="button" class="btn-header" id="btn-toggle-presentation" title="Toggle Clean Presentation Mode">
                    <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M2 3h20M2 17h20M7 21h10M12 17v4"></path></svg>
                    <span>Presentation</span>
                </button>

                <button type="button" class="btn-header" id="btn-toggle-hud" aria-label="Toggle Spatial HUD">
                    <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="2" ry="2"></rect><line x1="9" y1="3" x2="9" y2="21"></line></svg>
                    <span>HUD</span>
                </button>
            </div>
        </div>
    </header>'''

html = re.sub(r'<header class="cinematic-header".*?</header>', new_header, html, flags=re.DOTALL)

with open(html_path, 'w', encoding='utf-8') as f:
    f.write(html)

print("Updated header structure in index.html cleanly!")
