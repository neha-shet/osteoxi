# OsteoXAI — Rare-Class Expansion v2: License & Legal Audit

**Document Identifier:** `OSTEOXAI-V2-LIC-AUDIT-001`  
**Execution Date:** September 19, 2026  
**Status:** LICENSE & USAGE RIGHTS AUDIT COMPLETED  
**Standard Enforced:** Open Commercial / Machine Learning Training Permissibility (CC BY 4.0 / CC0 / Public Domain)

---

## 1. Executive Summary

A legal, licensing, and ethical usage audit was performed for all external candidate repositories and assets investigated during **Rare-Class Expansion v2**.

To safeguard the intellectual property, regulatory compliance, and clinical validity of the OsteoXAI system, strict licensing gates are maintained:
1. **Permitted for ML Training Integration:**
   - Creative Commons Attribution (CC BY 2.0, 3.0, 4.0)
   - Creative Commons Zero (CC0 / Public Domain Dedication)
   - U.S. Government Public Domain Work
2. **Restricted / Quarantined as REFERENCE_ONLY:**
   - Creative Commons Non-Commercial (CC BY-NC, CC BY-NC-SA)
   - Creative Commons No-Derivatives (CC BY-ND, CC BY-NC-ND)
   - Educational-Only Fair Use Repositories
3. **Strictly Prohibited & REJECTED:**
   - Proprietary / All Rights Reserved without institutional license
   - Scraped third-party material violating platform Terms of Service
   - Restricted hospital data lacking formal Data Transfer Agreements (DTA)

---

## 2. Comprehensive Repository License Matrix

| Repository / Source | Host Organization / Jurisdiction | Governing License | Commercial ML Training Permitted? | Redistribution Permitted? | Attribution Required? | Legal Determination |
| :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **Eurorad** | European Society of Radiology (Austria/EU) | **CC BY-NC-SA 4.0** | **NO** | ShareAlike only | YES | **REFERENCE_ONLY** (Non-commercial restriction; cannot be merged into production ML training distributions) |
| **WebPathology** | Dharam M. Ramnani, MD (USA) | **All Rights Reserved** / Radiopaedia CC BY-NC-ND | **NO** | NO | YES | **REJECTED / REFERENCE_ONLY** (Explicit prohibition against copying, displaying, or framing without express permission) |
| **MedPix 2.0** | National Library of Medicine / NIH (USA) | US Government Work / Public Domain | YES | YES | YES | **REJECTED (MODALITY)** (License is compatible, but images are 100% CT/MRI; zero plain radiographs) |
| **Gitto et al. (2024)** | *EBioMedicine* (Elsevier / Fondazione IRCCS) | Institutional Review Board Restricted | **NO** (Without DTA) | NO | YES | **REJECTED** (Requires formal institutional Data Transfer Agreement and ethics committee approval) |
| **Hübner et al. (2023)** | GitHub `FlorianH3000/ewing` (Germany) | Restricted under German BDSG / EU GDPR | **NO** | NO | N/A | **REJECTED** (Raw medical images withheld by German hospital data protection laws; code only) |
| **Arun et al. (2026)** | *Diagnostics* (MDPI) / Radiopaedia | Radiopaedia Terms / CC BY-NC-SA | **NO** | NO | YES | **REJECTED** (Third-party material extracted from Radiopaedia; non-commercial restriction) |
| **EMBL-EBI BioStudies** | European Bioinformatics Institute (UK/EU) | **CC0 (Public Domain)** | YES | YES | NO | **REJECTED (MODALITY)** (License is fully compatible, but modality is whole-slide tissue histology/proteomics) |
| **BTXRD (Figshare)** | Hu et al. (China) | **CC BY 4.0** | YES | YES | YES | **REJECTED (POOLED)** (License is fully compatible, but Ewing and Chondrosarcoma are pooled into aggregate `other mt`) |
| **MURA** | Stanford ML Group (USA) | Research Non-Commercial License | **NO** | NO | YES | **REJECTED** (Non-commercial license + binary label mismatch) |

---

## 3. Detailed Legal Evaluation of Major Sources

### 3.1 Eurorad (European Society of Radiology)
- **License Terms:** Content published on Eurorad is governed by the *Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International License* (CC BY-NC-SA 4.0).
- **Legal Analysis:**
  - Section 3(a)(1) explicitly limits the grant: *"You may not use the material for commercial purposes."*
  - Section 3(b) imposes the ShareAlike obligation: *"If you remix, transform, or build upon the material, you must distribute your contributions under the same license as the original."*
- **Application to OsteoXAI:** Integrating CC BY-NC-SA assets into model training weights creates copyleft contamination, restricting the entire trained model and backend inference distribution to non-commercial sharealike licenses.
- **Legal Verdict:** **QUARANTINED AS REFERENCE_ONLY**. Under no circumstances may Eurorad images be merged into training or validation partitions.

### 3.2 WebPathology (`webpathology.com`)
- **License Terms:** Copyrighted by Dharam M. Ramnani, MD. Terms of use state: *"The contents of WebPathology are for personal, noncommercial, educational use only... You may not copy, reproduce, republish, upload, post, display, transmit, or frame any materials without express permission."*
- **Legal Analysis:** The repository does not provide an open-access machine learning license. Radiographs hosted on the site are largely licensed under third-party agreements (including Radiopaedia CC BY-NC-ND).
- **Legal Verdict:** **REJECTED**.

### 3.3 Institutional Repositories (Munich/Freiburg Cohort & Gitto et al. Cohort)
- **Legal Framework:** Governed by the European General Data Protection Regulation (GDPR / DSGVO Art. 9) and the German Federal Data Protection Act (BDSG).
- **Legal Analysis:** Plain radiographs from clinical oncology patients contain sensitive personal health data. Under German and Italian healthcare regulations, secondary use for artificial intelligence training requires explicit patient consent or specific institutional ethics committee waiver accompanied by a signed bilateral Data Transfer Agreement (DTA).
- **Legal Verdict:** **REJECTED FOR PUBLIC ACQUISITION**. In accordance with the project's strict No-Contact / No-Email / No-DTA mandate, these cohorts cannot be accessed in this phase.
