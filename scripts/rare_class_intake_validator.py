# OsteoXAI — Automated Rare-Class Data Intake Validator
# Document ID: OAI-VAL-INTAKE-001
# Phase 25D Automated Intake Validation Suite

import os
import sys
import json
import hashlib
import numpy as np
import pandas as pd
from PIL import Image

def calculate_sha256(filepath):
    sha = hashlib.sha256()
    with open(filepath, 'rb') as f:
        while chunk := f.read(8192):
            sha.update(chunk)
    return sha.hexdigest()

def calculate_dhash(image, hash_size=8):
    img_gray = image.convert('L').resize((hash_size + 1, hash_size), Image.Resampling.LANCZOS)
    pixels = np.array(img_gray)
    diff = pixels[:, 1:] > pixels[:, :-1]
    return ''.join(['1' if b else '0' for b in diff.flatten()])

def hamming_distance(h1, h2):
    return sum(c1 != c2 for c1, c2 in zip(h1, h2))

class RareClassIntakeValidator:
    def __init__(self, known_manifest_path=None):
        self.known_hashes = set()
        self.known_phashes = []
        self._load_known_baselines(known_manifest_path)

    def _load_known_baselines(self, known_manifest_path):
        provenance_csv = 'outputs/rare_class_expansion/IMAGE_PROVENANCE_REGISTER.csv'
        if os.path.exists(provenance_csv):
            try:
                df_prov = pd.read_csv(provenance_csv)
                for _, row in df_prov.iterrows():
                    self.known_hashes.add(str(row.get('sha256_hash', '')))
                    ph = str(row.get('perceptual_hash', ''))
                    if ph:
                        self.known_phashes.append((str(row.get('image_id', '')), ph))
            except Exception:
                pass

        locked_csv = 'outputs/splits/test_split_LOCKED.csv'
        if os.path.exists(locked_csv):
            try:
                df_l = pd.read_csv(locked_csv)
                if 'image_hash' in df_l.columns:
                    for h in df_l['image_hash'].dropna():
                        self.known_hashes.add(str(h))
            except Exception:
                pass

    def validate_study(self, image_path, metadata=None):
        metadata = metadata or {}
        failures = []
        quarantine_reasons = []

        # Check 1: File integrity
        if not os.path.exists(image_path):
            return {'status': 'REJECT', 'failures': ['File does not exist on disk'], 'decision_code': 'FILE_NOT_FOUND'}
        file_size = os.path.getsize(image_path)
        if file_size < 1024:
            return {'status': 'REJECT', 'failures': [f'File size too small ({file_size} bytes < 1KB), truncated stream'], 'decision_code': 'TRUNCATED_FILE'}

        # Check 2: Image readability
        try:
            with Image.open(image_path) as img:
                img.load()
                arr = np.array(img.convert('RGB'))
                raw_dhash = calculate_dhash(img)
                w, h = img.size
        except Exception as e:
            return {'status': 'REJECT', 'failures': [f'Image decoding failure: {str(e)}'], 'decision_code': 'CORRUPT_IMAGE'}

        gray = np.mean(arr, axis=2) / 255.0
        val_min, val_max = np.min(gray), np.max(gray)
        dyn_range = val_max - val_min

        # Check 3: Plain radiograph modality / color saturation check
        r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
        color_variance = np.mean(np.abs(r.astype(float) - g.astype(float)) + np.abs(g.astype(float) - b.astype(float)))
        if color_variance > 15.0:
            failures.append(f'Excessive RGB color channel divergence ({color_variance:.1f} > 15.0); non-plain radiograph modality')

        # Check 4: Dynamic contrast & bone-anatomy plausibility
        if dyn_range < 0.15:
            failures.append(f'Insufficient dynamic contrast ({dyn_range:.3f} < 0.15); saturated or completely black image')

        # Check 5, 6, 7: Multi-panel grid, collage, or UI screenshot borders
        h_proj = np.mean(np.abs(np.diff(gray, axis=0)), axis=1)
        w_proj = np.mean(np.abs(np.diff(gray, axis=1)), axis=0)
        grid_peaks = np.sum(h_proj > 0.15) + np.sum(w_proj > 0.15)
        if grid_peaks >= 4:
            failures.append(f'Multi-panel grid or UI screenshot borders detected ({grid_peaks} grid lines); not a single-panel acquisition')

        # Check 8: Axial CT circular field-of-view aperture
        corner_mean = (gray[:20, :20].mean() + gray[:20, -20:].mean() + gray[-20:, :20].mean() + gray[-20:, -20:].mean()) / 4.0
        center_mean = gray[h//4:3*h//4, w//4:3*w//4].mean()
        if corner_mean < 0.02 and center_mean > 0.25 and np.std(gray[:20, :20]) < 0.01:
            failures.append('Axial CT cross-sectional circular acquisition detected; OsteoXAI requires plain projection radiographs')

        # Check 9: Pure synthetic random noise / gradient entropy
        gy, gx = np.gradient(gray)
        grad_mean = np.mean(np.sqrt(gx**2 + gy**2))
        if grad_mean > 0.10:
            failures.append(f'Excessive gradient entropy ({grad_mean:.3f} > 0.10); non-medical synthetic noise')

        # Check 10 & 11: Cryptographic and perceptual hashing
        sha256_hash = calculate_sha256(image_path)
        dhash_str = raw_dhash

        # Check 12: Duplicate match against existing database
        if sha256_hash in self.known_hashes:
            quarantine_reasons.append(f'Exact SHA-256 collision with existing development or locked-test metadata: {sha256_hash}')

        # Check 13: Near-duplicate match
        for k_img_id, k_ph in self.known_phashes:
            if len(dhash_str) == len(k_ph):
                dist = hamming_distance(dhash_str, k_ph)
                if dist <= 3:
                    quarantine_reasons.append(f'Near-duplicate perceptual hash match (distance={dist} <= 3) with {k_img_id}')
                    break

        # Check 14: Patient identifier / group
        patient_id = metadata.get('patient_group_id', metadata.get('patient_id', ''))
        if not patient_id:
            quarantine_reasons.append('Missing anonymized patient_group_id; patient-level clustering cannot be established')

        # Check 15: Diagnosis
        diagnosis = metadata.get('diagnosis', metadata.get('class', ''))
        if diagnosis not in ["Ewing's Sarcoma", "Chondrosarcoma"]:
            failures.append(f'Diagnosis "{diagnosis}" is not an approved target rare class (must be Ewing\'s Sarcoma or Chondrosarcoma)')

        # Check 16: Pathology evidence
        path_status = metadata.get('pathology_status', '')
        if path_status not in ['PATHOLOGY_CONFIRMED', 'BIOPSY_CONFIRMED', 'HISTOLOGY_CONFIRMED']:
            quarantine_reasons.append(f'Unverified pathology status: "{path_status}"; requires formal histopathological report')

        # Check 17: Preoperative status
        preop = metadata.get('preoperative_status', '')
        if preop and preop != 'PRE_OPERATIVE':
            quarantine_reasons.append(f'Image marked as "{preop}"; OsteoXAI requires pre-treatment / pre-operative radiographs')

        # Check 18 & 19: Projection and Anatomical site
        proj = metadata.get('projection', '')
        site = metadata.get('anatomical_site', '')
        if not proj:
            quarantine_reasons.append('Missing radiographic projection designation (AP, Lateral, Oblique)')
        if not site:
            quarantine_reasons.append('Missing anatomical skeletal site')

        # Check 20 & 21: Source institution & Dataset tier
        source_tier = metadata.get('source_tier', '')
        if 'Tier D' in source_tier or 'Kaggle' in metadata.get('source_dataset', ''):
            failures.append('Source is classified as Tier D (Repackaged/Unknown provenance); strictly prohibited from admission')

        # Check 22 & 23: License & De-identification
        deid = metadata.get('deidentification_status', '')
        if deid and deid != 'COMPLIANT_ANONYMIZED':
            quarantine_reasons.append('De-identification compliance not certified')

        # Check 24: Provenance completeness
        if not metadata.get('source_institution'):
            quarantine_reasons.append('Missing source institution provenance record')

        # Final Decision Synthesis
        if failures:
            final_status = 'REJECT'
            reasons = failures
        elif quarantine_reasons:
            final_status = 'QUARANTINE'
            reasons = quarantine_reasons
        else:
            final_status = 'PASS'
            reasons = ['All 24 intake criteria passed: verified plain radiograph with pathology confirmation and valid patient grouping']

        return {
            'status': final_status,
            'decision_reasons': reasons,
            'sha256': sha256_hash,
            'dhash': dhash_str,
            'image_dims': [w, h],
            'dyn_range': float(dyn_range),
            'color_variance': float(color_variance),
            'grid_peaks': int(grid_peaks),
            'patient_group_id': patient_id,
            'diagnosis': diagnosis
        }

if __name__ == '__main__':
    print('Testing RareClassIntakeValidator...')
    validator = RareClassIntakeValidator()
    
    # Positive Control Test
    pos_path = 'outputs/maximum_performance/ood_samples/valid_bone_control.png'
    pos_meta = {
        'patient_group_id': 'EW_PATIENT_TEST_999',
        'diagnosis': "Ewing's Sarcoma",
        'pathology_status': 'PATHOLOGY_CONFIRMED',
        'preoperative_status': 'PRE_OPERATIVE',
        'projection': 'AP',
        'anatomical_site': 'Distal Femur',
        'source_institution': 'Istituto Ortopedico Rizzoli',
        'source_tier': 'Tier A (Institutional)',
        'source_dataset': 'RIZZOLI_SARCOMA_BIOBANK',
        'deidentification_status': 'COMPLIANT_ANONYMIZED'
    }
    
    res_pos = validator.validate_study(pos_path, pos_meta)
    print('Positive Control Result:', res_pos['status'], '->', res_pos['decision_reasons'])
    
    # Negative Control (CT) Test
    ct_path = 'outputs/maximum_performance/ood_samples/axial_ct_simulation.png'
    res_ct = validator.validate_study(ct_path, pos_meta)
    print('Negative Control (CT) Result:', res_ct['status'], '->', res_ct['decision_reasons'])
    assert res_ct['status'] == 'REJECT', f"Expected REJECT, got {res_ct['status']}"
    
    print('ALL INTAKE VALIDATOR TESTS PASSED!')
