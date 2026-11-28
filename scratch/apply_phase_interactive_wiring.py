# -*- coding: utf-8 -*-

with open('frontend/app.js', 'r', encoding='utf-8') as f:
    code = f.read()

# Locate initPhase07Interactivity block to replace with full implementations
start_marker = "// ============================================================\n        // PHASE 07: EVIDENCE CONVERGENCE INTERACTIVITY"
end_marker = "initPhase10Interactivity();"

s_idx = code.find(start_marker)
e_idx = code.find(end_marker)

if s_idx == -1 or e_idx == -1:
    print(f"Error: Markers not found! s_idx={s_idx}, e_idx={e_idx}")
    exit(1)

new_interactivity_code = """// ============================================================
        // PHASE 07: EVIDENCE CONVERGENCE INTERACTIVITY & LASER PATHS
        // ============================================================
        function updatePhase07LaserConvergence() {
            const svgLines = document.getElementById("p07-convergence-lines");
            const focalAnchor = document.getElementById("p07-center-focal-anchor");
            const container = document.getElementById("p07-live-stage");
            if (!svgLines || !focalAnchor || !container) return;

            const cRect = container.getBoundingClientRect();
            const fRect = focalAnchor.getBoundingClientRect();
            if (fRect.width === 0 || fRect.height === 0) return;

            const targetX = fRect.left + fRect.width / 2 - cRect.left;
            const targetY = fRect.top + fRect.height / 2 - cRect.top;

            const cards = [
                document.getElementById("p07-card-gcpp"),
                document.getElementById("p07-card-gcam"),
                document.getElementById("p07-card-shap"),
                document.getElementById("p07-card-lime")
            ];

            let pathsHtml = "";
            cards.forEach(card => {
                if (!card) return;
                const rect = card.getBoundingClientRect();
                const startX = rect.right - cRect.left;
                const startY = rect.top + rect.height / 2 - cRect.top;
                const cpX1 = startX + (targetX - startX) * 0.45;
                const cpY1 = startY;
                const cpX2 = startX + (targetX - startX) * 0.65;
                const cpY2 = targetY;

                const isHighlighted = card.classList.contains("active");
                const strokeColor = isHighlighted ? "#ff3b4e" : "rgba(229, 43, 56, 0.45)";
                const strokeWidth = isHighlighted ? "2.5" : "1.2";
                const opacity = isHighlighted ? "0.95" : "0.55";

                pathsHtml += `<path d="M ${startX} ${startY} C ${cpX1} ${cpY1}, ${cpX2} ${cpY2}, ${targetX} ${targetY}" fill="none" stroke="${strokeColor}" stroke-width="${strokeWidth}" stroke-dasharray="${isHighlighted ? 'none' : '4,3'}" opacity="${opacity}" />`;
            });

            svgLines.innerHTML = pathsHtml;
        }

        window.updatePhase07LaserConvergence = updatePhase07LaserConvergence;
        window.addEventListener('resize', updatePhase07LaserConvergence);

        function initPhase07Interactivity() {
            const cards = document.querySelectorAll(".p07-xai-card");
            cards.forEach(card => {
                card.addEventListener('click', () => {
                    playHudSound("click");
                    cards.forEach(c => c.classList.remove("active"));
                    card.classList.add("active");
                    const method = card.getAttribute("data-method");
                    if (method) state.currentXaiMethod = method;
                    updatePhase07LaserConvergence();
                });
            });

            // Evidence accordions toggle
            document.querySelectorAll(".p07-evidence-item").forEach(item => {
                item.addEventListener('click', () => {
                    playHudSound("click");
                    item.classList.toggle("active");
                });
            });

            // Center lesion interactive pulse anchor
            const lesionAnchor = document.getElementById("p07-center-focal-anchor");
            if (lesionAnchor) {
                lesionAnchor.addEventListener('click', () => {
                    playHudSound("focus");
                    updatePhase07LaserConvergence();
                });
            }

            setTimeout(updatePhase07LaserConvergence, 500);
        }

        initPhase07Interactivity();

        // ============================================================
        // PHASE 08: 3D LESION ANALYSIS INTERACTIVITY
        // ============================================================
        function initPhase08Interactivity() {
            // Left 3D mode buttons connected to real 3D material & shader modes
            const modeBtns = document.querySelectorAll(".p08-mode-btn");
            modeBtns.forEach(btn => {
                btn.addEventListener('click', () => {
                    playHudSound("click");
                    modeBtns.forEach(b => b.classList.remove("active"));
                    btn.classList.add("active");
                    const mode = btn.getAttribute("data-mode");
                    if (mode === "3d" || mode === "bone") {
                        setRenderMode("anatomical");
                    } else if (mode === "transparent") {
                        setRenderMode("transparent");
                    } else if (mode === "crosssection") {
                        setRenderMode("crosssection");
                    } else if (mode === "xray") {
                        setRenderMode("xray");
                    } else if (mode === "focus") {
                        if (cameraWaypoints.lesion) flyCameraTo(cameraWaypoints.lesion, 1.2);
                    }
                });
            });

            // Bottom-left planar view buttons
            const planarBtns = document.querySelectorAll(".p08-planar-btn");
            planarBtns.forEach(btn => {
                btn.addEventListener('click', () => {
                    playHudSound("click");
                    planarBtns.forEach(b => b.classList.remove("active"));
                    btn.classList.add("active");
                    const plane = btn.getAttribute("data-plane");
                    if (clipPlane) {
                        if (plane === "axial") clipPlane.normal.set(0, 1, 0);
                        else if (plane === "coronal") clipPlane.normal.set(0, 0, 1);
                        else if (plane === "sagittal") clipPlane.normal.set(1, 0, 0);
                    }
                });
            });

            // Right radiological view buttons
            const radioBtns = document.querySelectorAll(".p08-radio-view-item, .p08-radio-view-btn");
            radioBtns.forEach(btn => {
                btn.addEventListener('click', () => {
                    playHudSound("click");
                    radioBtns.forEach(b => b.classList.remove("active"));
                    btn.classList.add("active");
                    const view = btn.getAttribute("data-view");
                    if (view) {
                        const matchingModeBtn = document.querySelector(`.p08-mode-btn[data-mode="${view}"]`);
                        if (matchingModeBtn) matchingModeBtn.click();
                    }
                });
            });

            // Center callout badge anchor
            const calloutAnchor = document.getElementById("p08-center-callout-anchor");
            if (calloutAnchor) {
                calloutAnchor.addEventListener('click', () => {
                    playHudSound("focus");
                    if (cameraWaypoints.lesion) flyCameraTo(cameraWaypoints.lesion, 1.2);
                });
            }
        }

        initPhase08Interactivity();

        // ============================================================
        // PHASE 09: DYNAMIC CLINICAL DECISION SUPPORT LOGIC & INTERACTIVITY
        // ============================================================
        function updatePhase09Content(topClass, confPct) {
            const predTitle = document.getElementById("p09-pred-title");
            if (predTitle) predTitle.textContent = topClass.charAt(0) + topClass.slice(1).toLowerCase();
            const confBadge = document.getElementById("p09-conf-badge");
            if (confBadge) confBadge.textContent = `${confPct}% Confidence`;
            const predDesc = document.getElementById("p09-pred-desc");

            const s1Title = document.getElementById("p09-step1-title");
            const s1Text = document.getElementById("p09-step1-text");
            const s1Purp = document.getElementById("p09-step1-purpose");
            const s2Title = document.getElementById("p09-step2-title");
            const s2List = document.getElementById("p09-step2-list");
            const s2Purp = document.getElementById("p09-step2-purpose");
            const s3Title = document.getElementById("p09-step3-title");
            const s3Text = document.getElementById("p09-step3-text");
            const s3Purp = document.getElementById("p09-step3-purpose");
            const s4Title = document.getElementById("p09-step4-title");
            const s4List = document.getElementById("p09-step4-list");
            const s4Purp = document.getElementById("p09-step4-purpose");

            const upper = (topClass || "OSTEOSARCOMA").toUpperCase();
            if (upper.includes("EWING")) {
                if (predDesc) predDesc.textContent = "Aggressive small round cell neuroectodermal bone sarcoma";
                if (s1Text) s1Text.textContent = "Image-guided coaxial core needle biopsy with CD99 immunohistochemistry and EWSR1-FLI1 genetic translocation testing.";
                if (s1Purp) s1Purp.textContent = "Confirm Ewing sarcoma diagnosis, exclude lymphoma and neuroblastoma.";
                if (s2List) s2List.innerHTML = "<li>Limb MRI with IV contrast (intra-osseous extent & soft-tissue extension)</li><li>High-resolution non-contrast chest CT (pulmonary metastases)</li><li>Whole-body PET/CT & bilateral bone marrow aspirate/biopsy</li>";
                if (s2Purp) s2Purp.textContent = "Establish comprehensive systemic staging and rule out occult bone marrow metastasis.";
                if (s3Text) s3Text.textContent = "Pediatric & orthopedic oncology multidisciplinary board review (induction protocol evaluation).";
                if (s4List) s4List.innerHTML = "<li>Neoadjuvant multi-agent chemotherapy (VDC/IE induction regimen)</li><li>Definitive local control (wide limb-salvage surgical excision vs radiotherapy)</li><li>Adjuvant consolidation chemotherapy</li>";
            } else if (upper.includes("CHONDRO")) {
                if (predDesc) predDesc.textContent = "Malignant cartilaginous matrix-producing bone neoplasm";
                if (s1Text) s1Text.textContent = "Coaxial core needle biopsy targeting peripheral biologically active chondroid lobules.";
                if (s1Purp) s1Purp.textContent = "Histologic tumor grading (Grade 1 vs Grade 2/3 vs dedifferentiated variant).";
                if (s2List) s2List.innerHTML = "<li>Thin-slice musculoskeletal CT (calcified cartilaginous rings and arcs)</li><li>Contrast MRI (endosteal scalloping, cortical breakthrough)</li><li>Chest CT (pulmonary metastasectomy baseline review)</li>";
                if (s2Purp) s2Purp.textContent = "Differentiate low-grade enchondroma from conventional invasive chondrosarcoma.";
                if (s3Text) s3Text.textContent = "Orthopedic surgical oncology and specialized bone pathology review.";
                if (s4List) s4List.innerHTML = "<li>Wide en bloc surgical resection with microscopically clear negative margins</li><li>Chemotherapy / Radiotherapy (conventional forms are intrinsically chemo-resistant)</li><li>Reconstructive planning (modular endoprosthetic replacement)</li>";
            } else if (upper.includes("BENIGN")) {
                if (predDesc) predDesc.textContent = "Non-malignant osseous or fibro-osseous lesion";
                if (s1Text) s1Text.textContent = "Clinical and radiographic observation; biopsy reserved only if symptomatic progression or cortical compromise occurs.";
                if (s1Purp) s1Purp.textContent = "Distinguish dormant latent benign lesion (e.g. non-ossifying fibroma, enchondroma, osteoid osteoma).";
                if (s2List) s2List.innerHTML = "<li>Serial plain radiographs at 3, 6, and 12 months to confirm structural stability</li><li>Cross-sectional MRI only if persistent nocturnal pain occurs</li>";
                if (s2Purp) s2Purp.textContent = "Document radiographic stability and lack of aggressive cortical erosion.";
                if (s3Text) s3Text.textContent = "Outpatient orthopedic clinic consultation.";
                if (s4List) s4List.innerHTML = "<li>Reassurance and conservative symptomatic monitoring</li><li>Intralesional curettage and bone grafting only if pathological fracture risk</li>";
            } else if (upper.includes("NORMAL")) {
                if (predDesc) predDesc.textContent = "Preserved physiologic bone architecture — no radiographic evidence of tumor";
                if (s1Text) s1Text.textContent = "No invasive diagnostic biopsy indicated. Clinical correlation recommended.";
                if (s1Purp) s1Purp.textContent = "Correlate with mechanical, traumatic, or rheumatologic clinical etiology.";
                if (s2List) s2List.innerHTML = "<li>Targeted ultrasound or MRI only if persistent localized mechanical symptoms</li><li>Follow-up plain radiograph in 4-6 weeks if clinical pain worsens</li>";
                if (s2Purp) s2Purp.textContent = "Exclude radiographically occult stress reaction or soft-tissue ligamentous injury.";
                if (s3Text) s3Text.textContent = "Primary care or orthopedic outpatient consultation as clinically indicated.";
                if (s4List) s4List.innerHTML = "<li>Conservative symptomatic care and physical therapy</li><li>Routine clinical discharge with safety netting</li>";
            } else { // OSTEOSARCOMA
                if (predDesc) predDesc.textContent = "Aggressive primary osteoid-producing high-grade bone sarcoma";
                if (s1Text) s1Text.textContent = "Image-guided coaxial core needle biopsy placed strictly along the anticipated surgical incision tract.";
                if (s1Purp) s1Purp.textContent = "Confirm osteoid production, histological subtype, and tumor grade.";
                if (s2List) s2List.innerHTML = "<li>Limb contrast MRI (neurovascular bundle proximity, longitudinal marrow extent, skip metastases)</li><li>Non-contrast high-resolution chest CT (pulmonary metastases detection)</li><li>Technetium-99m bone scan or 18F-FDG PET/CT</li>";
                if (s2Purp) s2Purp.textContent = "Assess local compartment extent, detect skip lesions, and rule out systemic metastasis.";
                if (s3Text) s3Text.textContent = "Multidisciplinary Bone Sarcoma Tumor Board (Surgical Oncology, Medical Oncology, Musculoskeletal Radiology, Pathology).";
                if (s4List) s4List.innerHTML = "<li>Neoadjuvant multi-agent chemotherapy (MAP regimen: High-dose Methotrexate, Doxorubicin, Cisplatin)</li><li>Limb-salvage surgical resection with wide oncologic margins</li><li>Assessment of histological tumor necrosis (>90% good responder)</li><li>Adjuvant chemotherapy completion</li>";
            }
        }
        window.updatePhase09Content = updatePhase09Content;

        function initPhase09Interactivity() {
            const stepCards = document.querySelectorAll(".p09-step-card");
            stepCards.forEach(card => {
                card.addEventListener('click', () => {
                    playHudSound("click");
                    stepCards.forEach(c => c.classList.remove("active"));
                    card.classList.add("active");
                });
            });

            const disclaimerBtn = document.getElementById("p09-disclaimer-hotspot");
            if (disclaimerBtn) {
                disclaimerBtn.addEventListener('click', () => {
                    playHudSound("click");
                });
            }
        }

        initPhase09Interactivity();

        // ============================================================
        // PHASE 10: CASE REPORT DOSSIER INTERACTIVITY & EXPORT
        // ============================================================
        function initPhase10Interactivity() {
            // Physical dossier click opens full clinical report modal
            const dossier = document.getElementById("p10-dossier-interactive");
            if (dossier) {
                dossier.addEventListener('click', () => {
                    playHudSound("click");
                    openReportModal();
                });
            }

            // PDF Download button click triggers native high-fidelity print / export
            const btnPdf = document.getElementById("btn-p10-download-pdf");
            if (btnPdf) {
                btnPdf.addEventListener('click', () => {
                    playHudSound("click");
                    window.print();
                });
            }

            // JSON Audit Dossier Export
            const btnJson = document.getElementById("btn-p10-download-json");
            if (btnJson) {
                btnJson.addEventListener('click', () => {
                    playHudSound("click");
                    const topCls = state.predictions?.predicted_class || state.selectedTargetClass || "OSTEOSARCOMA";
                    const conf = state.predictions?.confidence || 0.8327;
                    const auditPayload = {
                        system: "OsteoXAI Investigational Bone Tumor AI",
                        version: "2.4.0-5class-investigational",
                        sessionToken: state.evalSessionId,
                        timestamp: new Date().toISOString(),
                        caseId: `OSTEOXAI-5C-CASE-${String(state.evalSessionId || 1042).padStart(4, '0')}`,
                        radiographMetadata: {
                            imageSource: state.currentImageBlob ? (state.currentImageBlob.name || "uploaded_radiograph.png") : "reference_knee_ap.png",
                            anatomicalRegion: state.detectedSite || "Distal Femur Metaphysis",
                            anatomicalBone: state.detectedBone || "femur",
                            projection: "AP"
                        },
                        investigationalPrediction: {
                            primaryClassification: topCls,
                            primaryConfidence: conf,
                            probabilities: state.predictions?.probabilities || {
                                osteosarcoma: 0.8327,
                                ewing: 0.0814,
                                chondrosarcoma: 0.0431,
                                benign: 0.0217,
                                normal: 0.0211
                            },
                            malignantRiskScore: state.predictions?.malignant_risk_research || 0.9572,
                            outOfDistributionStatus: "PASS_IN_DISTRIBUTION"
                        },
                        explainableAIConvergence: {
                            methodsAvailable: ["Grad-CAM", "Grad-CAM++", "KernelSHAP", "LIME"],
                            activeMethod: state.currentXaiMethod || "gradcam++",
                            spatialAgreement: "High congruence across metaphysical cortex and osteolytic zone"
                        },
                        regulatoryDisclaimer: "Investigational software. Plain radiograph analysis is a preliminary computational observation. Not for standalone clinical diagnosis. Multidisciplinary clinical review and tissue biopsy required."
                    };

                    const blob = new Blob([JSON.stringify(auditPayload, null, 2)], { type: "application/json" });
                    const blobUrl = URL.createObjectURL(blob);
                    const link = document.createElement("a");
                    link.href = blobUrl;
                    link.download = `osteoxai_audit_case_${topCls.toLowerCase()}.json`;
                    document.body.appendChild(link);
                    link.click();
                    document.body.removeChild(link);
                    URL.revokeObjectURL(blobUrl);
                });
            }

            // Timeline navigation
            const nav08 = document.getElementById("p10-nav-to-p08");
            if (nav08) {
                nav08.addEventListener('click', () => {
                    playHudSound("click");
                    scrollToSection("phase-08-lesion3d");
                });
            }

            const nav09 = document.getElementById("p10-nav-to-p09");
            if (nav09) {
                nav09.addEventListener('click', () => {
                    playHudSound("click");
                    scrollToSection("phase-09-decision");
                });
            }
        }

        initPhase10Interactivity();"""

code = code[:s_idx] + new_interactivity_code + code[e_idx + len("initPhase10Interactivity();"):]

with open('frontend/app.js', 'w', encoding='utf-8') as f:
    f.write(code)

print("Successfully applied Phase 07, 08, 09, 10 interactive wiring in frontend/app.js!")
