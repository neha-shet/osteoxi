import json
import pandas as pd

with open('outputs/rare_class_expansion/phase42_medpix/metadata/Case_topic.json', 'r', encoding='utf-8') as f:
    topics = json.load(f)

with open('outputs/rare_class_expansion/phase42_medpix/metadata/Descriptions.json', 'r', encoding='utf-8') as f:
    descriptions_list = json.load(f)

img_overview = pd.read_csv('outputs/rare_class_expansion/phase42_medpix/metadata/images_overview.csv')
topic_by_uid = {t['U_id']: t for t in topics}
desc_by_img = {d['image']: d for d in descriptions_list}

def analyze_cohort(uids, category):
    results = []
    for uid in uids:
        t = topic_by_uid.get(uid, {})
        case = t.get('Case', {})
        imgs = img_overview[img_overview['U_id'] == uid]
        
        case_title = case.get('Title', 'N/A')
        case_diag = case.get('Case Diagnosis', 'N/A')
        diag_by = case.get('Diagnosis By', 'N/A')
        history = case.get('History', 'N/A')
        
        for _, row in imgs.iterrows():
            img_id = row['ID_Image']
            d_info = desc_by_img.get(img_id, {})
            desc = d_info.get('Description', {})
            modality = desc.get('Modality', 'Unknown')
            plane = desc.get('Plane', 'Unknown')
            loc = d_info.get('Location', 'Unknown')
            img_url = row['Img_Large']
            caption = desc.get('Caption', '')
            
            results.append({
                'case_id': uid,
                'image_id': img_id,
                'category': category,
                'title': case_title,
                'diagnosis': case_diag,
                'diagnosis_by': diag_by,
                'modality': modality,
                'plane': plane,
                'location': loc,
                'url': img_url,
                'caption': caption[:120]
            })
    return pd.DataFrame(results)

ew_uids = ['MPX1108', 'MPX1201', 'MPX1243', 'MPX1285', 'MPX2078', 'MPX2073', 'MPX2064', 'MPX2463', 'MPX2372']
cs_uids = ['MPX1214', 'MPX1496', 'MPX1980', 'MPX2158', 'MPX2314', 'MPX2455', 'MPX1022', 'MPX1251', 'MPX1319', 'MPX1709', 'MPX2084', 'MPX2128', 'MPX2456']

df_ew = analyze_cohort(ew_uids, 'Ewing Sarcoma')
df_cs = analyze_cohort(cs_uids, 'Chondrosarcoma')

print("=== EWING SARCOMA CANDIDATES ===")
for idx, r in df_ew.iterrows():
    print(f"Case: {r['case_id']} | Img: {r['image_id']} | Diag: '{r['diagnosis']}' | Title: '{r['title']}' | Modality: '{r['modality']}' | Plane: '{r['plane']}' | Loc: '{r['location']}'")

print("\n=== CHONDROSARCOMA CANDIDATES ===")
for idx, r in df_cs.iterrows():
    print(f"Case: {r['case_id']} | Img: {r['image_id']} | Diag: '{r['diagnosis']}' | Title: '{r['title']}' | Modality: '{r['modality']}' | Plane: '{r['plane']}' | Loc: '{r['location']}'")
