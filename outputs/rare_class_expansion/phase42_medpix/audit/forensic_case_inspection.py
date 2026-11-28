import json
import pandas as pd

with open('outputs/rare_class_expansion/phase42_medpix/metadata/Case_topic.json', 'r', encoding='utf-8') as f:
    topics = json.load(f)

with open('outputs/rare_class_expansion/phase42_medpix/metadata/Descriptions.json', 'r', encoding='utf-8') as f:
    descriptions_list = json.load(f)

img_overview = pd.read_csv('outputs/rare_class_expansion/phase42_medpix/metadata/images_overview.csv')

topic_by_uid = {t['U_id']: t for t in topics}
desc_by_img = {d['image']: d for d in descriptions_list}

def inspect_cases(uids, label):
    print(f"\n=======================================================")
    print(f"       INSPECTING {label.upper()} CASES (N={len(uids)})")
    print(f"=======================================================")
    for uid in uids:
        t = topic_by_uid.get(uid, {})
        case = t.get('Case', {})
        topic = t.get('Topic', {})
        imgs = img_overview[img_overview['U_id'] == uid]
        
        print(f"\n-------------------------------------------------------")
        print(f"CASE UID: {uid}")
        print(f"Title: {case.get('Title')}")
        print(f"Case Diagnosis: {case.get('Case Diagnosis')}")
        print(f"Diagnosis By: {case.get('Diagnosis By')}")
        print(f"Topic Title: {topic.get('Title')}")
        print(f"History: {case.get('History')}")
        print(f"Findings: {case.get('Findings')}")
        print(f"Differential Diagnosis: {case.get('Differential Diagnosis')}")
        print(f"Total images for this case: {len(imgs)}")
        
        for _, row in imgs.iterrows():
            img_id = row['ID_Image']
            d_info = desc_by_img.get(img_id, {})
            desc = d_info.get('Description', {})
            print(f"  >>> IMAGE ID: {img_id}")
            print(f"      Modality: {desc.get('Modality')} | Plane: {desc.get('Plane')} | Type: {d_info.get('Type')}")
            print(f"      Age: {desc.get('Age')} | Sex: {desc.get('Sex')} | Location: {d_info.get('Location')}")
            print(f"      URL: {row['Img_Large']}")
            print(f"      Caption: {desc.get('Caption')}")

ew_uids = ['MPX1108', 'MPX1201', 'MPX1243', 'MPX1285', 'MPX2078', 'MPX2073', 'MPX2064', 'MPX2463', 'MPX2372']
inspect_cases(ew_uids, "Ewing Sarcoma")

cs_uids = ['MPX1214', 'MPX1496', 'MPX1980', 'MPX2158', 'MPX2314', 'MPX2455', 'MPX1022', 'MPX1251', 'MPX1319', 'MPX1709', 'MPX2084', 'MPX2128', 'MPX2456']
inspect_cases(cs_uids, "Chondrosarcoma")
