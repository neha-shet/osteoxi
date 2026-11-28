# INCOMING CASE VERIFICATION CHECKLIST: TECHNICAL UNIVERSITY OF MUNICH / KLINIKUM RECHTS DER ISAR (MUNICH, GERMANY)
## 16-Point Forensic Quality Gate for Rare-Class Admission

**Source:** Technical University of Munich / Klinikum rechts der Isar (Munich, Germany)  
**Gate Requirement:** All 16 criteria must evaluate to TRUE for admission.  

---

### FORENSIC AUDIT CHECKLIST

| Criterion | Check | Verification Standard |
| :---: | :--- | :--- |
| **1** | [ ] **Human Patient** | Clinical human patient confirmed (veterinary/phantom disqualified). |
| **2** | [ ] **Primary Bone Tumor** | Tumor originates in osseous skeleton (soft-tissue lesions disqualified). |
| **3** | [ ] **Target Histology** | Confirmed as **Ewing Sarcoma** or **Chondrosarcoma** (osteosarcoma or benign disqualified). |
| **4** | [ ] **Modality Purity** | Conventional planar radiograph ONLY (CT, MRI, PET, ultrasound disqualified). |
| **5** | [ ] **Legitimate Access** | Authorized under executed Inter-University Data Transfer Agreement (GDPR Art. 89) or open CC BY license. |
| **6** | [ ] **Defensible Provenance** | Center provenance, retrospective study timeframe, and ethics documented. |
| **7** | [ ] **Pathology Verified** | Histopathology confirmed via biopsy or surgical pathology review. |
| **8** | [ ] **Pre-Treatment Baseline** | Radiograph taken before surgical resection, radiation, or chemotherapy. |
| **9** | [ ] **Patient Linkage** | Anonymized subject ID provided to group multiple views to single patient. |
| **10** | [ ] **Hardware-Free** | Anatomy free of orthopedic prostheses, plates, screws, intramedullary rods, or cement. |
| **11** | [ ] **No CT/MRI Substitution** | No cross-sectional CT or MRI slices admitted as planar radiographs. |
| **12** | [ ] **No Pathology Photos** | Gross pathology photos and histology micrographs strictly excluded. |
| **13** | [ ] **No Composite Montages** | Single radiographic view per image file; multi-modality montages disqualified. |
| **14** | [ ] **Non-Veterinary** | Confirmed human osseous pathology. |
| **15** | [ ] **Deduplication Check** | Cryptographic SHA-256 and perceptual hash confirms zero duplicate overlap with OsteoXAI baseline. |
| **16** | [ ] **Valid Research License** | Signed research agreement permits academic machine learning training & benchmarking. |

### ADMISSION VERDICT RULE:
- If all 16 pass: `admission_status` = `ADMITTED_VERIFIED_EXTERNAL`
- If ANY fail: `admission_status` = `REJECTED`, reason logged in register.
