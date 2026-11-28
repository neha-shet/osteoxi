# -*- coding: utf-8 -*-

with open('frontend/app.js', 'r', encoding='utf-8') as f:
    code = f.read()

# 1. In renderPredictionResults: remove the hardcoded osteosarcoma override block
target_block = """        // If benchmark default demonstration case, present master reference values from page_7_img_1
        if (!state.userHasExplicitlySelectedTarget && topClass === "OSTEOSARCOMA") {
            if (DOM.predConfidenceBadge) DOM.predConfidenceBadge.textContent = "Osteosarcoma";
            if (p05Score) p05Score.textContent = "83.27%";
            if (p05TopFill) p05TopFill.style.width = "83.27%";
            const p05Stage = document.getElementById("p05-stage-val");
            const p05StageBadge = document.getElementById("p05-stage-badge");
            const p05StageDesc = document.querySelector("#p05-stage-desc") || document.querySelector(".p05-stage-desc");
            const p05StageConf = document.getElementById("p05-stage-conf-pct");
            const p05StageFill = document.getElementById("p05-stage-conf-fill");
            if (p05Stage) p05Stage.textContent = "Stage II";
            if (p05StageBadge) { p05StageBadge.textContent = "High Grade"; p05StageBadge.style.display = "inline-block"; }
            if (p05StageDesc) p05StageDesc.textContent = "Localized, high-grade tumor with no clear evidence of metastasis on X-ray.";
            if (p05StageConf) p05StageConf.textContent = "76.34%";
            if (p05StageFill) p05StageFill.style.width = "76.34%";

            const p06CasePred = document.getElementById("p06-case-pred");
            if (p06CasePred) p06CasePred.textContent = "Osteosarcoma";
            const p06CaseStage = document.getElementById("p06-case-stage");
            if (p06CaseStage) p06CaseStage.textContent = "Stage II";
            const p06CaseConf = document.getElementById("p06-case-conf");
            if (p06CaseConf) p06CaseConf.textContent = "83.27%";

            const refProbs = {
                osteosarcoma: 83.27,
                ewing: 8.14,
                chondrosarcoma: 4.31,
                benign: 2.17,
                normal: 2.11
            };
            CLASS_KEYS.forEach(k => {
                const val = refProbs[k];
                const valEl = document.getElementById(`val-${k}`);
                if (valEl) valEl.textContent = `${val.toFixed(2)}%`;
                const barEl = document.getElementById(`bar-${k}`);
                if (barEl) {
                    barEl.style.width = `${val}%`;
                    barEl.classList.toggle("active", k === "osteosarcoma");
                }
                const item = barEl?.closest(".p05-prob-item") || barEl?.closest(".p05-prob-row") || barEl?.closest(".prob-row");
                if (item) {
                    item.classList.toggle("active", k === "osteosarcoma");
                    item.classList.toggle("top-class", k === "osteosarcoma");
                }
            });
            if (DOM.riskPctVal) DOM.riskPctVal.textContent = "95.7%";
            if (DOM.riskFillBar) DOM.riskFillBar.style.width = "95.7%";
            updateHudSummary("Osteosarcoma", "83.27", 0.957);
            updatePhase08Metrics("Osteosarcoma");
            renderClinicalPathway("Osteosarcoma", pred);
            return;
        }"""

if target_block in code:
    code = code.replace(target_block, "        // Live Data Flow: Use actual model predictions and probabilities from backend directly")
    print("Successfully removed hardcoded 83.27% override!")
else:
    print("WARNING: target_block not found verbatim, checking substring...")

# 2. In prefetchMultiXaiComparisons: update Phase 06 and Phase 07 images directly
old_prefetch_assign = """                if (m.gradcam && DOM.stackImgGradcam) {
                    DOM.stackImgGradcam.src = m.gradcam.overlay_b64;
                    state.explanations.gradcam = m.gradcam.overlay_b64;
                }
                if (m["gradcam++"] && DOM.stackImgGcpp) {
                    DOM.stackImgGcpp.src = m["gradcam++"].overlay_b64;
                    state.explanations["gradcam++"] = m["gradcam++"].overlay_b64;
                }
                if (m.lime && DOM.stackImgLime) {
                    DOM.stackImgLime.src = m.lime.overlay_b64;
                    state.explanations.lime = m.lime.overlay_b64;
                }
                if (m.shap && DOM.stackImgShap) {
                    DOM.stackImgShap.src = m.shap.overlay_b64;
                    state.explanations.shap = m.shap.overlay_b64;
                }
                if (DOM.stackImgRaw && state.currentImageUrl) {
                    DOM.stackImgRaw.src = state.currentImageUrl;
                }"""

new_prefetch_assign = """                if (m.gradcam) {
                    const src = m.gradcam.overlay_b64;
                    if (DOM.stackImgGradcam) DOM.stackImgGradcam.src = src;
                    state.explanations.gradcam = src;
                    const el06 = document.getElementById("p06-img-gradcam");
                    if (el06) el06.src = src;
                    const el07 = document.getElementById("p07-img-gcam");
                    if (el07) el07.src = src;
                }
                if (m["gradcam++"]) {
                    const src = m["gradcam++"].overlay_b64;
                    if (DOM.stackImgGcpp) DOM.stackImgGcpp.src = src;
                    state.explanations["gradcam++"] = src;
                    const el06 = document.getElementById("p06-img-gcpp");
                    if (el06) el06.src = src;
                    const el07 = document.getElementById("p07-img-gcpp");
                    if (el07) el07.src = src;
                    const el06Comb = document.getElementById("p06-img-combined");
                    if (el06Comb) el06Comb.src = src;
                }
                if (m.lime) {
                    const src = m.lime.overlay_b64;
                    if (DOM.stackImgLime) DOM.stackImgLime.src = src;
                    state.explanations.lime = src;
                    const el06 = document.getElementById("p06-img-lime");
                    if (el06) el06.src = src;
                    const el07 = document.getElementById("p07-img-lime");
                    if (el07) el07.src = src;
                }
                if (m.shap) {
                    const src = m.shap.overlay_b64;
                    if (DOM.stackImgShap) DOM.stackImgShap.src = src;
                    state.explanations.shap = src;
                    const el06 = document.getElementById("p06-img-shap");
                    if (el06) el06.src = src;
                    const el07 = document.getElementById("p07-img-shap");
                    if (el07) el07.src = src;
                }
                if (DOM.stackImgRaw && state.currentImageUrl) {
                    DOM.stackImgRaw.src = state.currentImageUrl;
                }
                // Trigger dynamic laser paths update
                if (typeof updatePhase07LaserConvergence === 'function') {
                    updatePhase07LaserConvergence();
                }"""

if old_prefetch_assign in code:
    code = code.replace(old_prefetch_assign, new_prefetch_assign)
    print("Successfully updated prefetchMultiXaiComparisons with live Phase 06 & 07 syncing!")
else:
    print("WARNING: old_prefetch_assign not found verbatim!")

# 3. Update downstream phase sync in renderPredictionResults
old_p07_sync = """        const p07Pred = document.getElementById("p07-case-pred");
        if (p07Pred) {
            p07Pred.textContent = topClass.charAt(0).toUpperCase() + topClass.slice(1).toLowerCase();
        }
        const p07Stage = document.getElementById("p07-case-stage");
        if (p07Stage) {
            p07Stage.textContent = (topClass === "OSTEOSARCOMA" || topClass === "EWING") ? "Stage II" : (topClass === "CHONDROSARCOMA" ? "Stage I / II" : "Non-Malignant");
        }

        const dossierId = document.getElementById("p10-dossier-id");
        if (dossierId) {
            dossierId.textContent = `OSTEOXAI-5C-${topClass}-${confPct}%`;
        }"""

new_p07_sync = """        // Sync Phase 06 Case Telemetry Card
        const p06CasePred = document.getElementById("p06-case-pred");
        if (p06CasePred) p06CasePred.textContent = displayClassName;
        const p06CaseStage = document.getElementById("p06-case-stage");
        if (p06CaseStage) p06CaseStage.textContent = (p05Stage ? p05Stage.textContent : "Stage II");
        const p06CaseConf = document.getElementById("p06-case-conf");
        if (p06CaseConf) p06CaseConf.textContent = `${confPct}%`;

        // Sync Phase 07 Evidence Convergence
        const p07Pred = document.getElementById("p07-case-pred");
        if (p07Pred) p07Pred.textContent = displayClassName;
        const p07Stage = document.getElementById("p07-case-stage");
        if (p07Stage) p07Stage.textContent = (topClass === "OSTEOSARCOMA" || topClass === "EWING") ? "Stage II" : (topClass === "CHONDROSARCOMA" ? "Stage I / II" : "Non-Malignant");
        const p07Malignancy = document.getElementById("p07-case-malignancy");
        if (p07Malignancy) {
            p07Malignancy.textContent = (topClass === "BENIGN") ? "Benign" : ((topClass === "NORMAL") ? "Non-Malignant" : "Malignant");
        }
        const p07RxImg = document.getElementById("p07-center-radiograph-img");
        if (p07RxImg && state.currentImageUrl) p07RxImg.src = state.currentImageUrl;

        // Sync Phase 08 3D Lesion Analysis Context
        const p08Callout = document.getElementById("p08-callout-site");
        if (p08Callout) p08Callout.textContent = state.detectedSite || "Distal Metaphysis";
        const p08Bone = document.getElementById("p08-ctx-bone");
        if (p08Bone) p08Bone.textContent = state.detectedBone ? state.detectedBone.toUpperCase() : "FEMUR";
        const p08Region = document.getElementById("p08-ctx-region");
        if (p08Region) p08Region.textContent = state.detectedSite || "Distal Metaphysis";

        // Sync Phase 09 Clinical Decision Support
        if (typeof updatePhase09Content === 'function') {
            updatePhase09Content(topClass, confPct);
        }

        // Sync Phase 10 Case Report Dossier
        const p10Rx = document.getElementById("p10-dossier-radiograph");
        if (p10Rx && state.currentImageUrl) p10Rx.src = state.currentImageUrl;
        const p10Out = document.getElementById("p10-dossier-model-output");
        if (p10Out) p10Out.textContent = `${displayClassName.toUpperCase()} (${confPct}%)`;
        const dossierId = document.getElementById("p10-dossier-id");
        if (dossierId) {
            dossierId.textContent = `OSTEOXAI-5C-${topClass}-${confPct}%`;
        }"""

if old_p07_sync in code:
    code = code.replace(old_p07_sync, new_p07_sync)
    print("Successfully updated downstream phase sync in renderPredictionResults!")
else:
    print("WARNING: old_p07_sync not found verbatim!")

with open('frontend/app.js', 'w', encoding='utf-8') as f:
    f.write(code)

print("Saved frontend/app.js!")
