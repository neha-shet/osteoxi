# RESPONSE INTAKE PROTOCOL: THE UNIVERSITY OF TEXAS MD ANDERSON CANCER CENTER (HOUSTON, TX, USA)
## Operational Steps Upon Receiving Institutional Response

**Source:** The University of Texas MD Anderson Cancer Center (Houston, TX, USA)  
**Contact:** Sarcoma Research Office (sarcoma-research@mdanderson.org) & Technology Transfer (transferoffice@mdanderson.org)  
**Status:** INTAKE READY  

---

### INTAKE WORKFLOW WHEN A RESPONSE IS RECEIVED

#### Scenario A: Positive Response / Data Transfer Authorized
1. **Log Receipt:** Immediately update `outputs/rare_class_expansion/phase44_dispatch/RESPONSE_INTAKE_REGISTER.csv`:
   - `response_type` = `RESPONSE_RECEIVED`
   - `access_granted` = `ACCESS_GRANTED`
   - `date_received` = Current date
2. **Execute Legal Governance:** If an MTA or DUA is required, forward the agreement to the institution's legal / technology transfer office for bilateral signature.
3. **Stage Incoming Data:**
   - Place all received image files into `outputs/rare_class_expansion/phase44_dispatch/incoming/md_anderson/`.
   - Place the clinical metadata mapping table into the same directory.
   - **Crucial:** Confirm that NO patient identifiers (names, MRNs, dates of birth) exist in file names or DICOM headers.
4. **Execute Verification Tool:**
   Run:
   `python outputs/rare_class_expansion/phase44_dispatch/tools/verify_incoming_case.py --source md_anderson`
5. **Deduplication Audit:**
   Run:
   `python outputs/rare_class_expansion/phase44_dispatch/tools/deduplicate_incoming_cases.py --source md_anderson`

#### Scenario B: Request Clarifications or Questions
1. Update `RESPONSE_INTAKE_REGISTER.csv` with `response_type` = `CLARIFICATION_REQUESTED` and `access_granted` = `ACCESS_PENDING`.
2. Prepare a tailored academic clarification response focusing strictly on non-commercial AI explainability methodology.

#### Scenario C: Request Denied
1. Update `RESPONSE_INTAKE_REGISTER.csv` with `access_granted` = `ACCESS_DENIED`.
2. Record specific reason in `notes` (e.g., institutional privacy restrictions, lack of digitized radiographs).
3. Do not re-solicit. Focus efforts on surviving parallel pathways.
