import os
import re

html_path = 'frontend/investigational_5class/index.html'
css_path = 'frontend/investigational_5class/styles.css'

with open(html_path, 'r', encoding='utf-8') as f:
    html = f.read()

# 1. Ensure Scene 02 has spatial callouts
scene02_target = '''                <h2 class="editorial-title">
                    The<br>
                    human<br>
                    framework.
                </h2>
                <p class="editorial-lead">
                    A complex structure. A closer look reveals new possibilities. Every bone presents a distinct matrix pattern, trabecular architecture, and biomechanical stress profile.
                </p>'''

scene02_replacement = '''                <h2 class="editorial-title">
                    The<br>
                    human<br>
                    <em>framework.</em>
                </h2>
                <p class="editorial-lead">
                    A complex structure. A closer look reveals new possibilities.
                </p>
                <div class="scene02-spatial-callouts" aria-hidden="true">
                    <div class="scene02-callout-item" style="top: 22vh; right: 38vw;">
                        <span class="scene02-callout-line"></span>
                        <span>SHOULDER</span>
                    </div>
                    <div class="scene02-callout-item" style="top: 42vh; right: 36vw;">
                        <span class="scene02-callout-line"></span>
                        <span>SPINE</span>
                    </div>
                    <div class="scene02-callout-item" style="top: 64vh; right: 37vw;">
                        <span class="scene02-callout-line"></span>
                        <span>PELVIS</span>
                    </div>
                </div>'''

if scene02_target in html:
    html = html.replace(scene02_target, scene02_replacement)
    print("Injected Scene 02 spatial callouts cleanly.")

# 2. In Scene 08, add image plate overlay if not already present
if 'cinematic_multi_xai_stack.jpg' not in html:
    stack_stage_needle = '<div class="xai-explorer-col-stack" id="xai-stack-stage">'
    stack_stage_replacement = '''<div class="xai-explorer-col-stack" id="xai-stack-stage">
                        <img src="assets/images/cinematic/cinematic_multi_xai_stack.jpg" alt="Spatial Multi-Method XAI Stack" class="scene08-cinematic-stack-bg">'''
    if stack_stage_needle in html:
        html = html.replace(stack_stage_needle, stack_stage_replacement)
        print("Injected Scene 08 cinematic stack plate into index.html.")

# 3. In Scene 11, add research pipeline image plate
if 'cinematic_research_pipeline.jpg' not in html:
    research_grid_needle = '<div class="research-split-grid">'
    research_grid_replacement = '''<div class="research-split-grid">
                    <div class="research-pipeline-visual-col" aria-hidden="true">
                        <img src="assets/images/cinematic/cinematic_research_pipeline.jpg" alt="OsteoXAI 5-Stage Scientific Architecture" class="research-pipeline-plate-img">
                    </div>'''
    if research_grid_needle in html:
        html = html.replace(research_grid_needle, research_grid_replacement)
        print("Injected Scene 11 cinematic research pipeline plate into index.html.")

# 4. In Scene 12, add clean subtitle and disclaimer
scene12_needle = '''                <h2 class="storyboard-uppercase-title" style="margin-bottom: 24px;">
                    <span>FROM IMAGES</span><br>
                    <span>TO</span><br>
                    <span class="red-word">UNDERSTANDING.</span>
                </h2>'''

scene12_replacement = '''                <h2 class="storyboard-uppercase-title">
                    <span>FROM IMAGES</span><br>
                    <span>TO</span><br>
                    <span class="red-word">UNDERSTANDING.</span>
                </h2>
                <div class="scene12-brand-sub">OSTEOXAI</div>
                <div class="scene12-disclaimer">
                    For research and educational use only.<br>
                    Not a clinical diagnostic device.
                </div>'''

if scene12_needle in html:
    html = html.replace(scene12_needle, scene12_replacement)
    print("Injected Scene 12 branding and disclaimer into index.html.")

with open(html_path, 'w', encoding='utf-8') as f:
    f.write(html)

print("index.html successfully updated!")
