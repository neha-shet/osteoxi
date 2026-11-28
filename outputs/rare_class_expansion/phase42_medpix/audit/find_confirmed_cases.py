import json

with open('outputs/rare_class_expansion/phase42_medpix/metadata/Case_topic.json', 'r', encoding='utf-8') as f:
    topics = json.load(f)

matched_cases = []
for idx, t in enumerate(topics):
    case = t.get('Case', {})
    diag = case.get('Case Diagnosis', '')
    title = case.get('Title', '')
    topic_title = t.get('Topic', {}).get('Title', '')
    full_diag = f"{diag} {title} {topic_title}".lower()
    if 'ewing' in full_diag or 'chondrosarcoma' in full_diag:
        matched_cases.append({
            'idx': idx,
            'u_id': t.get('U_id'),
            'title': title,
            'case_diagnosis': diag,
            'topic_title': topic_title,
            'diagnosis_by': case.get('Diagnosis By', ''),
            'history': case.get('History', ''),
            'findings': case.get('Findings', ''),
            'tac_images': t.get('TAC', []),
            'mri_images': t.get('MRI', [])
        })

print(f"Total confirmed Ewing / Chondrosarcoma cases: {len(matched_cases)}")
for c in matched_cases:
    print(f"U_id: {c['u_id']} | Title: {c['title']} | Diagnosis: {c['case_diagnosis']} | DiagBy: {c['diagnosis_by']}")
    print(f"  Images (TAC): {c['tac_images']}")
    print(f"  Images (MRI): {c['mri_images']}")
    print(f"  History: {c['history'][:100]}")
    print("---")
