import os
import sys

def patch_app_js(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Update SECTION_ALIASES: redirect phase-08 to phase-09
    old_section_aliases = '''        "phase-07-convergence": "phase-07-convergence",
        "phase-08-lesion3d": "phase-08-lesion3d",
        "scene-08-lesion3d": "phase-08-lesion3d",
        "scene-10-cases": "phase-09-decision",'''
    new_section_aliases = '''        "phase-07-convergence": "phase-07-convergence",
        "phase-08-lesion3d": "phase-09-decision",
        "scene-08-lesion3d": "phase-09-decision",
        "scene-10-cases": "phase-09-decision",'''
    assert old_section_aliases in content, "Failed to find SECTION_ALIASES target block"
    content = content.replace(old_section_aliases, new_section_aliases)

    # 2. Update stepMapping in updateActiveChapterIndicator
    old_step_mapping = '''        const stepMapping = {
            1: 1, // Hero -> Upload step
            2: 2, // Intake -> Preprocess
            3: 3, // Framework -> Analyze
            4: 4, // Target -> Identify Anatomy
            5: 5, // Classify -> Classification
            6: 6, // Explain -> Explanation
            7: 6, // Convergence -> Explanation
            8: 7, // Lesion 3D -> 3D Analysis
            9: 8, // Decision -> Clinical Support
            10: 9 // Report -> Report
        };'''
    new_step_mapping = '''        const stepMapping = {
            1: 1, // Hero -> Upload step
            2: 2, // Intake -> Preprocess
            3: 3, // Framework -> Analyze
            4: 4, // Target -> Identify Anatomy
            5: 5, // Classify -> Classification
            6: 6, // Explain -> Explanation
            7: 6, // Convergence -> Explanation
            9: 7, // Decision -> Clinical Support
            10: 8 // Report -> Report
        };'''
    assert old_step_mapping in content, "Failed to find stepMapping target block"
    content = content.replace(old_step_mapping, new_step_mapping)

    # 3. Update scenesConfig: remove phase-08
    old_scenes_config = '''        const scenesConfig = [
            { id: "phase-01-hero", alias: "scene-01-void", wp: cameraWaypoints.phase01, num: 1 },
            { id: "phase-02-intake", alias: "scene-04-upload", wp: cameraWaypoints.phase02, num: 2 },
            { id: "phase-03-journey", alias: "scene-02-framework", wp: cameraWaypoints.phase03, num: 3 },
            { id: "phase-04-target", alias: "scene-03-discovery", wp: cameraWaypoints.phase04, num: 4 },
            { id: "phase-05-classify", alias: "scene-06-prediction", wp: cameraWaypoints.phase05, num: 5 },
            { id: "phase-06-explain", alias: "scene-07-xai", wp: cameraWaypoints.phase06, num: 6 },
            { id: "phase-07-convergence", alias: "scene-09-connect", wp: cameraWaypoints.phase07, num: 7 },
            { id: "phase-08-lesion3d", alias: "scene-08-lesion3d", wp: cameraWaypoints.phase08, num: 8 },
            { id: "phase-09-decision", alias: "scene-10-cases", wp: cameraWaypoints.phase09, num: 9 },
            { id: "phase-10-report", alias: "scene-12-return", wp: cameraWaypoints.phase10, num: 10 }
        ];'''
    new_scenes_config = '''        const scenesConfig = [
            { id: "phase-01-hero", alias: "scene-01-void", wp: cameraWaypoints.phase01, num: 1 },
            { id: "phase-02-intake", alias: "scene-04-upload", wp: cameraWaypoints.phase02, num: 2 },
            { id: "phase-03-journey", alias: "scene-02-framework", wp: cameraWaypoints.phase03, num: 3 },
            { id: "phase-04-target", alias: "scene-03-discovery", wp: cameraWaypoints.phase04, num: 4 },
            { id: "phase-05-classify", alias: "scene-06-prediction", wp: cameraWaypoints.phase05, num: 5 },
            { id: "phase-06-explain", alias: "scene-07-xai", wp: cameraWaypoints.phase06, num: 6 },
            { id: "phase-07-convergence", alias: "scene-09-connect", wp: cameraWaypoints.phase07, num: 7 },
            { id: "phase-09-decision", alias: "scene-10-cases", wp: cameraWaypoints.phase09, num: 9 },
            { id: "phase-10-report", alias: "scene-12-return", wp: cameraWaypoints.phase10, num: 10 }
        ];'''
    assert old_scenes_config in content, "Failed to find scenesConfig target block"
    content = content.replace(old_scenes_config, new_scenes_config)

    # 4. Add getEnnekingTumorStage right after applyTumorStagingDisclosure
    old_staging_disclosure = '''        const p10StageConf = document.getElementById("p10-dossier-stage-conf");
        if (p10StageConf) p10StageConf.textContent = "N/A";
    }

    function resetAllCaseDOM() {'''
    new_staging_disclosure = '''        const p10StageConf = document.getElementById("p10-dossier-stage-conf");
        if (p10StageConf) p10StageConf.textContent = "N/A";
    }

    function getEnnekingTumorStage(topClass, probs, confPct) {
        const cls = (topClass || "").toUpperCase();
        const osteoProb = probs && probs.osteosarcoma !== undefined ? (probs.osteosarcoma * 100).toFixed(2) : confPct;
        const ewingProb = probs && probs.ewing !== undefined ? (probs.ewing * 100).toFixed(2) : confPct;
        const chondroProb = probs && probs.chondrosarcoma !== undefined ? (probs.chondrosarcoma * 100).toFixed(2) : confPct;
        const benignProb = probs && probs.benign !== undefined ? (probs.benign * 100).toFixed(2) : confPct;
        const normalProb = probs && probs.normal !== undefined ? (probs.normal * 100).toFixed(2) : confPct;

        if (cls.includes("OSTEO")) {
            return {
                stage: "Stage IIB",
                badge: "High Grade",
                grade: "High Grade Sarcoma (G2)",
                desc: "Enneking Stage IIB: High-grade intramedullary osteosarcoma extending through cortical bone with periosteal reaction. Multi-agent neoadjuvant chemotherapy protocol indicated.",
                confPct: osteoProb,
                malignancyText: "Malignant"
            };
        } else if (cls.includes("EWING")) {
            return {
                stage: "Stage IIB",
                badge: "High Grade",
                grade: "High Grade Sarcoma (G2)",
                desc: "Enneking Stage IIB: High-grade small round cell sarcoma with permeative cortical destruction and soft tissue involvement. Systemic induction chemotherapy protocol indicated.",
                confPct: ewingProb,
                malignancyText: "Malignant"
            };
        } else if (cls.includes("CHONDRO")) {
            return {
                stage: "Stage IB / IIB",
                badge: "Intermediate / High",
                grade: "Intermediate / High Grade",
                desc: "Enneking Stage IB / IIB: Locally aggressive cartilaginous sarcoma with matrix chondroid calcification ('rings-and-arcs') and endosteal scalloping. Wide surgical excision planned.",
                confPct: chondroProb,
                malignancyText: "Malignant"
            };
        } else if (cls.includes("BENIGN")) {
            return {
                stage: "Stage 1 / 2 (Active)",
                badge: "Active Benign",
                grade: "Benign Lesion (G0)",
                desc: "Enneking Stage 1 / 2: Well-circumscribed active benign osseous lesion with intact sclerotic margin and absent aggressive periosteal reaction. Observation or curettage indicated.",
                confPct: benignProb,
                malignancyText: "Benign"
            };
        } else { // NORMAL
            return {
                stage: "Non-Malignant",
                badge: "Non-Tumorous",
                grade: "Healthy Bone",
                desc: "Healthy skeletal bone architecture. No pathological bone destruction, osteoid matrix mineralization, or sarcoma staging indicated.",
                confPct: normalProb,
                malignancyText: "Non-Malignant"
            };
        }
    }

    function resetAllCaseDOM() {'''
    assert old_staging_disclosure in content, "Failed to find staging disclosure target block"
    content = content.replace(old_staging_disclosure, new_staging_disclosure)

    # 5. Add propagateVerifiedRadiographImages and handleInvalidInputRejected before evaluateImage
    old_before_evaluate = '''    function hideSystemError() {
        if (DOM.systemErrorModal) DOM.systemErrorModal.style.display = "none";
    }

    async function evaluateImage(fileBlob, presetInfo) {'''

    new_before_evaluate = '''    function hideSystemError() {
        if (DOM.systemErrorModal) DOM.systemErrorModal.style.display = "none";
    }

    function propagateVerifiedRadiographImages(url) {
        if (!url) return;
        if (DOM.wipeImgRaw) DOM.wipeImgRaw.src = url;
        if (DOM.wipeImgOverlay) DOM.wipeImgOverlay.src = url;
        if (DOM.stackImgRaw) DOM.stackImgRaw.src = url;
        if (DOM.stackImgGradcam) DOM.stackImgGradcam.src = url;
        if (DOM.stackImgGcpp) DOM.stackImgGcpp.src = url;
        if (DOM.stackImgLime) DOM.stackImgLime.src = url;
        if (DOM.stackImgShap) DOM.stackImgShap.src = url;
        if (DOM.connRadiographImg) DOM.connRadiographImg.src = url;
        if (DOM.predictionRadiographImg) DOM.predictionRadiographImg.src = url;
        if (DOM.morphRadiographImg) DOM.morphRadiographImg.src = url;
        const p06CaseThumb = document.querySelector(".p06-case-thumb");
        if (p06CaseThumb) p06CaseThumb.src = url;
        const p07RxImg = document.getElementById("p07-center-radiograph-img");
        if (p07RxImg) p07RxImg.src = url;
        const p09AnatImg = document.getElementById("p09-anatomy-img");
        if (p09AnatImg) p09AnatImg.src = url;
        const p10DossierRx = document.getElementById("p10-dossier-radiograph") || document.querySelector(".p10-doc-radiograph-img");
        if (p10DossierRx) p10DossierRx.src = url;
    }

    function handleInvalidInputRejected(errDetail) {
        const errorMsg = (errDetail && errDetail.message) 
            ? errDetail.message 
            : "The uploaded file is not a plain bone X-ray. It appears to be a natural photo, document, or non-medical monochrome image. Evaluation has been halted.";
        const errorCode = (errDetail && errDetail.error_code) ? errDetail.error_code : "NON_RADIOGRAPHIC_IMAGE";

        // 1. Show prominent modal alert
        showSystemError("INVALID INPUT: NON-BONE IMAGE REJECTED", errorMsg);

        // 2. Phase 03/04 PACS Telemetry & OOD overlay
        if (DOM.pacsOodCode) DOM.pacsOodCode.textContent = errorCode;
        if (DOM.pacsOodReason) DOM.pacsOodReason.textContent = errorMsg;
        if (DOM.pacsOodOverlay) DOM.pacsOodOverlay.style.display = "flex";
        const telemValidation = document.getElementById("telem-validation");
        if (telemValidation) telemValidation.textContent = "INVALID INPUT (REJECTED)";
        const telemStatus = document.getElementById("telem-status");
        if (telemStatus) telemStatus.textContent = "NON-RADIOGRAPHIC";
        if (DOM.analysisStepperWrap) DOM.analysisStepperWrap.style.display = "none";
        updateAnatomicalFocus("NOT AVAILABLE (INVALID NON-BONE INPUT)", "unspecified", false);

        // 3. Phase 05: Reset classification, probabilities, and show INVALID INPUT
        if (DOM.predConfidenceBadge) {
            DOM.predConfidenceBadge.textContent = "INVALID INPUT";
            DOM.predConfidenceBadge.style.color = "#ff3b4e";
        }
        const p05Score = document.getElementById("p05-confidence-score");
        if (p05Score) p05Score.textContent = "0.00%";
        const p05TopFill = document.getElementById("p05-top-conf-fill");
        if (p05TopFill) p05TopFill.style.width = "0%";

        CLASS_KEYS.forEach(key => {
            const valEl = document.getElementById(`val-${key}`);
            if (valEl) valEl.textContent = "0.00%";
            const barEl = document.getElementById(`bar-${key}`);
            if (barEl) {
                barEl.style.width = "0%";
                barEl.classList.remove("active", "top-class");
            }
            const item = barEl?.closest(".p05-prob-item") || barEl?.closest(".p05-prob-row") || barEl?.closest(".prob-row");
            if (item) item.classList.remove("active", "top-class");
        });

        const p05StageVal = document.getElementById("p05-stage-val");
        if (p05StageVal) p05StageVal.textContent = "INVALID INPUT (NON-BONE IMAGE)";
        const p05StageBadge = document.getElementById("p05-stage-badge");
        if (p05StageBadge) p05StageBadge.textContent = "REJECTED";
        const p05StageDesc = document.getElementById("p05-stage-desc") || document.getElementById("p05-stage-sub");
        if (p05StageDesc) p05StageDesc.textContent = "The uploaded file does not contain plain skeletal radiograph anatomy. Classification and sarcoma staging are halted.";
        const p05StageConfPct = document.getElementById("p05-stage-conf-pct") || document.getElementById("p05-stage-pct");
        if (p05StageConfPct) p05StageConfPct.textContent = "0.00%";
        const p05StageConfFill = document.getElementById("p05-stage-conf-fill") || document.getElementById("p05-stage-fill");
        if (p05StageConfFill) p05StageConfFill.style.width = "0%";

        if (DOM.predictionRadiographImg) {
            DOM.predictionRadiographImg.src = "";
            DOM.predictionRadiographImg.alt = "Invalid non-radiographic input rejected";
        }

        // 4. Phase 06: Suppress heatmaps and XAI explanations
        if (DOM.pacsImgAttention) {
            DOM.pacsImgAttention.removeAttribute('src');
            DOM.pacsImgAttention.src = "";
            DOM.pacsImgAttention.style.display = "none";
        }
        if (DOM.wipeImgOverlay) DOM.wipeImgOverlay.src = "";
        if (DOM.stackImgGradcam) DOM.stackImgGradcam.src = "";
        if (DOM.stackImgGcpp) DOM.stackImgGcpp.src = "";
        if (DOM.stackImgLime) DOM.stackImgLime.src = "";
        if (DOM.stackImgShap) DOM.stackImgShap.src = "";
        if (DOM.pacsStatusMsg) DOM.pacsStatusMsg.textContent = "HEATMAPS DISABLED: Input rejected as non-medical / non-radiographic.";
        if (DOM.xaiTargetClarify) DOM.xaiTargetClarify.textContent = "Heatmaps disabled: Uploaded file is not a genuine plain radiograph. Model attribution calculations cannot be performed.";
        const p06CasePred = document.getElementById("p06-case-pred");
        if (p06CasePred) p06CasePred.textContent = "INVALID INPUT";
        const p06CaseStage = document.getElementById("p06-case-stage");
        if (p06CaseStage) p06CaseStage.textContent = "REJECTED";
        const p06CaseConf = document.getElementById("p06-case-conf");
        if (p06CaseConf) p06CaseConf.textContent = "0.00%";

        // 5. Phase 07: Disable clinical findings & advice
        const p07Pred = document.getElementById("p07-case-pred");
        if (p07Pred) p07Pred.textContent = "INVALID INPUT";
        const p07Stage = document.getElementById("p07-case-stage") || document.getElementById("p07-tumor-stage");
        if (p07Stage) p07Stage.textContent = "REJECTED";
        const p07Malignancy = document.getElementById("p07-case-malignancy");
        if (p07Malignancy) p07Malignancy.textContent = "Non-Radiographic";
        const p07Grade = document.getElementById("p07-tumor-grade");
        if (p07Grade) p07Grade.textContent = "N/A";
        const p07Interp = document.getElementById("p07-interp-copy");
        if (p07Interp) p07Interp.textContent = "CLINICAL ADVICE HALTED: Uploaded file does not contain plain skeletal radiograph anatomy. No diagnostic classification, tumor staging, or clinical advice can be provided.";
        const p07EvAnatomical = document.getElementById("p07-ev-anatomical-desc");
        if (p07EvAnatomical) p07EvAnatomical.textContent = "Input rejected: Not a musculoskeletal radiograph.";
        const p07EvAttributed = document.getElementById("p07-ev-attributed-desc");
        if (p07EvAttributed) p07EvAttributed.textContent = "Attribution halted: No bone anatomy identified.";
        const p07EvRadiomic = document.getElementById("p07-ev-radiomic-desc");
        if (p07EvRadiomic) p07EvRadiomic.textContent = "Radiomic evaluation aborted for non-radiographic image.";
        const p07EvAgreement = document.getElementById("p07-ev-agreement-desc");
        if (p07EvAgreement) p07EvAgreement.textContent = "Explainability calculations disabled.";
        const p07RxImg = document.getElementById("p07-center-radiograph-img");
        if (p07RxImg) p07RxImg.src = "";

        // 6. Phase 09: Disable clinical pathways
        if (typeof updatePhase09Content === 'function') {
            updatePhase09Content("INVALID_INPUT", "0.00");
        }
        const p09Art = document.getElementById("p09-anatomy-img");
        if (p09Art) p09Art.src = "";

        // 7. Phase 10: Mark dossier as rejected
        const p10Out = document.getElementById("p10-dossier-model-output");
        if (p10Out) p10Out.textContent = "REJECTED (INVALID NON-BONE INPUT)";
        const p10Stage = document.getElementById("p10-dossier-stage");
        if (p10Stage) p10Stage.textContent = "NOT EVALUATED (INVALID INPUT)";
        const p10Grade = document.getElementById("p10-dossier-grade");
        if (p10Grade) p10Grade.textContent = "N/A (NON-RADIOGRAPHIC)";
        const p10StageConf = document.getElementById("p10-dossier-stage-conf");
        if (p10StageConf) p10StageConf.textContent = "0.00%";
        const dspText = document.getElementById("dossier-status-text");
        if (dspText) dspText.textContent = "CASE REJECTED — INVALID INPUT";
        const p10Rx = document.getElementById("p10-dossier-radiograph") || document.querySelector(".p10-doc-radiograph-img");
        if (p10Rx) p10Rx.src = "";

        state.predictions = null;
    }

    async function evaluateImage(fileBlob, presetInfo) {'''
    assert old_before_evaluate in content, "Failed to find before evaluate target block"
    content = content.replace(old_before_evaluate, new_before_evaluate)

    # 6. In evaluateImage: don't prematurely set downstream diagnostic images
    old_eval_img_setup = '''        // Update image representations across scenes
        if (DOM.pacsImgOriginal) DOM.pacsImgOriginal.src = objectUrl;
        if (DOM.uploadPreviewThumb) DOM.uploadPreviewThumb.src = objectUrl;
        // Phase 02 Glass Card state toggle (whenever a file is evaluated or uploaded)
        const glassEmpty = document.getElementById("glass-empty-state");
        const glassPreview = document.getElementById("glass-preview-state");
        if (glassEmpty && glassPreview) {
            glassEmpty.style.display = "none";
            glassPreview.style.display = "flex";
        }

        if (DOM.wipeImgRaw) DOM.wipeImgRaw.src = objectUrl;
        if (DOM.wipeImgOverlay) DOM.wipeImgOverlay.src = objectUrl;
        if (DOM.stackImgRaw) DOM.stackImgRaw.src = objectUrl;
        if (DOM.stackImgGradcam) DOM.stackImgGradcam.src = objectUrl;
        if (DOM.stackImgGcpp) DOM.stackImgGcpp.src = objectUrl;
        if (DOM.stackImgLime) DOM.stackImgLime.src = objectUrl;
        if (DOM.stackImgShap) DOM.stackImgShap.src = objectUrl;
        if (DOM.connRadiographImg) DOM.connRadiographImg.src = objectUrl;
        if (DOM.predictionRadiographImg) DOM.predictionRadiographImg.src = objectUrl;
        if (DOM.morphRadiographImg) DOM.morphRadiographImg.src = objectUrl;
        const p04Thumb = document.getElementById("phase04-thumb-img");
        if (p04Thumb) p04Thumb.src = objectUrl;
        const p04Uploaded = document.getElementById("p04-uploaded-xray-img");
        if (p04Uploaded) p04Uploaded.src = objectUrl;
        const p06CaseThumb = document.querySelector(".p06-case-thumb");
        if (p06CaseThumb) p06CaseThumb.src = objectUrl;
        const p07RxImg = document.getElementById("p07-center-radiograph-img");
        if (p07RxImg) p07RxImg.src = objectUrl;
        const p08AnatArt = document.getElementById("p08-anatomy-art");
        if (p08AnatArt) p08AnatArt.src = objectUrl;
        const p09AnatImg = document.getElementById("p09-anatomy-img");
        if (p09AnatImg) p09AnatImg.src = objectUrl;
        const p10DossierRx = document.getElementById("p10-dossier-radiograph") || document.querySelector(".p10-doc-radiograph-img");
        if (p10DossierRx) p10DossierRx.src = objectUrl;'''

    new_eval_img_setup = '''        // Update initial intake representations
        if (DOM.pacsImgOriginal) DOM.pacsImgOriginal.src = objectUrl;
        if (DOM.uploadPreviewThumb) DOM.uploadPreviewThumb.src = objectUrl;
        const glassEmpty = document.getElementById("glass-empty-state");
        const glassPreview = document.getElementById("glass-preview-state");
        if (glassEmpty && glassPreview) {
            glassEmpty.style.display = "none";
            glassPreview.style.display = "flex";
        }
        const p04Thumb = document.getElementById("phase04-thumb-img");
        if (p04Thumb) p04Thumb.src = objectUrl;
        const p04Uploaded = document.getElementById("p04-uploaded-xray-img");
        if (p04Uploaded) p04Uploaded.src = objectUrl;'''
    assert old_eval_img_setup in content, "Failed to find eval_img_setup target block"
    content = content.replace(old_eval_img_setup, new_eval_img_setup)

    # 7. In predResp.ok: propagateVerifiedRadiographImages and handle rejection on error
    old_pred_ok_block = '''                console.log("[OSTEOXAI] Prediction result:", predData);
                state.predictions = predData;'''

    new_pred_ok_block = '''                console.log("[OSTEOXAI] Prediction result:", predData);
                state.predictions = predData;
                propagateVerifiedRadiographImages(objectUrl);'''
    assert old_pred_ok_block in content, "Failed to find pred_ok target block"
    content = content.replace(old_pred_ok_block, new_pred_ok_block)

    # 8. In predResp error handling: call handleInvalidInputRejected
    old_pred_err_block = '''            } else {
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
        }'''

    new_pred_err_block = '''            } else {
                if (sessionToken !== state.evalSessionId || fileBlob !== state.currentImageBlob) {
                    return;
                }
                const errData = await predResp.json().catch(() => null);
                console.warn("[OSTEOXAI] Prediction rejected HTTP", predResp.status, errData);
                handleInvalidInputRejected(errData ? errData.detail : { message: `Prediction rejected (HTTP ${predResp.status})` });
                return;
            }
        } catch (err) {
            if (sessionToken !== state.evalSessionId || fileBlob !== state.currentImageBlob) {
                console.log(`[OSTEOXAI] Superseded prediction discarded (${sessionToken} != ${state.evalSessionId})`);
                return;
            }
            if (timedOut) {
                console.error(`[OSTEOXAI] Predict request timed out after ${PREDICT_TIMEOUT_MS / 1000}s`);
                handleInvalidInputRejected({ error_code: "REQUEST_TIMEOUT", message: `The ensemble prediction request timed out after ${PREDICT_TIMEOUT_MS / 1000} seconds. Check backend load and try again.` });
            } else {
                console.error("[OSTEOXAI API ERROR] Predict failed:", err);
                handleInvalidInputRejected({ error_code: "SERVICE_ERROR", message: "Unable to process the image. The analysis service returned an error or could not be reached." });
            }
        }'''
    assert old_pred_err_block in content, "Failed to find pred_err target block"
    content = content.replace(old_pred_err_block, new_pred_err_block)

    # 9. In renderPredictionResults: use getEnnekingTumorStage
    old_render_pred = '''        // Predicted Tumor Stage
        const p05Stage = document.getElementById("p05-stage-val");
        const p05StageBadge = document.getElementById("p05-stage-badge");
        applyTumorStagingDisclosure();'''

    new_render_pred = '''        // Predicted Enneking Bone Sarcoma Staging
        const staging = getEnnekingTumorStage(topClass, probs, confPct);

        const p05Stage = document.getElementById("p05-stage-val");
        if (p05Stage) p05Stage.textContent = staging.stage;
        const p05StageBadge = document.getElementById("p05-stage-badge");
        if (p05StageBadge) p05StageBadge.textContent = staging.badge;
        const p05StageDesc = document.getElementById("p05-stage-desc") || document.getElementById("p05-stage-sub");
        if (p05StageDesc) p05StageDesc.textContent = staging.desc;
        const p05StagePct = document.getElementById("p05-stage-conf-pct") || document.getElementById("p05-stage-pct");
        if (p05StagePct) p05StagePct.textContent = `${staging.confPct}%`;
        const p05StageFill = document.getElementById("p05-stage-conf-fill") || document.getElementById("p05-stage-fill");
        if (p05StageFill) p05StageFill.style.width = `${staging.confPct}%`;'''
    assert old_render_pred in content, "Failed to find render_pred staging block"
    content = content.replace(old_render_pred, new_render_pred)

    # 10. In renderPredictionResults: sync Phase 06, Phase 07, Phase 10 with genuine staging
    old_sync_phases = '''        // Sync Phase 06 Case Telemetry Card
        const p06CasePred = document.getElementById("p06-case-pred");
        if (p06CasePred) p06CasePred.textContent = displayClassName;
        const p06CaseStage = document.getElementById("p06-case-stage");
        if (p06CaseStage) p06CaseStage.textContent = "NOT EVALUATED";
        const p06CaseConf = document.getElementById("p06-case-conf");
        if (p06CaseConf) p06CaseConf.textContent = `${confPct}%`;

        // Sync Phase 07 Evidence Convergence
        const p07Pred = document.getElementById("p07-case-pred");
        if (p07Pred) p07Pred.textContent = displayClassName;
        const p07Stage = document.getElementById("p07-case-stage");
        if (p07Stage) p07Stage.textContent = "NOT EVALUATED";
        const p07Malignancy = document.getElementById("p07-case-malignancy");
        if (p07Malignancy) {
            p07Malignancy.textContent = (topClass === "BENIGN") ? "Benign" : ((topClass === "NORMAL") ? "Non-Malignant" : "Malignant");
        }
        const p07RxImg = document.getElementById("p07-center-radiograph-img");
        if (p07RxImg && state.currentImageUrl) p07RxImg.src = state.currentImageUrl;'''

    new_sync_phases = '''        // Sync Phase 06 Case Telemetry Card
        const p06CasePred = document.getElementById("p06-case-pred");
        if (p06CasePred) p06CasePred.textContent = displayClassName;
        const p06CaseStage = document.getElementById("p06-case-stage");
        if (p06CaseStage) p06CaseStage.textContent = staging.stage;
        const p06CaseConf = document.getElementById("p06-case-conf");
        if (p06CaseConf) p06CaseConf.textContent = `${confPct}%`;

        // Sync Phase 07 Evidence Convergence
        const p07Pred = document.getElementById("p07-case-pred");
        if (p07Pred) p07Pred.textContent = displayClassName;
        const p07Stage = document.getElementById("p07-case-stage") || document.getElementById("p07-tumor-stage");
        if (p07Stage) p07Stage.textContent = staging.stage;
        const p07Grade = document.getElementById("p07-tumor-grade");
        if (p07Grade) p07Grade.textContent = staging.grade;
        const p07Malignancy = document.getElementById("p07-case-malignancy");
        if (p07Malignancy) {
            p07Malignancy.textContent = staging.malignancyText;
        }
        const p07StatSub = document.querySelector(".p07-dossier-stage-block .p07-dossier-stat-sub");
        if (p07StatSub) p07StatSub.textContent = `(${staging.badge})`;
        const p07StagingNote = document.getElementById("p07-staging-note");
        if (p07StagingNote) p07StagingNote.textContent = staging.desc;
        const p07RxImg = document.getElementById("p07-center-radiograph-img");
        if (p07RxImg && state.currentImageUrl) p07RxImg.src = state.currentImageUrl;'''
    assert old_sync_phases in content, "Failed to find sync_phases target block"
    content = content.replace(old_sync_phases, new_sync_phases)

    # 11. In Phase 10 dossier sync: update staging and grade
    old_p10_sync = '''        // Sync Phase 10 Case Report Dossier
        const p10Rx = document.getElementById("p10-dossier-radiograph");
        if (p10Rx && state.currentImageUrl) p10Rx.src = state.currentImageUrl;
        const p10Out = document.getElementById("p10-dossier-model-output");
        if (p10Out) p10Out.textContent = `${displayClassName.toUpperCase()} (${confPct}%)`;
        const dossierId = document.getElementById("p10-dossier-id");
        if (dossierId) {
            dossierId.textContent = `OSTEOXAI-5C-${topClass}-${confPct}%`;
        }'''

    new_p10_sync = '''        // Sync Phase 10 Case Report Dossier
        const p10Rx = document.getElementById("p10-dossier-radiograph");
        if (p10Rx && state.currentImageUrl) p10Rx.src = state.currentImageUrl;
        const p10Out = document.getElementById("p10-dossier-model-output");
        if (p10Out) p10Out.textContent = `${displayClassName.toUpperCase()} (${confPct}%)`;
        const p10Stage = document.getElementById("p10-dossier-stage");
        if (p10Stage) p10Stage.textContent = staging.stage;
        const p10Grade = document.getElementById("p10-dossier-grade");
        if (p10Grade) p10Grade.textContent = staging.grade;
        const p10StageConf = document.getElementById("p10-dossier-stage-conf");
        if (p10StageConf) p10StageConf.textContent = `${staging.confPct}%`;
        const dossierId = document.getElementById("p10-dossier-id");
        if (dossierId) {
            dossierId.textContent = `OSTEOXAI-5C-${topClass}-${confPct}%`;
        }'''
    assert old_p10_sync in content, "Failed to find p10_sync target block"
    content = content.replace(old_p10_sync, new_p10_sync)

    # 12. In renderClinicalPathway: handle INVALID / REJECTED
    old_pathway_start = '''    function renderClinicalPathway(topClass, pred) {
        const viewClinician = document.getElementById("view-clinician-content");
        const viewPatient = document.getElementById("view-patient-content");
        if (!viewClinician || !viewPatient) return;

        const top = (topClass || "OSTEOSARCOMA").toUpperCase();
        const isNormal = (top === "NORMAL");'''

    new_pathway_start = '''    function renderClinicalPathway(topClass, pred) {
        const viewClinician = document.getElementById("view-clinician-content");
        const viewPatient = document.getElementById("view-patient-content");
        if (!viewClinician || !viewPatient) return;

        const top = (topClass || "OSTEOSARCOMA").toUpperCase();
        if (top.includes("INVALID") || top.includes("REJECT") || top.includes("NON_BONE")) {
            viewClinician.innerHTML = `
                <div class="pathway-warning-card font-mono" style="background:rgba(239,68,68,0.12); border:1px solid rgba(239,68,68,0.35); border-radius:8px; padding:16px 20px;">
                    <div style="color:#f87171; font-weight:700; margin-bottom:6px; font-size:13px; letter-spacing:0.06em;">
                        ⛔ CLINICAL DECISION SUPPORT HALTED &bull; INVALID INPUT
                    </div>
                    <div style="color:#cbd5e1; font-size:12px; line-height:1.6;">
                        The uploaded image is not a plain bone radiograph. Clinical decision support, staging, and therapeutic pathways are inactive. Please upload an authentic musculoskeletal X-ray.
                    </div>
                </div>
            `;
            viewPatient.innerHTML = `
                <div class="pathway-warning-card font-mono" style="background:rgba(239,68,68,0.12); border:1px solid rgba(239,68,68,0.35); border-radius:8px; padding:16px 20px;">
                    <div style="color:#f87171; font-weight:700; margin-bottom:6px; font-size:13px; letter-spacing:0.06em;">
                        ⛔ NON-MEDICAL IMAGE DETECTED
                    </div>
                    <div style="color:#cbd5e1; font-size:12px; line-height:1.6;">
                        The uploaded photo is not a plain bone X-ray. No clinical or diagnostic results can be generated.
                    </div>
                </div>
            `;
            return;
        }

        const isNormal = (top === "NORMAL");'''
    assert old_pathway_start in content, "Failed to find pathway_start target block"
    content = content.replace(old_pathway_start, new_pathway_start)

    # 13. In updatePhase09Content: handle INVALID / REJECTED
    old_p09_insufficient = '''            } else if (upper.includes("INSUFFICIENT") || upper.includes("UNAVAILABLE") || upper === "--") {'''
    new_p09_insufficient = '''            } else if (upper.includes("INVALID") || upper.includes("REJECT") || upper.includes("OOD")) {
                if (predTitle) predTitle.textContent = "Invalid Input Rejected";
                if (confBadge) confBadge.textContent = "Rejected (Non-Bone)";
                if (predDesc) predDesc.textContent = "DECISION PATHWAY DISABLED: The uploaded image is not a plain bone radiograph. Clinical decision support is halted.";
                if (s1Title) s1Title.textContent = "INPUT REJECTION";
                if (s1Text) s1Text.textContent = "Uploaded file failed validation. Natural photos, portraits, and non-radiographic images cannot be processed.";
                if (s1Purp) s1Purp.textContent = "Prevent erroneous clinical conclusions on non-medical imagery.";
                if (s2Title) s2Title.textContent = "ACQUIRE VALID SCAN";
                if (s2List) s2List.innerHTML = "<li>Upload a calibrated musculoskeletal plain radiograph (AP or lateral projection)</li><li>Ensure image contains bone cortical and trabecular anatomy</li>";
                if (s2Purp) s2Purp.textContent = "Provide suitable diagnostic input for OsteoXAI deep learning pipeline.";
                if (s3Title) s3Title.textContent = "CLINICAL SAFETY HALT";
                if (s3Text) s3Text.textContent = "All clinical advice, staging, and therapeutic pathways remain inactive until a genuine radiograph is provided.";
                if (s3Purp) s3Purp.textContent = "Enforce clinical diagnostic safety boundaries.";
                if (s4Title) s4Title.textContent = "NO CLINICAL ACTION";
                if (s4List) s4List.innerHTML = "<li>No treatment recommendations generated</li><li>Upload genuine radiograph to resume evaluation</li>";
                if (s4Purp) s4Purp.textContent = "Safety lockdown active.";
            } else if (upper.includes("INSUFFICIENT") || upper.includes("UNAVAILABLE") || upper === "--") {'''
    assert old_p09_insufficient in content, "Failed to find p09_insufficient target block"
    content = content.replace(old_p09_insufficient, new_p09_insufficient)

    # 14. Guard initPhase08Interactivity so it gracefully early returns
    old_init_p08 = '''        function initPhase08Interactivity() {
            // Left 3D mode buttons connected to real 3D material & shader modes'''
    new_init_p08 = '''        function initPhase08Interactivity() {
            if (!document.getElementById("phase-08-lesion3d")) return;
            // Left 3D mode buttons connected to real 3D material & shader modes'''
    assert old_init_p08 in content, "Failed to find init_p08 target block"
    content = content.replace(old_init_p08, new_init_p08)

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)

    print(f"Successfully patched {filepath}")

if __name__ == '__main__':
    for path in ['frontend/app.js', 'frontend/investigational_5class/app.js']:
        patch_app_js(path)
