# OsteoXAI Rare-Class Future Ingestion Specification
**Document Identifier:** `OSTEOXAI-SPEC-INGEST-001`  
**Scope:** Strict sequential intake, verification, deduplication, and admission protocol for external data received under Route A (BTXRD author key) or Route B (Munich/Freiburg DTA).  
**Enforcement:** Mandatory automated checks; zero manual bypass; zero unverified admissions.

---

## 1. End-to-End Ingestion Workflow Pipeline

```text
               Received External Dataset Archive
                               ↓
                 Preserve Original Raw Archive
            (data/external/<dataset_name>/original/)
                               ↓
                        Isolated Staging
           (data/external/<dataset_name>/extracted/)
                               ↓
                Cryptographic SHA-256 Hashing
            (Generate complete file hash register)
                               ↓
                     Metadata Inspection
         (Verify headers, DICOM tags, tabular schema)
                               ↓
                    Patient / Case Grouping
          (Link multi-view projections to patient ID)
                               ↓
                    BTXRD Overlap Detection
      (Cross-reference exact SHA-256 and perceptual pHash)
                               ↓
               Cross-Dataset Duplicate Detection
       (Compare against PMC verified cohort & MedPix cases)
                               ↓
                      Label Verification
           (Histopathologic biopsy/resection confirmation)
                               ↓
                     License Verification
         (Confirm academic ML training / non-commercial DTA)
                               ↓
                      Quality Filtering
       (Aspect ratio check, artifact detection, no hardware)
                               ↓
                    Independent Manual Review
              (Radiological review of candidate cases)
                               ↓
                     Approved Candidate Pool
                               ↓
             STOP — WAIT FOR EXPLICIT USER APPROVAL
                               ↓
                    Training / Split Admission
     (Strict patient-level stratified assignment to train/val)
```

---

## 2. Target Taxonomy & Mapping Rules

The target taxonomy of OsteoXAI remains permanently frozen:
```text
NORMAL
BENIGN
OSTEOSARCOMA
EWING
CHONDROSARCOMA
```

### Strict Mapping Specification:
```text
Source Diagnosis → Normalized Pathology → Target Class → Diagnostic Confidence → Admission Action
```

| Source Diagnosis | Normalized Diagnosis | Target OsteoXAI Class | Diagnostic Confidence | Admission Action |
| :--- | :--- | :--- | :---: | :--- |
| `Ewing Sarcoma` / `Ewing's Sarcoma` / `EWS` | Ewing Sarcoma | `EWING` | **HIGH** | Admit to candidate pool if biopsy-confirmed |
| `Chondrosarcoma` (Conventional, Clear Cell, Secondary) | Chondrosarcoma | `CHONDROSARCOMA` | **HIGH** | Admit to candidate pool if biopsy-confirmed |
| `Dedifferentiated Chondrosarcoma` | Chondrosarcoma (Dedifferentiated) | `CHONDROSARCOMA` | **HIGH** | Admit to candidate pool if biopsy-confirmed |
| `Osteosarcoma` (Conventional, Telangiectatic, Small Cell) | Osteosarcoma | `OSTEOSARCOMA` | **HIGH** | Divert to Osteosarcoma pool (NOT rare-class) |
| `Osteochondroma` / `Enchondroma` / `NOF` | Benign Bone Tumor | `BENIGN` | **HIGH** | Divert to Benign pool |
| `Normal Bone` / `Unremarkable Radiograph` | Normal Bone | `NORMAL` | **HIGH** | Divert to Normal pool |

---

## 3. Absolute Prohibition Against Generic / Ambiguous Labels

Under no circumstances may a generic, non-specific, or unconfirmed label be mapped to a subtype:

| Prohibited Mapping | Severity | Clinical / Algorithmic Justification |
| :--- | :---: | :--- |
| `sarcoma` → `EWING` | **FATAL** | Sarcoma encompasses >70 distinct bone and soft-tissue malignancies; mapping blindly introduces fatal diagnostic noise. |
| `malignant` → `EWING` | **FATAL** | Malignant includes metastatic disease, myeloma, and osteosarcoma. |
| `bone cancer` → `EWING` | **FATAL** | Non-specific colloquial terminology with zero histopathological validity. |
| `bone tumor` → `CHONDROSARCOMA` | **FATAL** | Tumors may be benign (80% prevalence in general population). |
| `other mt` → `EWING` or `CHONDROSARCOMA` | **FATAL** | In BTXRD, `other mt` pools Ewing, Chondro, Fibro, Chordoma, and UPS; cannot be mapped without author-provided key. |
| `other bt` → `BENIGN` | **HIGH RISK** | Requires verification that non-neoplastic pseudotumors or borderline lesions are excluded. |

---

## 4. Patient-Level Separation & Split Leakage Safeguard

1. **Patient Identifier Enforcement:**
   Every admitted case must possess a verifiable `patient_or_case_identifier_hash`. If a patient has multiple radiographs (e.g. AP and lateral projections, or baseline and follow-up), all images from that patient **MUST be bound to the same split**.
2. **Zero Split Crossing:**
   Under no circumstances may a patient appear in both `train` and `val`, or in `test`.
3. **Locked Test Set Invariance:**
   The locked test set (`outputs/splits/test_split_LOCKED.csv`) is permanently sealed. Admitted external cases will be partitioned strictly between `train` and `val` (or placed in an independent secondary external test set).

---

## 5. Gate Verification Requirement ($\ge 50$ Unique Patients)

Admitted cases will only trigger rare-class model retraining when the verified unique patient counts satisfy:
- **Ewing Sarcoma:** $\ge 50$ unique histopathologically confirmed patients.
- **Chondrosarcoma:** $\ge 50$ unique histopathologically confirmed patients.

Until both thresholds are concurrently satisfied and verified by an automated integrity audit, the production models and weights remain permanently frozen.
