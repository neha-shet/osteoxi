import os

outreach_dir = "outputs/rare_class_expansion/institutional_outreach"
access_dir = "outputs/rare_class_expansion/access_requests"

# 1. Rizzoli Outreach Email
rizzoli_email = """# Institutional Outreach Draft: IRCCS Istituto Ortopedico Rizzoli
**Institution ID:** `INST_001_RIZZOLI`  
**Recipient:** Direzione Scientifica, IRCCS Istituto Ortopedico Rizzoli (Bologna, Italy)  
**Primary Email:** `direzione.scientifica@ior.it`  
**Secondary Email:** `urp@ior.it`  
**Subject:** Academic Research Collaboration Request: OsteoXAI — Transparent AI for Primary Bone Sarcomas (Plain Radiograph Cohort Access)  
**Status:** `STATUS: USER_MUST_SEND = TRUE` (Manual Researcher Dispatch Required — Automated Sending Prohibited)  

---

Dear Scientific Director and Respected Colleagues at Istituto Ortopedico Rizzoli,

I am writing to you on behalf of the **OsteoXAI** research initiative, an academic, investigator-initiated study focused on developing transparent, clinically explainable deep learning frameworks to assist radiologists and orthopedic oncology teams in the diagnostic assessment of primary bone tumors on conventional plain radiographs.

As the international reference center for musculoskeletal oncology and the custodians of the renowned Campanacci Bone Tumor Registry, the Istituto Ortopedico Rizzoli has set the global gold standard for sarcoma diagnosis, cytogenetics, and limb-salvage surgery.

### Purpose of Inquiry & Research Objective
While artificial intelligence models frequently achieve high performance on common musculoskeletal pathologies, rare primary bone malignancies—specifically **Ewing's Sarcoma** and **Chondrosarcoma**—suffer from profound under-representation in open-access machine learning benchmarks. Consequently, standard computer vision models frequently fail to generalize across diverse anatomical sites (such as pelvic, scapular, thoracic, and diaphyseal presentations).

To overcome this critical clinical limitation, we are developing prototypical few-shot embedding and radiomics-fusion architectures designed specifically for sample-efficient rare tumor classification. We are seeking an academic research collaboration with Rizzoli to incorporate a retrospective, de-identified cohort of plain transmission radiographs.

### Specific Data Request
We respectfully inquire regarding the possibility of an academic data-sharing collaboration or Data Transfer Agreement (DTA) covering:
1. **Ewing Sarcoma of Bone:** De-identified plain radiographs from **25 to 35 unique patients** (biopsy and/or EWSR1 molecular confirmation).
2. **Chondrosarcoma of Bone:** De-identified plain radiographs from **25 to 40 unique patients** (histopathologically confirmed Grades 1–3, Atypical Cartilaginous Tumors, or Dedifferentiated variants).
3. **Imaging Requirements:** Standard planar transmission radiographs (CR / DX in DICOM or uncompressed 16-bit format) captured at **pre-treatment baseline** (prior to surgery, radiation, or prosthetic reconstruction).
4. **Metadata:** Pseudonymized patient/study identifiers to ensure rigid patient-level cross-validation, anatomical site, and tumor grade/subtype.

### Patient Privacy & Data Governance Commitments
Our academic team guarantees complete adherence to Italian and European data governance standards:
- **Strict De-Identification:** Full compliance with EU GDPR (Regulation 2016/679, Article 89 for scientific research). All DICOM Protected Health Information (PHI) will be permanently stripped prior to transfer.
- **Bilateral Agreement:** We are fully prepared to review, sign, and execute Rizzoli's official Data Transfer Agreement (DTA) / Accordo di Collaborazione Scientifica.
- **Security & Non-Redistribution:** Data will reside exclusively on secure, encrypted academic servers. The images will NEVER be redistributed, made publicly downloadable, or utilized for commercial purposes.
- **Academic Recognition & Co-Authorship:** We warmly invite active scientific collaboration, and faculty members contributing to cohort curation and radiological validation will be offered co-authorship in all resultant academic publications.

We would be deeply honored to discuss this initiative at your convenience. Thank you very much for your time, leadership, and consideration.

Sincerely,  
**OsteoXAI Research Consortium**  
Investigator-Initiated Musculoskeletal AI Research  
*Status: Ready for Human Researcher Verification and Dispatch.*
"""

# 2. RNOH Outreach Email
rnoh_email = """# Institutional Outreach Draft: Royal National Orthopaedic Hospital NHS Trust
**Institution ID:** `INST_002_RNOH`  
**Recipient:** Research & Innovation Directorate / London Sarcoma Service, RNOH Stanmore (London, UK)  
**Primary Email:** `rnoh.research@nhs.net`  
**Secondary Email:** `rnoh.infogov@nhs.net`  
**Subject:** Academic Research Data Request: OsteoXAI — Interpretable Machine Learning for Primary Bone Sarcomas (Plain Radiograph Cohort)  
**Status:** `STATUS: USER_MUST_SEND = TRUE` (Manual Researcher Dispatch Required — Automated Sending Prohibited)  

---

Dear Research & Innovation Team and London Sarcoma Service Colleagues,

I am writing on behalf of **OsteoXAI**, an academic research project dedicated to creating interpretable, clinically transparent artificial intelligence tools to assist in the early identification and differential diagnosis of primary bone tumors on planar X-rays.

The Royal National Orthopaedic Hospital (RNOH) Stanmore and the London Sarcoma Service are internationally celebrated for excellence in musculoskeletal oncology, histopathology, and sarcoma patient care.

### Scientific Context & Request
Deep learning models for bone tumor detection frequently struggle with rare histological entities due to acute data scarcity in public repositories. In particular, **Ewing's Sarcoma** and **Chondrosarcoma** represent critical diagnostic categories where insufficient training sample diversity leads to severe out-of-distribution failure in clinical practice.

To establish rigorous, patient-level validation that satisfies translational benchmarks, we are requesting access to a retrospective cohort of pseudonymized plain radiographs under NHS research governance:
1. **Ewing Sarcoma:** Pre-treatment plain radiographs from **20 to 25 unique patients** (biopsy/EWSR1 confirmed).
2. **Chondrosarcoma:** Pre-treatment plain radiographs from **20 to 30 unique patients** (histopathologically confirmed Grades 1–3, ACT, or dedifferentiated).
3. **Imaging Specifications:** Standard digital planar transmission radiographs (CR/DX) in DICOM format; AP, lateral, or orthogonal views of the primary bone tumor prior to surgical resection.
4. **Metadata:** De-identified study linkage allowing strict patient-level deduplication, anatomical bone site, and histological classification.

### NHS Governance & Data Security Commitments
- **Caldicott Principles & UK GDPR:** Full compliance with UK Data Protection Act 2018 and NHS Caldicott Principles. All 18 patient identifiers permanently removed.
- **HRA & Institutional Approvals:** We are prepared to complete all required NHS Health Research Authority (HRA) documentation, non-interventional research project registrations, and standard NHS Data Sharing Agreements.
- **Non-Commercial Academic Use:** The data will be used exclusively for non-profit academic research. Raw images will remain securely stored on encrypted academic servers with restricted access and will never be published or redistributed.
- **Scholarly Collaboration:** We welcome the participation of RNOH clinical and radiology colleagues as academic collaborators and co-authors on subsequent peer-reviewed manuscripts.

We would welcome the opportunity to submit a formal application through your Research & Innovation portal.

Yours sincerely,  
**OsteoXAI Research Consortium**  
Investigator-Initiated Musculoskeletal AI Research  
*Status: Ready for Human Researcher Verification and Dispatch.*
"""

# 3. MD Anderson Outreach Email
mda_email = """# Institutional Outreach Draft: UT MD Anderson Cancer Center
**Institution ID:** `INST_003_MDA`  
**Recipient:** Department of Orthopaedic Oncology / Sarcoma Center, UT MD Anderson Cancer Center (Houston, USA)  
**Primary Email:** `sarcoma-research@mdanderson.org`  
**Secondary Email:** `transferoffice@mdanderson.org`  
**Subject:** Academic Research Collaboration: OsteoXAI — Explainable Deep Learning for Bone Sarcoma Classification (Plain Radiograph Cohort Access)  
**Status:** `STATUS: USER_MUST_SEND = TRUE` (Manual Researcher Dispatch Required — Automated Sending Prohibited)  

---

Dear Faculty and Clinical Research Directors,

I am contacting you regarding **OsteoXAI**, an investigator-initiated academic research initiative developing explainable deep learning frameworks to aid in the radiographic classification of primary bone malignancies.

MD Anderson Cancer Center represents the preeminent oncology institution in the United States, possessing unmatched clinical experience and world-leading diagnostic depth across rare musculoskeletal sarcomas.

### Research Motivation
Modern computer vision systems applied to plain radiography are severely limited by the scarcity of biopsy-confirmed rare-class cohorts. In bone oncology, **Chondrosarcoma** (across central, peripheral, periosteal, and dedifferentiated subtypes) and **Ewing's Sarcoma** are routinely under-represented. Our project is evaluating whether prototypical few-shot learning and radiomics feature fusion can overcome class imbalance while delivering transparent diagnostic heatmaps aligned with radiological hallmarks (such as endosteal scalloping, ring-and-arc chondroid matrix, and permeative osteolysis).

### Requested Data Access
We respectfully request access to a retrospective, de-identified planar radiograph cohort:
- **Chondrosarcoma:** Pre-treatment plain radiographs from **25 to 45 unique patients** (biopsy/resection confirmed).
- **Ewing Sarcoma:** Pre-treatment plain radiographs from **16 to 25 unique patients** (pathology/molecularly confirmed).
- **Modality:** Digital planar radiography (CR/DX) in DICOM format, pre-operative / pre-chemotherapy baseline.
- **Metadata:** De-identified study ID for patient-level grouping, anatomical tumor site, and pathological subtype/grade.

### HIPAA Compliance & Data Use Agreement
- **HIPAA Safe Harbor:** 100% de-identified retrospective data with all direct and indirect identifiers stripped.
- **Data Use Agreement (DUA):** Our university is ready to immediately review and execute MD Anderson's standard non-profit research DUA.
- **Information Security:** Data maintained in secure, encrypted academic computing infrastructure. Zero public dissemination or commercial exploitation.
- **Academic Partnership:** Co-authorship and collaborative review welcomed for participating MD Anderson orthopedic oncology and musculoskeletal radiology faculty.

We would be grateful for guidance on initiating a formal data access agreement through your Technology Transfer or Clinical Research offices.

Sincerely,  
**OsteoXAI Research Consortium**  
Investigator-Initiated Musculoskeletal AI Research  
*Status: Ready for Human Researcher Verification and Dispatch.*
"""

# 4. MSKCC Outreach Email
msk_email = """# Institutional Outreach Draft: Memorial Sloan Kettering Cancer Center
**Institution ID:** `INST_004_MSK`  
**Recipient:** Office of Technology Development / Sarcoma Clinical Research, MSKCC (New York, USA)  
**Primary Email:** `sarcomaresearch@mskcc.org`  
**Secondary Email:** `techdev@mskcc.org`  
**Subject:** Academic Research Collaboration Request: OsteoXAI — Transparent AI in Primary Bone Sarcoma Radiography  
**Status:** `STATUS: USER_MUST_SEND = TRUE` (Manual Researcher Dispatch Required — Automated Sending Prohibited)  

---

Dear MSKCC Sarcoma Service and Technology Development Colleagues,

I am writing to introduce **OsteoXAI**, an academic research project focused on building clinically interpretable artificial intelligence systems for primary bone tumor evaluation on conventional plain radiographs.

Memorial Sloan Kettering Cancer Center has long been a pioneer in pediatric, adolescent, and adult orthopedic sarcoma management, maintaining one of the world's most extensive archives of biopsy-confirmed bone neoplasms.

### Project Focus & Collaboration Opportunity
Class imbalance remains the primary bottleneck for deploying AI in musculoskeletal oncology. Due to the rarity of **Ewing's Sarcoma** in particular, existing models suffer from low specificity and high risk of misdiagnosing infection or benign cysts. We are seeking collaborative access to a de-identified cohort of pre-treatment plain radiographs to evaluate few-shot prototypical classification architectures:
- **Ewing Sarcoma:** Pre-treatment plain radiographs from **20 to 35 unique patients** (biopsy confirmed, *EWSR1* status documented).
- **Chondrosarcoma:** Pre-treatment plain radiographs from **15 to 25 unique patients** (histologically confirmed).
- **Images:** Digital planar radiographs (CR/DX) capturing the initial presentation prior to chemotherapy or surgical resection.
- **Metadata:** De-identified research code for patient-level grouping, anatomical site, and patient age bracket.

### Governance, Privacy & Intellectual Property
- **Regulatory Framework:** Structured for Non-Human Subjects / IRB Exemption for secondary analysis of de-identified archival imaging.
- **DUA / MTA:** Full commitment to execute MSK's standard Institutional Data Transfer Agreement.
- **Data Integrity:** Strict non-redistribution clause; data will not be made public or shared with commercial entities.
- **Scholarly Output:** Co-authorship and scientific collaboration extended to contributing MSK radiology and surgical oncology colleagues.

We would be delighted to submit a detailed research protocol for your review.

Sincerely,  
**OsteoXAI Research Consortium**  
Investigator-Initiated Musculoskeletal AI Research  
*Status: Ready for Human Researcher Verification and Dispatch.*
"""

# 5. TUM Munich Outreach Email
tum_email = """# Institutional Outreach Draft: Technical University of Munich (TUM)
**Institution ID:** `INST_005_TUM`  
**Recipient:** Klinik und Poliklinik für Radiologie / CCCM Sarcoma Center Munich, Klinikum rechts der Isar, TUM (Munich, Germany)  
**Primary Email:** `radiologie@mri.tum.de`  
**Secondary Email:** `sarkomzentrum@mri.tum.de`  
**Subject:** Academic Research Collaboration: OsteoXAI — Multi-Institutional Validation of Explainable Bone Sarcoma AI (von Schacky Cohort Follow-up)  
**Status:** `STATUS: USER_MUST_SEND = TRUE` (Manual Researcher Dispatch Required — Automated Sending Prohibited)  

---

Sehr geehrte Kolleginnen und Kollegen, Dear Radiology Research Group at Klinikum rechts der Isar,

I am contacting your team regarding the **OsteoXAI** academic research project, which investigates explainable deep learning models for the diagnostic stratification of primary bone tumors on conventional plain radiographs.

We have followed with great admiration the seminal work of your department, specifically the landmark publication by **von Schacky et al. (*Radiology* 2021)** detailing deep learning on a multi-center cohort of 1,156 bone tumor radiographs across 13 histological entities.

### Collaboration & Data Sharing Proposal
The von Schacky cohort established an exemplary benchmark for planar radiographic bone tumor modeling. In extending this line of research toward clinical interpretability, our project evaluates whether prototypical few-shot metric learning can stabilize diagnostic feature representations for rare entities:
1. **Target Sub-Cohorts:** We respectfully inquire regarding an academic research collaboration to access the de-identified planar radiographs corresponding to the **Ewing Sarcoma (n=42)** and **Chondrosarcoma (n=68)** subsets documented in your study.
2. **Clinical Focus:** Native pre-treatment planar transmission radiographs (CR/DX) with your validated bounding-box annotations.
3. **Patient-Level Linkage:** De-identified case identifiers ensuring strict patient-level split independence.

### Data Privacy & Regulatory Compliance
- **GDPR & BayKrG:** Full compliance with EU GDPR (Art. 89 scientific research exception) and Bavarian Hospital Law (BayKrG).
- **Inter-University Collaboration Agreement:** We are prepared to enter into a bilateral academic Data Transfer and Scientific Collaboration Agreement with TUM / Klinikum rechts der Isar.
- **Security:** Encrypted, access-controlled institutional servers; no third-party distribution or commercial use.
- **Academic Partnership:** Joint publication, co-authorship, and scientific alignment with your radiology AI research faculty.

We would be thrilled to arrange a brief introductory virtual meeting to discuss potential synergy.

Mit freundlichen Grüßen / Sincerely,  
**OsteoXAI Research Consortium**  
Investigator-Initiated Musculoskeletal AI Research  
*Status: Ready for Human Researcher Verification and Dispatch.*
"""

# 6. Second Xiangya Outreach Email
xiangya_email = """# Institutional Outreach Draft: Second Xiangya Hospital (DeepTIRP Consortium)
**Institution ID:** `INST_006_XIANGYA`  
**Recipient:** Department of Orthopaedics / Musculoskeletal Tumor Center, Second Xiangya Hospital, Central South University (Changsha, China)  
**Primary Email:** `zhaosq2023@csu.edu.cn`  
**Secondary Email:** `orthopaedics_xy2@csu.edu.cn`  
**Subject:** Academic Research Collaboration Request: OsteoXAI & DeepTIRP — Rare-Class Bone Sarcoma Explainability Benchmark  
**Status:** `STATUS: USER_MUST_SEND = TRUE` (Manual Researcher Dispatch Required — Automated Sending Prohibited)  

---

Dear Dr. Zhao, Professor, and DeepTIRP Research Collaborators,

I am writing on behalf of the **OsteoXAI** research initiative, an academic study focused on developing transparent, explainable machine learning architectures for bone tumor identification on conventional radiographs.

We have read with tremendous interest your outstanding contributions developing the **DeepTIRP** multi-center benchmark encompassing 1,992 preoperative bone tumor planar radiographs across 24 diagnostic classes.

### Research Collaboration Inquiry
Your dataset represents one of the largest and most rigorously annotated radiographic collections in orthopedic oncology. We are investigating whether prototypical few-shot embedding heads and radiomics fusion can achieve enhanced interpretability on rare histological classes.

We respectfully request academic collaboration to access a de-identified subset of DeepTIRP radiographs:
- **Ewing Sarcoma:** De-identified radiographs from **20 to 25 unique patients** (biopsy confirmed).
- **Chondrosarcoma:** De-identified radiographs from **25 to 30 unique patients** (histologically confirmed).
- **Format:** Digital planar radiographs with your clinical bounding-box coordinates and histological ground-truth labels.
- **Patient Linkage:** Anonymized patient ID to prevent multi-view data leakage across splits.

### Governance & Ethics
- Full compliance with Chinese Personal Information Protection Law (PIPL) and international academic data ethics.
- Data dedicated strictly to non-commercial academic research on explainable AI.
- Full citation, formal attribution, and collaborative co-authorship extended in all resultant peer-reviewed publications.

We would welcome the opportunity to discuss an academic data-sharing partnership.

Sincerely,  
**OsteoXAI Research Consortium**  
Investigator-Initiated Musculoskeletal AI Research  
*Status: Ready for Human Researcher Verification and Dispatch.*
"""

# 7. NCI COG TCIA Application Inquiry
nci_email = """# Institutional Access Application: NCI TCIA / Children's Oncology Group (COG)
**Institution ID:** `INST_007_NCI_TCIA`  
**Recipient:** TCIA Data Access Committee & NCI NCTN Data Archive  
**Primary Email:** `help@cancerimagingarchive.net`  
**Secondary Email:** `nctndataarchive@nih.gov`  
**Subject:** NCTN Data Archive Application: Baseline Diagnostic Plain Radiographs from COG Ewing Sarcoma Trials (AEWS0031 & AEWS1031)  
**Status:** `STATUS: USER_MUST_SEND = TRUE` (Manual Researcher Dispatch Required — Automated Sending Prohibited)  

---

Dear TCIA and NCTN Data Archive Committee,

We are submitting an academic data access inquiry regarding baseline imaging cohorts from Children's Oncology Group (COG) clinical trials hosted on The Cancer Imaging Archive (TCIA) and NCTN Data Archive, specifically **AEWS0031** (NCT00006734) and **AEWS1031** (NCT01231906).

### Project Title & Scope
**Project:** OsteoXAI — Interpretable AI for Primary Bone Sarcomas  
**Scope:** Investigation of prototypical few-shot deep learning to differentiate Ewing sarcoma from osteosarcoma and benign mimics using baseline plain radiographs.

### Requested Cohort
- **Trials:** COG AEWS0031 and AEWS1031 (Ewing Sarcoma).
- **Modality:** CR / DX planar transmission radiographs acquired during pre-treatment diagnostic staging.
- **Volume:** De-identified radiographs from **25 to 40 unique patients** with central pathology confirmation.
- **Metadata:** NCTN anonymized subject ID, anatomical tumor site, and trial arm.

### Compliance & Governance
- All research conducted under standard TCIA Restricted Data Use Agreement.
- Institutional Official (IO) signature and institutional IRB exemption determination prepared.
- Dedicated non-profit academic computing environment with multi-factor authentication and encrypted storage. Zero redistribution.

Please advise on required application forms and submission timelines.

Sincerely,  
**OsteoXAI Research Consortium**  
Investigator-Initiated Musculoskeletal AI Research  
*Status: Ready for Human Researcher Verification and Dispatch.*
"""

# 8. Figshare Bone-CNN Accession Inquiry
figshare_email = """# Data Accession Inquiry: Bone-CNN Curated Benchmark (Figshare/Zenodo)
**Institution ID:** `INST_008_FIGSHARE_BONE_CNN`  
**Recipient:** Corresponding Author / Repository Custodian, Bone-CNN Multicenter Collaborative Study  
**Primary Email:** `huxiaoming_rad@163.com`  
**Secondary Email:** `support@figshare.com`  
**Subject:** Academic Research Inquiry: Accession & Patient-Level Deduplication of Bone-CNN Radiograph Benchmark (Figshare DOI: 10.6084/m9.figshare.25148336)  
**Status:** `STATUS: USER_MUST_SEND = TRUE` (Manual Researcher Dispatch Required — Automated Sending Prohibited)  

---

Dear Dr. Hu and Figshare Repository Custodians,

I am writing regarding your curated **884-image Bone-CNN dataset** deposited on Figshare (DOI: `10.6084/m9.figshare.25148336`) accompanying your published bone tumor deep learning benchmark.

### Academic Purpose
Our research initiative, **OsteoXAI**, is evaluating explainable deep learning methods for primary bone malignancies. We are seeking to incorporate verified, biopsy-confirmed planar radiographs of **Ewing's Sarcoma** and **Chondrosarcoma** from your cohort to address rare-class representation.

### Clarification & Access Request
Under your CC-BY 4.0 academic open license, we request clarification on:
1. Exact patient-level mapping to ensure multiple views from the same patient are deduplicated and mapped to a single unique patient identifier.
2. Confirmation of biopsy/histopathology gold-standard ground truth for the Ewing and Chondrosarcoma subsets.
3. Verification that all images represent native pre-treatment radiographs without surgical hardware.

We look forward to citing your foundational work and properly attributing your dataset in our publications.

Sincerely,  
**OsteoXAI Research Consortium**  
Investigator-Initiated Musculoskeletal AI Research  
*Status: Ready for Human Researcher Verification and Dispatch.*
"""

emails = [
    ("01_RIZZOLI_OUTREACH_EMAIL.md", rizzoli_email),
    ("02_RNOH_OUTREACH_EMAIL.md", rnoh_email),
    ("03_MD_ANDERSON_OUTREACH_EMAIL.md", mda_email),
    ("04_MSKCC_OUTREACH_EMAIL.md", msk_email),
    ("05_TUM_MUNICH_OUTREACH_EMAIL.md", tum_email),
    ("06_XIANGYA_OUTREACH_EMAIL.md", xiangya_email),
    ("07_NCI_COG_TCIA_INQUIRY.md", nci_email),
    ("08_BONE_CNN_CORRESPONDING_AUTHOR_INQUIRY.md", figshare_email)
]

for fname, content in emails:
    p = os.path.join(outreach_dir, fname)
    with open(p, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Created outreach draft: {fname}")
