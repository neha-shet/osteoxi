# MEDPIX CLINICAL TEACHING CASE ACQUISITION PROTOCOL
## NLM MedPix & Open-i Pre-Treatment Plain Radiograph Ingestion

**TARGET:** 8 Verified Ewing Sarcoma Patients / 6 Verified Chondrosarcoma Patients  
**STATUS:** `USER_VERIFIED_ACTION_REQUIRED` (Manual download and intake validation)  

---

### 1. SEARCH & EXTRACTION PROCEDURE
1. Open web browser to `https://medpix.nlm.nih.gov/`.
2. **Ewing Sarcoma Cases:**
   - Search Query: `Ewing sarcoma`
   - Filter Modality: `Radiography` (or `X-ray`)
   - Filter Anatomy: `Extremities`, `Pelvis`, `Spine`, `Ribs`
   - Clinical Verification: Confirm pre-chemotherapy diagnostic radiograph with histopathology/biopsy confirmation stated in case narrative.
   - Record MedPix Case ID (e.g. `COW-XXXX` or case numerical ID).
3. **Chondrosarcoma Cases:**
   - Search Query: `Chondrosarcoma`
   - Filter Modality: `Radiography`
   - Clinical Verification: Confirm biopsy/resection confirmed chondrosarcoma (Grade 1, 2, 3, or Dedifferentiated/Mesenchymal).
   - Record MedPix Case ID.

### 2. INTAKE DIRECTORY & VALIDATION
- Save downloaded high-resolution images to:
  `outputs/rare_class_expansion/incoming/`
- Naming format:
  `MEDPIX_EW_<CASE_ID>_<ANATOMY>_<VIEW>.png`
  `MEDPIX_CS_<CASE_ID>_<ANATOMY>_<VIEW>.png`
- Execute automated intake validator:
  ```powershell
  python scripts/rare_class_intake_validator.py
  ```
- Upon validation pass, cases will move to `outputs/rare_class_expansion/admitted/` and be appended to `CANDIDATE_DATASET_REGISTER.csv`.
