# INCOMING DATA DROP ZONE: MD_ANDERSON
## OsteoXAI Rare-Class Acquisition Pipeline

### CRITICAL DATA GOVERNANCE RULE:
> [!CAUTION]
> **DO NOT place identifiable patient information here.**  
> **Only fully anonymized, de-identified research data is permitted.**  
> Any file containing Protected Health Information (PHI) such as patient names, medical record numbers, dates of birth, social security numbers, or accession numbers must NOT be placed in this directory.

---

### Ingestion Instructions:
1. Place de-identified plain radiographs (.dcm, .png, .tif, or .jpg) received from MD_ANDERSON into this directory.
2. Place the accompanying clinical mapping table (CSV or Excel) containing anonymized subject IDs, histopathological diagnoses, and anatomical sites here.
3. Run the automated intake verification tool:
   `python outputs/rare_class_expansion/phase44_dispatch/tools/verify_incoming_case.py --source md_anderson`
4. Review the verification report before any case can be staged for admission.
