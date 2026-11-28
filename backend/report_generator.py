"""
OsteoXAI Clinical Diagnostic Radiology & Oncology Report Generator
Formats complete AI Diagnostic Consultation reports with MSTS Staging,
Radiomics Profile, XAI Multi-Tier Visual Evidence, and Actionable Clinical Recommendations.
"""

from datetime import datetime

class ReportGenerator:
    def generate_html_report(self, case_meta: dict, diagnosis: dict, xai_data: dict, radiomics: dict) -> str:
        """
        Generate self-contained, printable clinical AI radiology report in HTML.
        """
        patient = case_meta.get("patient", {
            "age": "N/A",
            "gender": "N/A",
            "site": "Bone / Skeleton",
            "history": "Diagnostic medical imaging consultation requested."
        })
        case_title = case_meta.get("title", "Clinical Bone Imaging Study")
        case_id = case_meta.get("id", "CASE-UNKNOWN")
        report_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        pred_class = diagnosis["predicted_class"]
        confidence = diagnosis["confidence"] * 100
        malignancy_score = diagnosis["malignancy_score"] * 100
        uncertainty = diagnosis["uncertainty"] * 100
        msts_stage = diagnosis["msts_stage"]
        urgency = diagnosis["clinical_urgency"]

        is_malignant = diagnosis.get("is_malignant", False) or pred_class in ["MALIGNANT", "Osteosarcoma", "Ewing's Sarcoma", "Chondrosarcoma"]
        badge_color = "#ff3366" if is_malignant else "#00e676" if pred_class in ["Normal Bone", "NORMAL"] else "#ffb703"

        # Probability distribution rows
        prob_rows = ""
        for cls_name, prob in diagnosis["probabilities"].items():
            pct = round(prob * 100, 1)
            bar_w = max(4, pct)
            color = "#ff3366" if (cls_name == "MALIGNANT" or "Sarcoma" in cls_name or "Osteosarcoma" in cls_name) else "#00e676" if cls_name in ["Normal Bone", "NORMAL"] else "#ffb703"
            prob_rows += f"""
            <div style="margin-bottom: 8px;">
                <div style="display: flex; justify-content: space-between; font-size: 13px; margin-bottom: 2px;">
                    <span><strong>{cls_name}</strong></span>
                    <span>{pct}%</span>
                </div>
                <div style="background: #202636; height: 8px; border-radius: 4px; overflow: hidden;">
                    <div style="background: {color}; width: {bar_w}%; height: 100%; border-radius: 4px;"></div>
                </div>
            </div>
            """

        # Archived 5-class subtype reference (if present)
        archived_box = ""
        archived_subtypes = diagnosis.get("subtypes_5class_archived")
        if archived_subtypes and isinstance(archived_subtypes, dict):
            arch_pred = archived_subtypes.get("predicted_class", "N/A")
            arch_conf = float(archived_subtypes.get("confidence", 0.0)) * 100
            archived_box = f"""
            <div style="margin-top: 12px; padding: 10px 12px; background: #161c28; border: 1px dashed #3a4760; border-radius: 6px; font-size: 11px;">
                <div style="color: #94a3b8; font-weight: 700; text-transform: uppercase; margin-bottom: 4px;">SOURCE SUBTYPE / DEVELOPMENT AUDIT</div>
                <div style="color: #cbd5e1;">Archived 5-Class Reference: <strong>{arch_pred}</strong> (Reference Confidence: {arch_conf:.1f}%)</div>
                <div style="color: #64748b; font-size: 10px; margin-top: 2px;">Investigational research metadata only. The 3-class model did not clinically diagnose this specific histological subtype.</div>
            </div>
            """

        # SHAP Waterfall drivers
        shap_pos_items = ""
        for f in xai_data["shap"]["top_drivers_positive"]:
            shap_pos_items += f"""
            <li style="margin-bottom: 4px; color: #ff6b81;">
                <strong>+{f['shap_value']}</strong>: {f['display_name']} (Measured: {f['raw_value']})
            </li>
            """

        shap_neg_items = ""
        for f in xai_data["shap"]["top_drivers_negative"]:
            shap_neg_items += f"""
            <li style="margin-bottom: 4px; color: #2ed573;">
                <strong>{f['shap_value']}</strong>: {f['display_name']} (Measured: {f['raw_value']})
            </li>
            """

        # Clinical Concepts Table
        cc = xai_data["clinical_concepts"]
        
        # Base64 Heatmaps
        grad_cam_img = xai_data["heatmaps"]["grad_cam_b64"]
        saliency_img = xai_data["heatmaps"]["saliency_b64"]
        lime_img = xai_data["heatmaps"]["lime_overlay_b64"]

        # Recommendations based on class
        if is_malignant:
            recommendations = """
            <ol style="padding-left: 20px; line-height: 1.6;">
                <li><strong>Urgent Orthopedic Oncology Referral</strong> for multidisciplinary tumor board evaluation and comprehensive surgical staging.</li>
                <li><strong>Contrast-Enhanced MRI of Affected Limb</strong>: With full compartment coverage to determine precise intra-osseous longitudinal extent, neurovascular bundle proximity, and skip lesions.</li>
                <li><strong>Systemic Staging Workup</strong>: High-resolution Chest CT (to rule out pulmonary metastases) and Whole-Body 99mTc Bone Scintigraphy or 18F-FDG PET-CT.</li>
                <li><strong>Image-Guided Core Needle Biopsy</strong>: Must be performed by or in direct consultation with the operating orthopedic oncologic surgeon along the planned surgical resection tract.</li>
            </ol>
            """
        elif pred_class in ["Benign Bone Lesion", "BENIGN"]:
            recommendations = """
            <ol style="padding-left: 20px; line-height: 1.6;">
                <li><strong>Baseline MSK Radiology Follow-up</strong>: Interval plain radiography in 4-6 months to document lesion stability and ensure absence of cortical erosion.</li>
                <li><strong>Advanced MRI / CT Imaging</strong>: Indicated only if the patient develops localized pain, mechanical joint impingement, rapid growth, or neurovascular compression.</li>
                <li><strong>Elective Excision</strong>: Reserved for symptomatic osteochondromas, mechanical limitation, or secondary bursitis.</li>
            </ol>
            """
        else:
            recommendations = """
            <ol style="padding-left: 20px; line-height: 1.6;">
                <li><strong>Reassurance & Routine Clinical Follow-up</strong>: Preserved cortical architecture and physiological trabecular bone structure.</li>
                <li><strong>Symptomatic / Muscular Rehabilitation</strong>: As clinically indicated for soft tissue contusion or sprain.</li>
            </ol>
            """

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>OsteoXAI — AI-Assisted Clinical Bone Oncology Consultation Report - {case_id}</title>
    <style>
        body {{
            font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, Helvetica, Arial, sans-serif;
            background: #0f121a;
            color: #e2e8f0;
            padding: 30px;
            margin: 0;
            line-height: 1.5;
        }}
        .report-card {{
            max-width: 900px;
            margin: 0 auto;
            background: #171d2b;
            border: 1px solid #2a3449;
            border-radius: 12px;
            padding: 35px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.5);
        }}
        .header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 2px solid #2a3449;
            padding-bottom: 20px;
            margin-bottom: 25px;
        }}
        .logo-title {{
            display: flex;
            align-items: center;
            gap: 12px;
        }}
        .logo-icon {{
            background: linear-gradient(135deg, #00f0ff, #7b2cbf);
            width: 44px;
            height: 44px;
            border-radius: 10px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 22px;
            font-weight: bold;
            color: #fff;
        }}
        .badge {{
            display: inline-block;
            padding: 6px 14px;
            border-radius: 20px;
            font-size: 13px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        .grid-2 {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
            margin-bottom: 25px;
        }}
        .grid-3 {{
            display: grid;
            grid-template-columns: 1fr 1fr 1fr;
            gap: 15px;
            margin-bottom: 25px;
        }}
        .section-box {{
            background: #1f2739;
            border: 1px solid #2d3a52;
            border-radius: 8px;
            padding: 18px;
        }}
        .section-title {{
            font-size: 14px;
            font-weight: 700;
            color: #00f0ff;
            text-transform: uppercase;
            letter-spacing: 1px;
            margin-bottom: 12px;
            display: flex;
            align-items: center;
            gap: 6px;
        }}
        .data-label {{
            font-size: 12px;
            color: #94a3b8;
            text-transform: uppercase;
        }}
        .data-val {{
            font-size: 14px;
            color: #f1f5f9;
            font-weight: 600;
            margin-bottom: 8px;
        }}
        .image-preview {{
            width: 100%;
            border-radius: 6px;
            border: 1px solid #3b4863;
            background: #000;
        }}
        .print-btn {{
            background: #00f0ff;
            color: #000;
            border: none;
            padding: 10px 20px;
            border-radius: 6px;
            font-weight: bold;
            cursor: pointer;
            float: right;
            margin-bottom: 20px;
        }}
        @media print {{
            body {{ background: #fff; color: #000; padding: 0; }}
            .report-card {{ background: #fff; border: none; box-shadow: none; padding: 10px; color: #000; }}
            .section-box {{ background: #f8fafc; border: 1px solid #cbd5e1; color: #000; }}
            .data-val, .data-label {{ color: #000; }}
            .print-btn {{ display: none; }}
        }}
    </style>
</head>
<body>
    <div class="report-card">
        <button class="print-btn" onclick="window.print()">🖨️ Print / Save as PDF</button>
        <div style="clear: both;"></div>

        <div class="header">
            <div class="logo-title">
                <div class="logo-icon">OX</div>
                <div>
                    <h1 style="margin: 0; font-size: 24px; color: #f8fafc;">OsteoXAI Intelligence Suite</h1>
                    <div style="font-size: 12px; color: #00f0ff; font-weight: 600;">AI-Assisted Clinical Bone Oncology Consultation Report</div>
                </div>
            </div>
            <div style="text-align: right;">
                <div style="font-size: 12px; color: #94a3b8;">Report ID: <strong>{case_id}</strong></div>
                <div style="font-size: 12px; color: #94a3b8;">Generated: {report_timestamp}</div>
                <span class="badge" style="background: {badge_color}22; color: {badge_color}; border: 1px solid {badge_color}; margin-top: 5px;">
                    {urgency.split(' - ')[0]}
                </span>
            </div>
        </div>

        <!-- Patient Demographics & Clinical Profile -->
        <div class="grid-2">
            <div class="section-box">
                <div class="section-title">👤 Patient & Study Demographics</div>
                <div style="display: grid; grid-template-columns: 1fr 1fr;">
                    <div>
                        <div class="data-label">Patient Age / Gender</div>
                        <div class="data-val">{patient['age']} Years / {patient['gender']}</div>
                    </div>
                    <div>
                        <div class="data-label">Anatomical Site</div>
                        <div class="data-val">{patient['site']}</div>
                    </div>
                </div>
                <div class="data-label">Clinical History & Presentation</div>
                <div class="data-val" style="font-weight: 400; font-size: 13px;">{patient['history']}</div>
                <div class="data-label">Serological / Biomarkers</div>
                <div class="data-val" style="font-weight: 400; font-size: 13px;">{patient.get('labs', 'Not specified')}</div>
            </div>

            <div class="section-box">
                <div class="section-title">🔬 AI-ASSISTED MODEL CLASSIFICATION</div>
                <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 10px; flex-wrap: wrap; gap: 8px;">
                    <div style="display: flex; align-items: baseline; gap: 10px;">
                        <span style="font-size: 22px; font-weight: 800; color: {badge_color};">{pred_class}</span>
                        <span style="font-size: 15px; font-weight: 700; color: #00f0ff;">Model Confidence: {confidence:.1f}%</span>
                    </div>
                    <div style="display: flex; gap: 6px;">
                        <span style="background: rgba(0, 240, 255, 0.15); color: #00f0ff; border: 1px solid rgba(0, 240, 255, 0.4); font-size: 10px; font-weight: 700; padding: 3px 8px; border-radius: 4px;">AI-ASSISTED RESULT</span>
                        <span style="background: rgba(245, 158, 11, 0.15); color: #fbbf24; border: 1px solid rgba(245, 158, 11, 0.4); font-size: 10px; font-weight: 700; padding: 3px 8px; border-radius: 4px;">HUMAN REVIEW REQUIRED</span>
                    </div>
                </div>
                <div class="data-label">MSTS / Enneking Surgical Staging</div>
                <div class="data-val" style="color: #fbbf24;">{msts_stage}</div>
                <div class="data-label">Model Epistemic Uncertainty</div>
                <div class="data-val">{uncertainty:.1f}% (Normalized Entropy)</div>
                <div class="data-label">Clinical Urgency Directive</div>
                <div class="data-val" style="font-size: 12px; color: #ff6b81;">{urgency}</div>
                <div style="margin-top: 10px; padding: 8px 10px; background: rgba(245, 158, 11, 0.08); border: 1px solid rgba(245, 158, 11, 0.25); border-radius: 4px; font-size: 11px; color: #fbbf24; line-height: 1.4;">
                    <strong>LIMITATION NOTICE:</strong> Some tumor classes have limited representation in the development data. Model outputs should be interpreted with appropriate clinical oversight.
                </div>
            </div>
        </div>

        <!-- Diagnostic Probabilities & Clinical Findings -->
        <div class="grid-2">
            <div class="section-box">
                <div class="section-title">📊 3-Class Diagnostic Probability Distribution</div>
                {prob_rows}
                {archived_box}
            </div>

            <div class="section-box">
                <div class="section-title">📑 MSK Structured Concept Findings</div>
                <table style="width: 100%; font-size: 12px; border-collapse: collapse;">
                    <tr style="border-bottom: 1px solid #2d3a52;">
                        <td style="padding: 4px 0; color: #94a3b8;">Cortical Integrity:</td>
                        <td style="padding: 4px 0; font-weight: 600; text-align: right; color: #f1f5f9;">{cc['cortical_integrity']['status']}</td>
                    </tr>
                    <tr style="border-bottom: 1px solid #2d3a52;">
                        <td style="padding: 4px 0; color: #94a3b8;">Periosteal Reaction:</td>
                        <td style="padding: 4px 0; font-weight: 600; text-align: right; color: #f1f5f9;">{cc['periosteal_reaction']['status']}</td>
                    </tr>
                    <tr style="border-bottom: 1px solid #2d3a52;">
                        <td style="padding: 4px 0; color: #94a3b8;">Matrix Mineralization:</td>
                        <td style="padding: 4px 0; font-weight: 600; text-align: right; color: #f1f5f9;">{cc['matrix_mineralization']['status']}</td>
                    </tr>
                    <tr style="border-bottom: 1px solid #2d3a52;">
                        <td style="padding: 4px 0; color: #94a3b8;">Zone of Transition:</td>
                        <td style="padding: 4px 0; font-weight: 600; text-align: right; color: #f1f5f9;">{cc['zone_of_transition']['status']}</td>
                    </tr>
                    <tr>
                        <td style="padding: 4px 0; color: #94a3b8;">Spiculation Grade:</td>
                        <td style="padding: 4px 0; font-weight: 600; text-align: right; color: #f1f5f9;">{cc['spiculation_grade']}</td>
                    </tr>
                </table>
            </div>
        </div>

        <!-- Explainable AI Visual Panel -->
        <div class="section-box" style="margin-bottom: 25px;">
            <div class="section-title">🔍 MODEL ATTENTION & SPATIAL ATTRIBUTIONS (EXPLAINABILITY PANEL)</div>
            <div style="font-size: 11px; color: #94a3b8; margin-bottom: 12px;"><strong>MODEL ATTENTION:</strong> Highlights image regions contributing to classification. Not a confirmed tumor boundary.</div>
            <div class="grid-3" style="margin-bottom: 0;">
                <div>
                    <div class="data-label" style="text-align: center; margin-bottom: 6px;">Grad-CAM (Model Attention Hotspot)</div>
                    <img src="{grad_cam_img}" class="image-preview" alt="Grad-CAM" />
                </div>
                <div>
                    <div class="data-label" style="text-align: center; margin-bottom: 6px;">Guided Saliency (Model Gradient Attention)</div>
                    <img src="{saliency_img}" class="image-preview" alt="Saliency" />
                </div>
                <div>
                    <div class="data-label" style="text-align: center; margin-bottom: 6px;">LIME Superpixel Attribution</div>
                    <img src="{lime_img}" class="image-preview" alt="LIME" />
                </div>
            </div>
        </div>

        <!-- SHAP Drivers & Radiomics Breakdown -->
        <div class="grid-2">
            <div class="section-box">
                <div class="section-title">📈 Top SHAP Radiomic Drivers (+ Malignancy)</div>
                <ul style="margin: 0; padding-left: 18px; font-size: 13px;">
                    {shap_pos_items if shap_pos_items else "<li style='color:#94a3b8;'>No positive malignancy drivers detected.</li>"}
                </ul>
            </div>
            <div class="section-box">
                <div class="section-title">📉 Top SHAP Radiomic Drivers (- Malignancy)</div>
                <ul style="margin: 0; padding-left: 18px; font-size: 13px;">
                    {shap_neg_items if shap_neg_items else "<li style='color:#94a3b8;'>No benign preserving drivers detected.</li>"}
                </ul>
            </div>
        </div>

        <!-- Actionable Recommendations -->
        <div class="section-box" style="margin-top: 25px; border-left: 4px solid #00f0ff;">
            <div class="section-title">📋 Clinical Oncology & Management Recommendations</div>
            {recommendations}
        </div>

        <!-- Footer / Certification -->
        <div style="margin-top: 30px; font-size: 11px; color: #64748b; text-align: center; border-top: 1px solid #2a3449; padding-top: 15px;">
            <p style="margin: 0 0 6px 0; font-weight: 600; color: #94a3b8;">MANDATORY CLINICAL DISCLAIMER: Clinical validity, regulatory clearance, and suitability for autonomous clinical diagnosis are NOT ESTABLISHED.</p>
            <p style="margin: 0;">OsteoXAI Clinical Research Decision Support System • Educational Prototyping Cohort Benchmark • For Investigational Use Only</p>
        </div>
    </div>
</body>
</html>
        """
        return html
