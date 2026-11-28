import difflib
import subprocess

with open("frontend/app.js.bak", "r", encoding="utf-8") as f:
    orig = f.read()

# 1. API_BASE & isLocalEnvironment
pos1 = orig.find('    const API_BASE = window.location.port === "8001"')
end1 = orig.find(': "http://127.0.0.1:8001";', pos1) + len(': "http://127.0.0.1:8001";')
assert pos1 != -1 and end1 != -1

repl1 = '''    function isLocalEnvironment() {
        if (window.location.protocol === "file:") return true;
        const h = (window.location.hostname || "").toLowerCase();
        return h === "localhost"
            || h === "127.0.0.1"
            || h.startsWith("127.")
            || h === "::1"
            || h === "[::1]"
            || h === "0.0.0.0"
            || h.endsWith(".localhost");
    }
    const API_BASE = (window.location.protocol === "file:")
        ? "http://127.0.0.1:8001"
        : (isLocalEnvironment()
            ? ((window.location.port === "8000" || window.location.port === "8001") ? window.location.origin : "http://127.0.0.1:8001")
            : window.location.origin);'''

# 2. State controllers
pos2 = orig.find('        currentXaiMethod: "original",\n        xaiAlpha: 0.65,')
end2 = pos2 + len('        currentXaiMethod: "original",\n        xaiAlpha: 0.65,')
assert pos2 != -1

repl2 = '''        currentXaiMethod: "original",
        activePredictController: null,
        activeExplainController: null,
        activeCompareController: null,
        xaiAlpha: 0.65,'''

# 3. Helpers before resetAllCaseDOM
pos3 = orig.find('    function resetAllCaseDOM() {')
assert pos3 != -1

repl3 = '''    function normalizeXaiMethod(rawMethod) {
        if (!rawMethod || typeof rawMethod !== "string") return "";
        const m = rawMethod.trim().toLowerCase();
        if (m === "gcpp" || m === "gradcam++") return "gradcam++";
        if (m === "saliency" || m === "gradcam") return "gradcam";
        if (m === "shap") return "shap";
        if (m === "lime") return "lime";
        if (m === "original") return "original";
        return m;
    }

    function isValidImagePayload(payload) {
        if (typeof payload !== "string") return false;
        const trimmed = payload.trim();
        if (trimmed.length < 64) return false;
        if (trimmed.startsWith("data:image/")) {
            return /^data:image\\/(?:png|jpeg|jpg|webp);base64,[A-Za-z0-9+/=]+$/.test(trimmed);
        }
        return /^[A-Za-z0-9+/=]+$/.test(trimmed);
    }

    function toImageSrc(payload) {
        if (!isValidImagePayload(payload)) return null;
        const trimmed = payload.trim();
        return trimmed.startsWith("data:") ? trimmed : `data:image/png;base64,${trimmed}`;
    }

    async function safelyDecodeImage(src) {
        if (!src || typeof src !== "string") return false;
        try {
            const img = new Image();
            img.src = src;
            if (typeof img.decode === "function") {
                await img.decode();
                return true;
            }
            return await new Promise((resolve) => {
                img.onload = () => resolve(true);
                img.onerror = () => resolve(false);
            });
        } catch (_) {
            return false;
        }
    }

    function applyTumorStagingDisclosure() {
        const disclaimer = "Tumor stage and histological grade are not evaluated by this 2D projection model. A full 3D volumetric MRI/CT and biopsy are required for Enneking/AJCC staging.";
        const p05Sub = document.getElementById("p05-stage-desc") || document.getElementById("p05-stage-sub");
        if (p05Sub) p05Sub.textContent = disclaimer;
        const p05StageVal = document.getElementById("p05-stage-val");
        if (p05StageVal) p05StageVal.textContent = "NOT EVALUATED (2D PROJECTION ONLY)";
        const p05StageBadge = document.getElementById("p05-stage-badge");
        if (p05StageBadge) p05StageBadge.textContent = "UNSTAGED";
        const p05StageFill = document.getElementById("p05-stage-conf-fill") || document.getElementById("p05-stage-fill");
        if (p05StageFill) p05StageFill.style.width = "0%";
        const p05StagePct = document.getElementById("p05-stage-conf-pct") || document.getElementById("p05-stage-pct");
        if (p05StagePct) p05StagePct.textContent = "N/A";

        const p06Stage = document.getElementById("p06-case-stage");
        if (p06Stage) p06Stage.textContent = "NOT EVALUATED";

        const p07Stage = document.getElementById("p07-case-stage") || document.getElementById("p07-tumor-stage");
        if (p07Stage) p07Stage.textContent = "NOT EVALUATED";
        const p07Grade = document.getElementById("p07-tumor-grade");
        if (p07Grade) p07Grade.textContent = "N/A (2D X-RAY)";
        const p07Sub = document.querySelector(".p07-dossier-stat-sub");
        if (p07Sub) p07Sub.textContent = "(UNSTAGED)";
        const p07Note = document.getElementById("p07-staging-note");
        if (p07Note) p07Note.textContent = disclaimer;

        const p10Stage = document.getElementById("p10-dossier-stage");
        if (p10Stage) p10Stage.textContent = "NOT EVALUATED (2D PROJECTION ONLY)";
        const p10Grade = document.getElementById("p10-dossier-grade");
        if (p10Grade) p10Grade.textContent = "N/A (HISTOLOGY PENDING)";
        const p10StageConf = document.getElementById("p10-dossier-stage-conf");
        if (p10StageConf) p10StageConf.textContent = "N/A";
    }\n\n'''

# 4. resetAllCaseDOM additions
pos4 = orig.find('if (DOM.stackImgShap && state.currentImageUrl) DOM.stackImgShap.src = state.currentImageUrl;\n\n        // Reset Phase 08 Saliency Overlay')
assert pos4 != -1
pos4_insert = orig.find('\n\n        // Reset Phase 08 Saliency Overlay', pos4)

repl4 = '''\n\n            // Reset Phase 06 Card Images to curated fallback reference illustrations until genuine results arrive
            const el06Gradcam = document.getElementById("p06-img-gradcam");
            if (el06Gradcam) el06Gradcam.src = "assets/images/p06_gradcam_ref.png";
            const el06Gcpp = document.getElementById("p06-img-gcpp");
            if (el06Gcpp) el06Gcpp.src = "assets/images/p06_gcpp_ref.png";
            const el06Comb = document.getElementById("p06-img-combined");
            if (el06Comb) el06Comb.src = "assets/images/p06_gcpp_ref.png";
            const el06Lime = document.getElementById("p06-img-lime");
            if (el06Lime) el06Lime.src = "assets/images/p06_lime_ref.png";
            const el06Shap = document.getElementById("p06-img-shap");
            if (el06Shap) el06Shap.src = "assets/images/p06_shap_ref.png";

            applyTumorStagingDisclosure();

            if (state.activePredictController) {
                try { state.activePredictController.abort(); } catch (_) {}
                state.activePredictController = null;
            }
            if (state.activeExplainController) {
                try { state.activeExplainController.abort(); } catch (_) {}
                state.activeExplainController = null;
            }
            if (state.activeCompareController) {
                try { state.activeCompareController.abort(); } catch (_) {}
                state.activeCompareController = null;
            }'''

# 5. checkBackendHealth
pos5 = orig.find('if (DOM.apiStatusDot) DOM.apiStatusDot.classList.remove("offline");\n                if (DOM.apiStatusText) DOM.apiStatusText.textContent = "AI SYSTEM READY • PORT 8001";')
end5 = orig.find('if (DOM.apiStatusText) DOM.apiStatusText.textContent = "API OFFLINE (PORT 8001)";\n        }', pos5) + len('if (DOM.apiStatusText) DOM.apiStatusText.textContent = "API OFFLINE (PORT 8001)";\n        }')
assert pos5 != -1 and end5 != -1

repl5 = '''const portLabel = (API_BASE.includes(":8000")) ? "PORT 8000" : (API_BASE.includes(":8001") ? "PORT 8001" : "API ONLINE");
                if (DOM.apiStatusDot) DOM.apiStatusDot.classList.remove("offline");
                if (DOM.apiStatusText) DOM.apiStatusText.textContent = `AI SYSTEM READY • ${portLabel}`;
                fetchModelManifest();
            } else {
                throw new Error("Non-200");
            }
        } catch (err) {
            console.error("[OSTEOXAI API] Health check failed:", err);
            state.apiReady = false;
            const portLabel = (API_BASE.includes(":8000")) ? "PORT 8000" : (API_BASE.includes(":8001") ? "PORT 8001" : "API");
            if (DOM.apiStatusDot) DOM.apiStatusDot.classList.add("offline");
            if (DOM.apiStatusText) DOM.apiStatusText.textContent = `API OFFLINE (${portLabel})`;
        }'''

# 6. runInferenceOnBlob
pos6 = orig.find('        // Call /investigational/5class/predict\n        try {')
end6 = orig.find('showSystemError("ANALYSIS SERVICE UNAVAILABLE", "Unable to reach the investigational analysis service. Check that backend Port 8001 is running and try again.");\n        }\n    }\n\n    function updateTargetBadge', pos6) + len('showSystemError("ANALYSIS SERVICE UNAVAILABLE", "Unable to reach the investigational analysis service. Check that backend Port 8001 is running and try again.");\n        }')
assert pos6 != -1 and end6 != -1

repl6 = '''        // Call /investigational/5class/predict with 35s timeout and abort controller lifecycle
        if (state.activePredictController) {
            try { state.activePredictController.abort(); } catch (_) {}
            state.activePredictController = null;
        }

        const PREDICT_TIMEOUT_MS = 35000;
        let timedOut = false;
        const predictController = new AbortController();
        state.activePredictController = predictController;
        const predictTimerId = setTimeout(() => {
            timedOut = true;
            predictController.abort();
        }, PREDICT_TIMEOUT_MS);

        try {
            if (state.userHasExplicitlySelectedTarget) {
                if (DOM.predConfidenceBadge) DOM.predConfidenceBadge.textContent = "EVALUATING 25 CHECKPOINTS...";
                if (telemStatus) telemStatus.textContent = "RUNNING ENSEMBLE...";
            }

            if (DOM.stepValidating) DOM.stepValidating.className = "step-chip done";
            if (DOM.stepEnsemble) DOM.stepEnsemble.className = "step-chip active";

            const formData = new FormData();
            formData.append("file", fileBlob);

            const predResp = await fetch(`${API_BASE}/investigational/5class/predict`, {
                method: "POST",
                body: formData,
                signal: predictController.signal
            });

            if (predResp.ok) {
                if (sessionToken !== state.evalSessionId || fileBlob !== state.currentImageBlob || state.activePredictController !== predictController) {
                    console.log(`[OSTEOXAI] Superseded prediction discarded (${sessionToken} != ${state.evalSessionId})`);
                    return;
                }
                if (DOM.pacsOodOverlay) DOM.pacsOodOverlay.style.display = "none";
                if (telemValidation) telemValidation.textContent = "VERIFIED RADIOGRAPH";
                if (telemStatus) telemStatus.textContent = "PASS • MONOCHROME";

                const predData = await predResp.json();
                if (sessionToken !== state.evalSessionId || fileBlob !== state.currentImageBlob || state.activePredictController !== predictController) {
                    console.log(`[OSTEOXAI] Stale prediction session discarded (${sessionToken} != ${state.evalSessionId})`);
                    return;
                }
                console.log("[OSTEOXAI] Prediction result:", predData);
                state.predictions = predData;

                if (DOM.stepEnsemble) DOM.stepEnsemble.className = "step-chip done";
                if (DOM.stepEvidence) DOM.stepEvidence.className = "step-chip active";

                let topClass = (predData.predicted_class || predData.predicted_class_name || "").toUpperCase();
                let topIndex = predData.predicted_class_index !== undefined ? predData.predicted_class_index : (CLASS5_TO_IDX[topClass] !== undefined ? CLASS5_TO_IDX[topClass] : 1);

                state.selectedTargetClass = topClass;
                state.selectedTargetIndex = topIndex;
                updateTargetBadge(topClass, topIndex);
                renderPredictionResults(predData);

                // Update Anatomical Focus dynamically: only display preset anatomical tags if validated reference; else NOT AVAILABLE
                if (presetInfo && presetInfo.site && presetInfo.bone) {
                    updateAnatomicalFocus(presetInfo.site, presetInfo.bone, true);
                } else {
                    updateAnatomicalFocus("NOT AVAILABLE (2D RADIOGRAPH ONLY)", "unspecified", false);
                }

                // Update Phase 10 Dossier Status
                const p10Id = document.getElementById("p10-dossier-id");
                if (p10Id) {
                    const caseNum = String(sessionToken).padStart(4, '0');
                    p10Id.textContent = `OSTEOXAI-5C-CASE-${caseNum}`;
                }
                const dspText = document.getElementById("dossier-status-text");
                if (dspText) dspText.textContent = "REPORT READY";
                const dspDot = document.querySelector(".dsp-dot");
                if (dspDot) dspDot.classList.remove("red-pulse");

                // Fetch Grad-CAM++ for explanation
                if (topClass === "NORMAL" && !state.userHasExplicitlySelectedTarget) {
                    console.log("[OSTEOXAI] Healthy Normal Bone confirmed. Suppressing XAI attribution heatmaps.");
                    state.currentXaiMethod = "original";
                    if (DOM.pacsImgAttention) {
                        DOM.pacsImgAttention.style.display = "none";
                        DOM.pacsImgAttention.removeAttribute('src');
                        DOM.pacsImgAttention.src = "";
                    }
                    if (DOM.wipeImgOverlay && state.currentImageUrl) DOM.wipeImgOverlay.src = state.currentImageUrl;
                    if (DOM.stackImgGradcam && state.currentImageUrl) DOM.stackImgGradcam.src = state.currentImageUrl;
                    if (DOM.stackImgGcpp && state.currentImageUrl) DOM.stackImgGcpp.src = state.currentImageUrl;
                    if (DOM.stackImgLime && state.currentImageUrl) DOM.stackImgLime.src = state.currentImageUrl;
                    if (DOM.stackImgShap && state.currentImageUrl) DOM.stackImgShap.src = state.currentImageUrl;
                    if (DOM.pacsStatusMsg) DOM.pacsStatusMsg.textContent = "HEALTHY NORMAL BONE: Heatmaps suppressed";
                    if (DOM.xaiTargetClarify) DOM.xaiTargetClarify.textContent = "Healthy normal bone: Explainable AI heatmaps are suppressed as no pathological tumor lesion is present.";
                    if (DOM.stepEvidence) DOM.stepEvidence.className = "step-chip done";
                    if (DOM.stepReady) DOM.stepReady.className = "step-chip active done";
                } else {
                    if (sessionToken !== state.evalSessionId || fileBlob !== state.currentImageBlob) return;
                    await fetchXaiExplanation("gradcam++", sessionToken, fileBlob);
                    if (sessionToken === state.evalSessionId && fileBlob === state.currentImageBlob) {
                        prefetchMultiXaiComparisons(fileBlob, topClass, sessionToken);
                    }
                }
            } else {
                if (sessionToken !== state.evalSessionId || fileBlob !== state.currentImageBlob) {
                    return;
                }
                const errData = await predResp.json().catch(() => null);
                if (predResp.status === 400 && errData && errData.detail?.error === "OUT_OF_DISTRIBUTION_INPUT_REJECTED") {
                    console.warn("[OSTEOXAI] OOD rejected:", errData.detail);
                    if (DOM.pacsOodCode) DOM.pacsOodCode.textContent = errData.detail.error_code || "NON_MEDICAL_COLOR_IMAGE";
                    if (DOM.pacsOodReason) DOM.pacsOodReason.textContent = errData.detail.message || "Non-medical image rejected.";
                    if (DOM.pacsOodOverlay) DOM.pacsOodOverlay.style.display = "flex";
                    if (telemValidation) telemValidation.textContent = "REJECTED (OOD)";
                    if (telemStatus) telemStatus.textContent = "NON-RADIOGRAPH";
                    if (DOM.analysisStepperWrap) DOM.analysisStepperWrap.style.display = "none";
                    return;
                }
                throw new Error(`Predict HTTP ${predResp.status}`);
            }
        } catch (err) {
            if (sessionToken !== state.evalSessionId || fileBlob !== state.currentImageBlob) {
                console.log(`[OSTEOXAI] Superseded prediction discarded (${sessionToken} != ${state.evalSessionId})`);
                return;
            }
            if (timedOut) {
                console.error(`[OSTEOXAI] Predict request timed out after ${PREDICT_TIMEOUT_MS / 1000}s`);
                if (DOM.predConfidenceBadge) DOM.predConfidenceBadge.textContent = "TIMEOUT (>35s)";
                if (DOM.analysisStepperWrap) DOM.analysisStepperWrap.style.display = "none";
                showSystemError("ANALYSIS TIMEOUT", `The ensemble prediction request timed out after ${PREDICT_TIMEOUT_MS / 1000} seconds. Check backend load and try again.`);
            } else {
                console.error("[OSTEOXAI API ERROR] Predict failed:", err);
                if (DOM.predConfidenceBadge) DOM.predConfidenceBadge.textContent = "MODEL UNAVAILABLE";
                if (DOM.analysisStepperWrap) DOM.analysisStepperWrap.style.display = "none";
                showSystemError("ANALYSIS SERVICE UNAVAILABLE", "Unable to reach the investigational analysis service. Check that backend Port 8001 is running and try again.");
            }
        } finally {
            clearTimeout(predictTimerId);
            if (state.activePredictController === predictController) {
                state.activePredictController = null;
            }
        }'''

# 7. prefetchMultiXaiComparisons with p08Overlay guarded strictly by state.currentXaiMethod === "gradcam++"
pos7 = orig.find('    async function prefetchMultiXaiComparisons(fileBlob, topClass) {')
end7_marker = 'console.warn("[OSTEOXAI] Multi-XAI background comparison prefetch:", err);\n        }\n    }'
end7 = orig.find(end7_marker, pos7) + len(end7_marker)
assert pos7 != -1 and end7 != -1

repl7 = '''    async function prefetchMultiXaiComparisons(fileBlob, topClass, sessionToken = null) {
        if (!fileBlob || topClass === "NORMAL") return;
        const currentSession = sessionToken !== null ? sessionToken : state.evalSessionId;
        if (currentSession !== state.evalSessionId || fileBlob !== state.currentImageBlob) return;

        if (state.activeCompareController) {
            try { state.activeCompareController.abort(); } catch (_) {}
            state.activeCompareController = null;
        }

        const COMPARE_TIMEOUT_MS = 60000;
        let timedOut = false;
        const compareController = new AbortController();
        state.activeCompareController = compareController;
        const compareTimerId = setTimeout(() => {
            timedOut = true;
            compareController.abort();
        }, COMPARE_TIMEOUT_MS);

        try {
            const formData = new FormData();
            formData.append("file", fileBlob);
            formData.append("target_class", topClass);
            formData.append("alpha", state.xaiAlpha.toString());

            const resp = await fetch(`${API_BASE}/investigational/5class/compare`, {
                method: "POST",
                body: formData,
                signal: compareController.signal
            });

            if (resp.ok) {
                if (currentSession !== state.evalSessionId || fileBlob !== state.currentImageBlob || state.activeCompareController !== compareController) {
                    console.log(`[OSTEOXAI] Superseded compare discarded (${currentSession} != ${state.evalSessionId})`);
                    return;
                }
                const data = await resp.json();
                if (currentSession !== state.evalSessionId || fileBlob !== state.currentImageBlob || state.activeCompareController !== compareController) return;

                const m = data.methods || {};

                // Update Grad-CAM thumbnail independently
                if (m.gradcam && isValidImagePayload(m.gradcam.overlay_b64)) {
                    const src = toImageSrc(m.gradcam.overlay_b64);
                    if (src && await safelyDecodeImage(src)) {
                        if (currentSession === state.evalSessionId && fileBlob === state.currentImageBlob && state.activeCompareController === compareController) {
                            if (DOM.stackImgGradcam) DOM.stackImgGradcam.src = src;
                            state.explanations.gradcam = src;
                            const el06 = document.getElementById("p06-img-gradcam");
                            if (el06) el06.src = src;
                            const el07 = document.getElementById("p07-img-gcam");
                            if (el07) el07.src = src;
                        }
                    }
                }

                // Update Grad-CAM++ thumbnail independently
                if (m["gradcam++"] && isValidImagePayload(m["gradcam++"].overlay_b64)) {
                    const src = toImageSrc(m["gradcam++"].overlay_b64);
                    if (src && await safelyDecodeImage(src)) {
                        if (currentSession === state.evalSessionId && fileBlob === state.currentImageBlob && state.activeCompareController === compareController) {
                            if (DOM.stackImgGcpp) DOM.stackImgGcpp.src = src;
                            state.explanations["gradcam++"] = src;
                            const el06 = document.getElementById("p06-img-gcpp");
                            if (el06) el06.src = src;
                            const el07 = document.getElementById("p07-img-gcpp");
                            if (el07) el07.src = src;
                            const el06Comb = document.getElementById("p06-img-combined");
                            if (el06Comb) el06Comb.src = src;
                            const p08Overlay = document.getElementById("p08-anatomy-overlay");
                            if (p08Overlay && topClass !== "NORMAL" && state.currentXaiMethod === "gradcam++") {
                                p08Overlay.src = src;
                                p08Overlay.style.display = "block";
                            }
                        }
                    }
                }

                // Update LIME thumbnail independently
                if (m.lime && isValidImagePayload(m.lime.overlay_b64)) {
                    const src = toImageSrc(m.lime.overlay_b64);
                    if (src && await safelyDecodeImage(src)) {
                        if (currentSession === state.evalSessionId && fileBlob === state.currentImageBlob && state.activeCompareController === compareController) {
                            if (DOM.stackImgLime) DOM.stackImgLime.src = src;
                            state.explanations.lime = src;
                            const el06 = document.getElementById("p06-img-lime");
                            if (el06) el06.src = src;
                            const el07 = document.getElementById("p07-img-lime");
                            if (el07) el07.src = src;
                        }
                    }
                }

                // Update SHAP thumbnail independently
                if (m.shap && isValidImagePayload(m.shap.overlay_b64)) {
                    const src = toImageSrc(m.shap.overlay_b64);
                    if (src && await safelyDecodeImage(src)) {
                        if (currentSession === state.evalSessionId && fileBlob === state.currentImageBlob && state.activeCompareController === compareController) {
                            if (DOM.stackImgShap) DOM.stackImgShap.src = src;
                            state.explanations.shap = src;
                            const el06 = document.getElementById("p06-img-shap");
                            if (el06) el06.src = src;
                            const el07 = document.getElementById("p07-img-shap");
                            if (el07) el07.src = src;
                        }
                    }
                }

                if (currentSession === state.evalSessionId && fileBlob === state.currentImageBlob && state.activeCompareController === compareController) {
                    if (DOM.stackImgRaw && state.currentImageUrl) {
                        DOM.stackImgRaw.src = state.currentImageUrl;
                    }
                    if (typeof updatePhase07LaserConvergence === 'function') {
                        updatePhase07LaserConvergence();
                    }
                }
            }
        } catch (err) {
            if (currentSession !== state.evalSessionId || fileBlob !== state.currentImageBlob || state.activeCompareController !== compareController) {
                console.log("[OSTEOXAI] Superseded compare error discarded");
                return;
            }
            if (timedOut) {
                console.warn(`[OSTEOXAI] Multi-XAI comparison timed out after ${COMPARE_TIMEOUT_MS / 1000}s`);
            } else {
                console.warn("[OSTEOXAI] Multi-XAI background comparison prefetch:", err);
            }
        } finally {
            clearTimeout(compareTimerId);
            if (state.activeCompareController === compareController) {
                state.activeCompareController = null;
            }
        }
    }'''

# 8. Staging in renderPredictionResults
pos8 = orig.find('        const p05StageDesc = document.querySelector("#p05-stage-desc") || document.querySelector(".p05-stage-desc");\n        const p05StageConf = document.getElementById("p05-stage-conf-pct");')
end8 = orig.find('if (p05StageFill) p05StageFill.style.width = "95.00%";\n        }', pos8) + len('if (p05StageFill) p05StageFill.style.width = "95.00%";\n        }')
assert pos8 != -1 and end8 != -1

repl8 = '        applyTumorStagingDisclosure();'

# 9. Sync Phase 06 & Phase 07 Staging
pos9 = orig.find('        const p06CaseStage = document.getElementById("p06-case-stage");\n        if (p06CaseStage) p06CaseStage.textContent = (p05Stage ? p05Stage.textContent : "Stage II");')
end9 = orig.find('if (p07Stage) p07Stage.textContent = (topClass === "OSTEOSARCOMA" || topClass === "EWING") ? "Stage II" : (topClass === "CHONDROSARCOMA" ? "Stage I / II" : "Non-Malignant");', pos9) + len('if (p07Stage) p07Stage.textContent = (topClass === "OSTEOSARCOMA" || topClass === "EWING") ? "Stage II" : (topClass === "CHONDROSARCOMA" ? "Stage I / II" : "Non-Malignant");')
assert pos9 != -1 and end9 != -1

repl9 = '''        const p06CaseStage = document.getElementById("p06-case-stage");
        if (p06CaseStage) p06CaseStage.textContent = "NOT EVALUATED";
        const p06CaseConf = document.getElementById("p06-case-conf");
        if (p06CaseConf) p06CaseConf.textContent = `${confPct}%`;

        // Sync Phase 07 Evidence Convergence
        const p07Pred = document.getElementById("p07-case-pred");
        if (p07Pred) p07Pred.textContent = displayClassName;
        const p07Stage = document.getElementById("p07-case-stage");
        if (p07Stage) p07Stage.textContent = "NOT EVALUATED";'''

# 10. fetchXaiExplanation & displayXaiOverlay
pos10 = orig.find('    async function fetchXaiExplanation(method, sessionToken = null) {')
end10 = orig.find('if (m === "lime") {\n                const el = document.getElementById("p06-img-lime");\n                if (el) el.src = src;\n            }\n        }\n    }', pos10) + len('if (m === "lime") {\n                const el = document.getElementById("p06-img-lime");\n                if (el) el.src = src;\n            }\n        }\n    }')
assert pos10 != -1 and end10 != -1

repl10 = '''    async function fetchXaiExplanation(method, sessionToken = null, imageBlob = null) {
        const currentSession = sessionToken !== null ? sessionToken : state.evalSessionId;
        const currentBlob = imageBlob !== null ? imageBlob : state.currentImageBlob;
        if (!currentBlob) return;
        if (currentSession !== state.evalSessionId || currentBlob !== state.currentImageBlob) return;

        const normMethod = normalizeXaiMethod(method);

        // Explicitly preserve 'original' as an original radiograph view mode
        if (normMethod === "original") {
            state.currentXaiMethod = "original";
            document.querySelectorAll(".xai-pill").forEach(pill => {
                pill.classList.toggle("active", pill.getAttribute("data-xai") === "original");
            });
            document.querySelectorAll("#scene08-method-pills .sidebar-pill-item").forEach(pill => {
                pill.classList.toggle("active", pill.getAttribute("data-method") === "original");
            });
            if (DOM.pacsImgAttention) {
                DOM.pacsImgAttention.style.display = "none";
                DOM.pacsImgAttention.removeAttribute('src');
                DOM.pacsImgAttention.src = "";
            }
            if (DOM.pacsStatusMsg) {
                DOM.pacsStatusMsg.textContent = "ORIGINAL RADIOGRAPH VIEW";
            }
            if (DOM.stepReady) DOM.stepReady.className = "step-chip active done";
            return;
        }

        const ALLOWED_XAI_METHODS = ["gradcam", "gradcam++", "shap", "lime"];
        if (!ALLOWED_XAI_METHODS.includes(normMethod)) {
            console.warn(`[OSTEOXAI] fetchXaiExplanation rejected unverified method: '${method}'`);
            return;
        }

        state.currentXaiMethod = normMethod;
        const targetClass = (state.selectedTargetClass || "EWING").toUpperCase();

        document.querySelectorAll(".xai-pill").forEach(pill => {
            const pillMethod = normalizeXaiMethod(pill.getAttribute("data-xai") || "");
            pill.classList.toggle("active", pillMethod === normMethod);
        });
        document.querySelectorAll("#scene08-method-pills .sidebar-pill-item").forEach(pill => {
            const pillMethod = normalizeXaiMethod(pill.getAttribute("data-method") || "");
            pill.classList.toggle("active", pillMethod === normMethod);
        });

        const cacheKey = `${state.currentImageUrl || 'cur'}_${normMethod}_${targetClass}`;
        if (state.saliencyCache[cacheKey]) {
            // Cancel any in-flight network explanation request so it cannot overwrite the cached selection
            if (state.activeExplainController) {
                try { state.activeExplainController.abort(); } catch (_) {}
                state.activeExplainController = null;
            }
            const cached = state.saliencyCache[cacheKey];
            state.explanations[normMethod] = cached.overlay;
            await displayXaiOverlay(cached.overlay, cached.data, normMethod, currentSession, currentBlob, null, cacheKey);
            return;
        }

        if (state.activeExplainController) {
            try { state.activeExplainController.abort(); } catch (_) {}
            state.activeExplainController = null;
        }

        const EXPLAIN_TIMEOUT_MS = 45000;
        let timedOut = false;
        const explainController = new AbortController();
        state.activeExplainController = explainController;
        const explainTimerId = setTimeout(() => {
            timedOut = true;
            explainController.abort();
        }, EXPLAIN_TIMEOUT_MS);

        try {
            const formData = new FormData();
            formData.append("file", currentBlob);
            formData.append("method", normMethod);
            formData.append("alpha", state.xaiAlpha.toString());
            if (targetClass) formData.append("target_class", targetClass);

            console.log(`[OSTEOXAI] Explain request: ${normMethod} for ${targetClass}`);
            const resp = await fetch(`${API_BASE}/investigational/5class/explain`, {
                method: "POST",
                body: formData,
                signal: explainController.signal
            });

            if (resp.ok) {
                if (currentSession !== state.evalSessionId || currentBlob !== state.currentImageBlob || state.activeExplainController !== explainController) {
                    console.log(`[OSTEOXAI] Superseded explain discarded (${normMethod})`);
                    return;
                }
                const data = await resp.json();
                if (currentSession !== state.evalSessionId || currentBlob !== state.currentImageBlob || state.activeExplainController !== explainController) return;

                const overlay = data.overlay_b64 || data.overlay_image || data.overlay_base64;
                state.explanations[normMethod] = overlay;
                state.explanationsData[normMethod] = data;
                state.saliencyCache[cacheKey] = { overlay, data };

                await displayXaiOverlay(overlay, data, normMethod, currentSession, currentBlob, explainController, null);

                if (DOM.stepEvidence && DOM.stepEvidence.classList.contains("active")) {
                    DOM.stepEvidence.className = "step-chip done";
                    if (DOM.stepReady) DOM.stepReady.className = "step-chip active done";
                }
            }
        } catch (err) {
            if (currentSession !== state.evalSessionId || currentBlob !== state.currentImageBlob || state.activeExplainController !== explainController) {
                console.log(`[OSTEOXAI] Superseded explain discarded (${normMethod})`);
                return;
            }
            if (timedOut) {
                console.error(`[OSTEOXAI] Explain request timed out (${normMethod}) after ${EXPLAIN_TIMEOUT_MS / 1000}s`);
                if (DOM.pacsStatusMsg) DOM.pacsStatusMsg.textContent = `EXPLAIN TIMEOUT: ${normMethod.toUpperCase()} (>45s)`;
            } else {
                console.error(`[OSTEOXAI] Explain error (${normMethod}):`, err);
                if (DOM.pacsStatusMsg) DOM.pacsStatusMsg.textContent = `EXPLAIN FAILED: ${normMethod.toUpperCase()}`;
            }
            if (DOM.stepEvidence && DOM.stepEvidence.className.includes("active")) {
                DOM.stepEvidence.className = "step-chip done";
                if (DOM.stepReady) DOM.stepReady.className = "step-chip active done";
            }
        } finally {
            clearTimeout(explainTimerId);
            if (state.activeExplainController === explainController) {
                state.activeExplainController = null;
            }
        }
    }

    async function displayXaiOverlay(base64Png, data = null, method = null, sessionToken = null, imageBlob = null, controller = null, expectedCacheKey = null) {
        // 1. Strict Allowlist & Method Normalization: reject unverified methods before modifying any UI element
        const normMethod = normalizeXaiMethod(method);
        const ALLOWED_XAI_METHODS = ["gradcam", "gradcam++", "shap", "lime"];
        if (!ALLOWED_XAI_METHODS.includes(normMethod)) {
            console.warn(`[OSTEOXAI] displayXaiOverlay rejected unverified method: '${method}'`);
            return;
        }

        // Helper to check identity before modifying UI
        function isRequestSuperseded() {
            if (sessionToken !== null && sessionToken !== state.evalSessionId) return "session expired";
            if (imageBlob !== null && imageBlob !== state.currentImageBlob) return "image blob changed";
            if (state.currentXaiMethod !== normMethod) return "active method changed";
            if (expectedCacheKey !== null) {
                const activeTarget = (state.selectedTargetClass || "EWING").toUpperCase();
                const activeCacheKey = `${state.currentImageUrl || 'cur'}_${state.currentXaiMethod}_${activeTarget}`;
                if (expectedCacheKey !== activeCacheKey) return "cache key mismatch";
            }
            if (controller !== null && state.activeExplainController !== controller) return "controller superseded";
            return null;
        }

        // 2. Immediate Pre-Decode Identity Verification
        const preReason = isRequestSuperseded();
        if (preReason) {
            console.log(`[OSTEOXAI] Stale XAI overlay discarded pre-decode: ${preReason} (${normMethod})`);
            return;
        }

        if (data && data.heatmap_suppressed) {
            if (DOM.pacsImgAttention) {
                DOM.pacsImgAttention.style.display = "none";
                DOM.pacsImgAttention.src = "";
            }
            if (DOM.wipeImgOverlay && state.currentImageUrl) DOM.wipeImgOverlay.src = state.currentImageUrl;
            if (DOM.stackImgGradcam && state.currentImageUrl) DOM.stackImgGradcam.src = state.currentImageUrl;
            if (DOM.stackImgGcpp && state.currentImageUrl) DOM.stackImgGcpp.src = state.currentImageUrl;
            if (DOM.stackImgLime && state.currentImageUrl) DOM.stackImgLime.src = state.currentImageUrl;
            if (DOM.stackImgShap && state.currentImageUrl) DOM.stackImgShap.src = state.currentImageUrl;
            if (DOM.pacsStatusMsg) {
                DOM.pacsStatusMsg.textContent = data.reassurance_message || "HEALTHY NORMAL BONE: Heatmaps suppressed";
            }
            if (DOM.xaiTargetClarify) {
                DOM.xaiTargetClarify.textContent = data.reassurance_message || "Healthy normal bone: Explainable AI heatmaps are suppressed as no pathological tumor lesion is present.";
            }
            // Retain reference illustrations in Phase 06 thumbnails for normal healthy studies
            return;
        }

        // 3. Robust Image Payload Syntax Validation
        const src = toImageSrc(base64Png);
        if (!src) {
            console.warn("[OSTEOXAI] Malformed image payload rejected (syntax check failed)");
            return;
        }

        // 4. Browser-Native Image Decode Validation: ensures bytes form a valid raster before modifying UI
        const isDecodable = await safelyDecodeImage(src);
        if (!isDecodable) {
            console.warn(`[OSTEOXAI] Malformed image bytes rejected (decode check failed for ${normMethod})`);
            return;
        }

        // 5. Stale Identity Check post-decode (checked immediately before any UI/state update)
        const postReason = isRequestSuperseded();
        if (postReason) {
            console.log(`[OSTEOXAI] Discarded post-decode overlay: ${postReason} (${normMethod})`);
            return;
        }

        // 6. Apply UI and State Updates
        if (DOM.pacsImgAttention) {
            DOM.pacsImgAttention.src = src;
            DOM.pacsImgAttention.style.display = "none";
            DOM.pacsImgAttention.style.opacity = state.xaiAlpha.toString();
        }
        if (DOM.wipeImgOverlay) {
            DOM.wipeImgOverlay.src = src;
            const wipeBadge = document.querySelector(".wipe-badge.right-badge");
            if (wipeBadge) {
                wipeBadge.textContent = "MODEL-ATTRIBUTED EVIDENCE";
            }
        }
        if (DOM.pacsStatusMsg) {
            DOM.pacsStatusMsg.textContent = "ATTRIBUTION OVERLAY ACTIVE";
        }

        // Update Phase 06 Card Images dynamically strictly for the verified method received
        if (normMethod === "gradcam") {
            const el = document.getElementById("p06-img-gradcam");
            if (el) el.src = src;
        } else if (normMethod === "gradcam++") {
            const el = document.getElementById("p06-img-gcpp");
            if (el) el.src = src;
            const elComb = document.getElementById("p06-img-combined");
            if (elComb) elComb.src = src;
        } else if (normMethod === "shap") {
            const el = document.getElementById("p06-img-shap");
            if (el) el.src = src;
        } else if (normMethod === "lime") {
            const el = document.getElementById("p06-img-lime");
            if (el) el.src = src;
        }

        // Update perspective stack image for the verified method received
        if (normMethod === "gradcam" && DOM.stackImgGradcam) DOM.stackImgGradcam.src = src;
        if (normMethod === "gradcam++" && DOM.stackImgGcpp) DOM.stackImgGcpp.src = src;
        if (normMethod === "lime" && DOM.stackImgLime) DOM.stackImgLime.src = src;
        if (normMethod === "shap" && DOM.stackImgShap) DOM.stackImgShap.src = src;
    }'''

# 11. Startup initialization call
pos_init_start = orig.find('    async function init() {\n')
assert pos_init_start != -1
pos_init_start_insert = pos_init_start + len('    async function init() {\n')
pos11 = orig.find('glassPreview.style.display = "none";\n        }\n    }')
assert pos11 != -1
pos11_insert = orig.find('\n    }', pos11)

repl11 = '''\n\n        // Initialize Phase 05 Staging disclosure elements on startup\n        applyTumorStagingDisclosure();'''

# Assemble
pieces = [
    orig[:pos1], repl1,
    orig[end1:pos2], repl2,
    orig[end2:pos3], repl3,
    orig[pos3:pos4_insert], repl4,
    orig[pos4_insert:pos5], repl5,
    orig[end5:pos6], repl6,
    orig[end6:pos7], repl7,
    orig[end7:pos8], repl8,
    orig[end8:pos9], repl9,
    orig[end9:pos10], repl10,
    orig[end10:pos_init_start_insert], '        applyTumorStagingDisclosure();\n',
    orig[pos_init_start_insert:pos11_insert], repl11,
    orig[pos11_insert:]
]

patched = "".join(pieces)

with open("scratch/app_patched.js", "w", encoding="utf-8") as out:
    out.write(patched)

# Generate diff
orig_lines = orig.splitlines(keepends=True)
patched_lines = patched.splitlines(keepends=True)

diff = difflib.unified_diff(
    orig_lines,
    patched_lines,
    fromfile="a/frontend/app.js",
    tofile="b/frontend/app.js",
    lineterm=""
)

with open("scratch/patch.diff", "w", encoding="utf-8") as out:
    out.write("\n".join(diff))

print("scratch/patch.diff and scratch/app_patched.js generated successfully.")
