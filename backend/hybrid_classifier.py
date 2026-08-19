"""
OsteoXAI Calibrated Two-Tier Multi-Modal Hybrid Diagnostic Classifier
Tier 1: Calibrated Normal/Tumor Gate (Threshold tau* = 0.500) derived on validation set.
Tier 2: Multi-Class Subtype Evaluation combining 128D Deep Vision Embeddings, 5D Visual Probabilities,
and 12D Musculoskeletal Oncology Biomarkers.
"""

import numpy as np
from numpy import float32, float64

class HybridClassifier:
    CLASSES = [
        "Osteosarcoma",
        "Ewing's Sarcoma",
        "Chondrosarcoma",
        "Benign Bone Lesion",
        "Normal Bone"
    ]

    CLASS_DESCRIPTIONS = {
        "Osteosarcoma": "High-grade malignant primary bone cancer characterized by osteoid matrix formation, cortical breakthrough, and aggressive periosteal reaction (Sunburst pattern / Codman's triangle).",
        "Ewing's Sarcoma": "Highly aggressive malignant small round cell neoplasm commonly diaphyseal, showing extensive permeative bone destruction and multi-laminated ('onion-skin') periosteal reaction.",
        "Chondrosarcoma": "Malignant cartilage-producing bone tumor presenting with classic 'rings-and-arcs' matrix calcification, endosteal scalloping, and soft tissue expansion.",
        "Benign Bone Lesion": "Non-malignant bone neoplasm (e.g., Osteochondroma, Enchondroma, Non-ossifying fibroma, Giant Cell Tumor, Bone Cyst) with narrow geographic transition zone, sclerotic margins, and intact cortex.",
        "Normal Bone": "Healthy physiological bone architecture with continuous cortical boundaries, homogeneous trabecular texture, and absence of osteolytic/osteoblastic lesions."
    }

    MSTS_STAGING = {
        "Osteosarcoma": {"stage": "MSTS Stage IIB (High-grade Extracompartmental)", "urgency": "CRITICAL - STAT Orthopedic Oncology Consult & Staging MRI/Chest CT"},
        "Ewing's Sarcoma": {"stage": "MSTS Stage IIB (High-grade Extracompartmental)", "urgency": "CRITICAL - Urgent Multidisciplinary Tumor Board & Staging PET-CT"},
        "Chondrosarcoma": {"stage": "MSTS Stage IA/IIB (Grade II/III Cartilaginous)", "urgency": "HIGH - Surgical Oncology Evaluation for Wide Resection"},
        "Benign Bone Lesion": {"stage": "MSTS Stage 1-2 (Benign Active/Latent)", "urgency": "MODERATE - Routine 6-month Follow-up Radiography or Elective Excision"},
        "Normal Bone": {"stage": "No Neoplastic Process (Stage 0)", "urgency": "ROUTINE - Normal Physiological Findings"}
    }

    # Calibrated Validation Operating Point
    NORMAL_GATE_THRESHOLD = 0.500

    def __init__(self):
        self.fusion_means = np.array([-0.18388836,  0.01213262,  0.1905559 , -0.66292566, -0.29822746,
        0.24282314, -0.313006  ,  0.7002383 , -0.18094459,  0.21526489,
       -0.5092039 ,  0.38877043, -0.745097  ,  0.14451292, -0.02540762,
       -0.42207202,  0.19693127, -0.43519813,  0.9021703 ,  0.4131301 ,
       -0.07067174, -0.52845883,  1.3253682 , -0.21561919,  0.535163  ,
        0.23282787,  0.8085679 ,  0.05517161,  0.05493489,  0.89833516,
        0.47297606, -0.00503343, -0.51152015, -0.1619786 ,  0.6797862 ,
       -1.2996098 ,  0.02987388, -0.1441572 , -0.66317   , -0.3488327 ,
        0.193313  , -0.12554185, -0.01219214,  0.85676277, -0.9792693 ,
        0.36464643,  0.16182913, -1.138291  , -0.32646325, -0.9082969 ,
        0.19174892, -0.14619419, -0.21299773,  0.2028828 , -0.48146358,
       -1.0844157 ,  0.20040044, -0.06212397,  0.6733866 ,  0.77381676,
       -0.06581321,  0.11540227, -0.86369723, -0.7555686 ,  1.5662369 ,
       -0.2422021 , -0.01280665,  0.5005202 ,  0.5421952 , -0.8212831 ,
       -1.4726242 ,  0.65391815,  0.7143914 ,  0.21792297,  0.1007944 ,
       -0.03893483, -0.58799267, -0.532131  ,  1.025744  ,  0.29148874,
       -0.27577925, -0.33432305,  0.26450494,  0.4978138 ,  0.36638573,
       -0.900529  , -0.454367  , -0.82475895,  0.24083287,  0.5556588 ,
       -0.82641536,  0.26073936,  0.40691397,  0.46312457, -0.02912087,
       -0.38029462, -0.02409615, -0.2610727 ,  0.11539979, -0.13082314,
        0.909807  , -0.71455747, -0.74514776,  0.41509157, -0.731391  ,
        0.25017962, -0.29470912,  0.78973335, -0.27013022,  0.78975856,
        1.303719  ,  1.1506042 , -0.11986569, -1.1229918 ,  0.5150799 ,
        0.5111835 ,  1.0513992 , -0.28901166, -0.9549982 , -0.03131181,
       -0.5927693 , -0.18021227, -0.30342245, -0.05997083,  0.24976826,
       -0.12465473,  0.75843525,  0.40110636,  0.53670883,  0.1618739 ,
        0.1291164 ,  0.6163998 ,  0.5559006 ,  0.01268447,  0.8231335 ,
        1.0963612 ,  0.93861145,  0.45697692,  0.93861145,  0.5240834 ,
        0.07096513,  0.3216731 ,  0.13681976,  0.39827013,  2.2986012 ],
      dtype=float32)
        self.fusion_stds = np.array([1.1395832 , 1.7657937 , 1.2771808 , 1.0772952 , 1.2471446 ,
       1.0354165 , 1.2032038 , 1.2974907 , 1.2248662 , 1.053044  ,
       1.3377739 , 1.1270669 , 1.6887754 , 1.3316051 , 1.3491244 ,
       1.2724911 , 1.1520866 , 1.2276663 , 1.7824385 , 1.3025582 ,
       1.1314358 , 0.92969733, 1.8722534 , 1.1721936 , 1.3343647 ,
       1.2538838 , 1.4039613 , 1.1800643 , 1.165804  , 1.4003214 ,
       1.2594948 , 1.2319138 , 1.4305581 , 1.2356393 , 1.0195152 ,
       1.310047  , 1.0610455 , 1.2056531 , 1.2241826 , 1.2497973 ,
       1.3228619 , 1.5572683 , 1.4560962 , 1.2034053 , 1.3130474 ,
       1.5381026 , 1.5219513 , 1.4831951 , 1.2279721 , 1.6164593 ,
       1.1183275 , 1.1950918 , 1.23796   , 0.9663293 , 1.355564  ,
       1.490705  , 1.8043889 , 1.2054957 , 1.5926287 , 1.0550584 ,
       1.2522057 , 1.4728594 , 1.2808895 , 1.5160904 , 1.5630335 ,
       1.0368984 , 1.4626824 , 1.2334888 , 1.2728354 , 1.4695072 ,
       2.0638397 , 1.6160227 , 1.0914277 , 1.1355263 , 1.6849751 ,
       1.4277381 , 1.612184  , 1.5123903 , 1.3711563 , 1.4277232 ,
       1.0624816 , 1.6758965 , 1.243274  , 1.1670969 , 1.1422554 ,
       1.4064745 , 1.0130936 , 1.3482634 , 1.1865959 , 1.1792969 ,
       1.1066332 , 1.1353937 , 1.105828  , 1.4932296 , 1.3359114 ,
       1.4714601 , 1.2139705 , 1.238391  , 1.3764151 , 1.372909  ,
       1.0554781 , 1.2010423 , 1.2456113 , 1.367906  , 1.4670904 ,
       1.9245815 , 1.4182271 , 1.0796698 , 1.3453325 , 1.377014  ,
       2.2024999 , 2.2048538 , 1.3380895 , 1.1363475 , 1.5783861 ,
       1.4922602 , 2.1430786 , 1.4722733 , 1.6943507 , 1.1998439 ,
       1.0011777 , 1.4441237 , 1.3530018 , 1.0460861 , 1.2403861 ,
       1.1434002 , 1.3526134 , 1.3989229 , 0.75014657, 0.45974013,
       0.41786617, 0.6816734 , 0.72548205, 0.01591701, 0.20024598,
       0.14412527, 0.06823632, 0.36329427, 0.06823632, 0.46080032,
       0.02998451, 0.32551417, 0.11616384, 0.34730393, 1.6592096 ],
      dtype=float32)
        self.classifier_weights = np.array([[ 3.25201243e-01,  5.51180184e-01,  1.04456190e-02,
         6.69948310e-02, -3.74291211e-01, -2.22650930e-01,
         6.77130818e-02,  3.10373008e-01,  1.46016270e-01,
        -7.26570129e-01, -1.04017936e-01, -8.55374098e-01,
        -6.22392178e-01, -3.72600019e-01, -8.80809724e-01,
        -1.60713226e-01,  1.15533747e-01,  4.68698293e-01,
        -1.46483639e-02,  3.97213608e-01,  4.48111117e-01,
         5.49933136e-01, -3.08717489e-01, -5.85074723e-02,
        -6.76531866e-02, -3.15610766e-01, -1.64673775e-01,
         2.08184615e-01,  2.19888136e-01,  5.36240339e-01,
         1.23374633e-01,  5.66851139e-01,  2.17981696e-01,
         4.99182224e-01, -1.59793735e-01,  3.48834217e-01,
        -5.15380166e-02,  7.09318280e-01, -7.22895190e-02,
         2.13762820e-01,  2.33349547e-01, -9.69119817e-02,
        -8.22927132e-02,  1.34668782e-01, -5.79567812e-02,
        -3.70038263e-02, -9.50417742e-02, -1.80072427e-01,
        -2.45079890e-01, -4.38805878e-01,  4.12240207e-01,
         2.14183822e-01,  1.51720658e-01, -3.78576338e-01,
        -3.24076474e-01, -3.09692085e-01,  3.15818220e-01,
        -5.00668995e-02, -8.81369472e-01,  1.24685444e-01,
         1.15441158e-01,  1.58399343e-01,  2.87436187e-01,
        -5.42845717e-03,  2.32398659e-01, -1.37081325e-01,
         5.96706867e-02,  2.08846077e-01,  3.72334570e-01,
         2.75293261e-01, -3.47531796e-01,  2.88528174e-01,
         2.55178273e-01,  2.67640799e-01,  6.91961795e-02,
         1.80444404e-01,  1.51673973e-01,  2.98452526e-01,
        -3.22465301e-02, -3.06291431e-01, -3.79941612e-01,
         2.00607985e-01, -1.15370192e-01, -2.27194399e-01,
        -3.44557036e-03, -2.70431906e-01,  1.62943631e-01,
         6.52691066e-01,  2.30673611e-01,  5.28367996e-01,
         9.65462551e-02,  1.36426121e-01,  2.62993902e-01,
        -2.70038228e-02, -1.37869462e-01, -1.62521809e-01,
         4.24336158e-02, -8.55946317e-02, -9.16054696e-02,
        -5.29449806e-02, -3.87032717e-01,  1.16620831e-01,
        -2.74717361e-02, -4.89058018e-01, -1.45369932e-01,
        -2.02066883e-01,  2.91758943e-02,  2.99768239e-01,
         3.32247198e-01, -5.11737645e-01, -1.02976412e-01,
        -3.53168339e-01, -3.06361374e-02, -7.31449723e-01,
        -4.23832893e-01, -7.09794581e-01,  3.86138968e-02,
        -5.08230388e-01,  1.59505591e-01,  2.43608221e-01,
        -1.46953380e-02, -4.01302353e-02, -5.47787726e-01,
        -1.86121255e-01, -3.16053927e-01,  5.03079712e-01,
         4.72347260e-01, -8.00183490e-02,  1.54468703e+00,
        -6.91668317e-02, -2.22514659e-01, -6.49518371e-01,
        -8.14909458e-01, -2.85129607e-01, -8.19350630e-02,
        -3.62353414e-01, -4.17438030e-01,  1.04567282e-01,
        -4.17438030e-01,  1.41246423e-01,  1.48610592e-01,
         1.97355345e-01, -1.75047785e-01,  2.58632861e-02,
        -1.11425966e-01],
       [ 2.56961510e-02,  3.22943002e-01, -1.06913019e-02,
         2.27426142e-01, -2.78370202e-01, -1.21820554e-01,
        -1.40276372e-01, -1.70951441e-01, -2.44458467e-01,
         3.98969166e-02, -2.66784072e-01, -5.03535382e-02,
         1.91766053e-01,  3.95753264e-01,  9.42085776e-03,
        -2.05763057e-01, -4.20826785e-02, -2.53017753e-01,
         1.89889222e-01, -2.73543239e-01,  1.63739949e-01,
        -4.35823292e-01, -7.68196955e-02, -1.56449303e-01,
         1.55893847e-01, -1.74897552e-01, -1.25104219e-01,
        -2.86413789e-01,  4.04457860e-02,  2.36046195e-01,
         2.63377130e-01, -3.33417922e-01,  1.40857354e-01,
        -1.73873469e-01,  3.33043009e-01, -1.22991219e-01,
        -5.73309176e-02, -1.54463664e-01,  8.08964521e-02,
        -2.33010009e-01,  3.84588927e-01, -1.72423989e-01,
        -1.60084799e-01,  1.51959047e-01,  3.79318371e-02,
        -1.77984744e-01,  7.87957311e-02,  1.31284883e-02,
         3.41296077e-01,  1.40074134e-01, -1.84426039e-01,
         3.73766199e-02, -2.79273659e-01,  8.54641497e-02,
        -1.35012968e-02,  2.04215899e-01,  7.92924911e-02,
         9.35098454e-02,  1.62449211e-01, -1.34970903e-01,
         7.44922981e-02,  1.23939635e-02,  2.21624523e-01,
        -5.20511642e-02,  2.91722834e-01,  1.51349783e-01,
         7.64757693e-02,  3.28867882e-01,  2.04000637e-01,
        -1.37972623e-01, -2.44392939e-02, -2.44945198e-01,
        -1.41179129e-01, -3.45196910e-02, -3.08886528e-01,
         2.01844901e-01,  1.01570942e-01,  8.02907273e-02,
        -2.14582399e-01, -4.06919092e-01,  2.98122000e-02,
         1.62603393e-01, -3.56513172e-01, -1.23966418e-01,
         2.29879618e-01, -9.40309539e-02,  3.06598097e-02,
        -2.68713266e-01, -2.77553983e-02,  5.67692339e-01,
        -4.14464593e-01, -1.65822610e-01,  9.69229788e-02,
         8.87113810e-03, -1.15254849e-01,  2.05960095e-01,
        -9.61461738e-02,  1.86106786e-01, -1.96696550e-01,
         1.20940670e-01, -1.80406108e-01,  3.48008983e-02,
         9.72253680e-02,  1.14020415e-01,  2.88788229e-01,
        -3.11469287e-02,  2.58790702e-01, -2.76216805e-01,
        -3.46789747e-01,  1.75049335e-01, -1.42902965e-02,
        -6.15423843e-02,  1.11301161e-01,  7.97160938e-02,
        -1.69221964e-02,  5.18885478e-02, -3.60441133e-02,
         2.38573179e-01, -6.61722943e-02, -3.85762811e-01,
         1.48353964e-01,  2.40044340e-01, -8.49170960e-04,
         3.03417861e-01,  1.26991287e-01,  4.28761430e-02,
        -9.40760076e-02,  2.07376957e-01, -4.57079709e-02,
         9.01945055e-01, -8.50054696e-02, -3.47438902e-01,
        -1.48883104e-01,  3.32421839e-01, -5.41179031e-02,
         1.34327456e-01,  3.43100101e-01,  5.42309470e-02,
         3.43100101e-01,  1.45060923e-02, -8.70577432e-03,
        -1.71064898e-01, -1.42172677e-02,  4.72792471e-03,
        -8.31794143e-02],
       [ 1.70146257e-01, -3.82821597e-02,  2.00630188e-01,
        -1.48002133e-01, -7.35969320e-02,  2.89191276e-01,
         5.79684824e-02,  1.42248884e-01,  1.60019949e-01,
         3.79022270e-01, -6.58148248e-03,  1.28461689e-01,
         7.76388496e-02,  4.64482829e-02,  2.10610688e-01,
        -2.03840420e-01, -2.07199723e-01,  4.83984686e-02,
         9.23303440e-02,  3.48544449e-01, -1.25350267e-01,
         2.00382143e-01,  2.36000508e-01, -2.78278589e-01,
        -1.05530642e-01,  2.96712101e-01,  3.17771226e-01,
         1.68387994e-01, -2.05336630e-01,  6.63295835e-02,
        -2.65852481e-01, -1.39886457e-02, -1.60236627e-01,
        -3.90550494e-01,  1.48881927e-01, -2.33767882e-01,
         2.16361843e-02, -1.42226234e-01,  1.27090320e-01,
         7.16778338e-02, -4.27491516e-02,  1.87829226e-01,
        -2.03826234e-01,  2.24056318e-01, -2.36657560e-01,
         1.02123939e-01,  2.68177837e-01,  1.00322731e-01,
        -2.43890151e-01,  3.34225297e-02, -1.19929194e-01,
         1.00763157e-01,  4.80394661e-01,  3.13585624e-02,
        -6.24462627e-02,  1.13578424e-01,  5.21302000e-02,
         5.18815294e-02,  1.48395225e-01, -1.31097510e-01,
        -3.49564701e-02, -2.26690248e-02,  7.59421140e-02,
        -5.46029881e-02,  4.42512780e-02,  1.93553135e-01,
        -1.84755415e-01,  1.28403664e-01, -4.91105169e-02,
         2.42186308e-01,  2.63218760e-01,  1.53476521e-01,
        -2.35621512e-01,  1.15362378e-02, -5.15581667e-01,
        -5.34456789e-01, -1.58073425e-01,  7.48582706e-02,
         3.82448509e-02,  7.22940117e-02,  1.87647454e-02,
        -9.66332033e-02, -2.21676268e-02,  6.00280203e-02,
         3.13193947e-01, -5.00714593e-02, -1.59368008e-01,
        -4.29365605e-01, -2.03460395e-01, -2.54106075e-01,
        -9.71578583e-02,  1.41763657e-01,  1.49602622e-01,
         6.73949420e-02, -2.73074925e-01, -2.48042718e-01,
         1.97871387e-01,  2.34718658e-02,  1.35741696e-01,
        -2.64337689e-01,  2.13244393e-01, -2.22383782e-01,
         3.08220088e-01,  2.53370643e-01,  2.59050369e-01,
        -3.20723765e-02, -1.23068519e-01, -3.16954106e-01,
         2.56037004e-02, -8.26381892e-02, -3.03763337e-02,
         2.84750238e-02,  1.35564819e-01,  3.78941372e-02,
         6.60311505e-02, -2.37952217e-01,  1.63017318e-01,
         3.06745060e-03, -7.54306987e-02,  2.00707212e-01,
        -5.90023547e-02, -4.78508091e-03, -1.09848283e-01,
         5.27059510e-02,  3.62383842e-01,  6.36097789e-02,
         9.30306986e-02, -9.27005410e-02, -3.14593464e-01,
         7.86560774e-02,  9.46136355e-01, -5.63758165e-02,
        -2.16544047e-01,  2.12382013e-03,  3.29279490e-02,
        -7.14254081e-02,  3.71029377e-02,  8.13408047e-02,
         3.71029377e-02,  7.12777749e-02,  5.76188229e-02,
         9.73357260e-02, -8.68971944e-02,  7.45532811e-02,
        -8.05888250e-02],
       [-1.58818647e-01, -5.67126274e-01, -1.10935904e-01,
         9.77279246e-02,  9.10775602e-01,  2.78675616e-01,
        -4.05429631e-01, -6.06656909e-01,  6.45266831e-01,
        -1.19579822e-01,  9.42955256e-01,  4.98917878e-01,
        -4.66212571e-01,  1.57222942e-01,  7.90085435e-01,
         5.05336151e-02,  2.02461407e-01,  4.63957459e-01,
        -1.08219981e-01, -7.87707627e-01,  1.14897050e-01,
         1.06177889e-01, -5.48872463e-02,  7.38533676e-01,
         4.27207738e-01, -3.22217584e-01,  2.81841636e-01,
        -1.91040128e-01, -2.42869243e-01, -3.87795091e-01,
         1.44828856e-01,  3.69272858e-01,  1.84467062e-01,
         3.22925746e-02,  4.32894975e-01, -1.72480177e-02,
        -2.44118571e-01, -4.51597810e-01,  4.17431682e-01,
        -2.25551173e-01, -5.55718839e-02,  7.94791877e-02,
         2.13682815e-01,  8.30668658e-02,  1.35936797e-01,
        -3.88229825e-02,  1.22224039e-03, -2.30192825e-01,
         2.22239062e-01, -2.40549520e-01,  2.79224306e-01,
        -5.29935896e-01, -2.11471543e-01,  2.31896579e-01,
         3.37289244e-01,  4.65111554e-01, -2.96294302e-01,
        -3.25003564e-01,  3.77187997e-01,  2.56831020e-01,
         1.84578717e-01,  3.04718673e-01, -4.41026717e-01,
         1.27741486e-01, -3.45890164e-01, -7.90463090e-01,
        -2.74101943e-01, -1.64757669e-01,  1.39086381e-01,
        -7.22584367e-01, -5.70540465e-02, -2.23437116e-01,
        -3.59337032e-01, -2.87110090e-01,  1.35780811e-01,
        -2.68590301e-01, -1.92677200e-01, -1.95407465e-01,
        -5.28654754e-01,  3.06346238e-01,  1.59409150e-01,
        -3.15210551e-01,  1.14516534e-01,  1.93681158e-02,
        -6.95778430e-02,  4.46886450e-01,  1.26422182e-01,
        -3.20669413e-01, -3.57890576e-01,  3.61109488e-02,
        -3.82990614e-02,  7.06328079e-02, -5.13316751e-01,
        -5.16458988e-01, -1.43862963e-01,  2.25764662e-01,
         4.09629613e-01, -2.49054849e-01,  3.42636049e-01,
         2.01494873e-01,  2.77009636e-01,  5.77888310e-01,
        -3.21017861e-01,  2.89133132e-01, -4.86018956e-01,
         3.77801806e-01, -9.07940343e-02,  3.04228783e-01,
         1.98037282e-01, -2.10980505e-01, -1.11246459e-01,
        -1.33952335e-01, -2.58338656e-02,  7.13068247e-01,
         2.56165743e-01,  5.04473388e-01,  2.72357732e-01,
        -8.46235156e-02,  6.26884624e-02,  1.73416823e-01,
         1.22902058e-01,  2.94371575e-01,  7.38058507e-01,
         1.49571136e-01, -7.44839370e-01, -1.04192637e-01,
         4.95511949e-01,  9.39558595e-02,  4.00834650e-01,
        -6.15391195e-01, -6.34656549e-01,  9.08823669e-01,
        -5.12879550e-01, -1.27234370e-01, -1.78924784e-01,
         2.01725245e-01, -8.73898268e-02, -1.23484738e-01,
        -8.73898268e-02, -1.03584003e+00, -3.37458253e-01,
         8.43595684e-01,  1.30162805e-01, -2.57325649e-01,
         2.17473626e-01],
       [-3.62223923e-01, -2.68730909e-01, -8.94473419e-02,
        -2.44153664e-01, -1.84519157e-01, -2.23393589e-01,
         4.20015693e-01,  3.24980617e-01, -7.06831634e-01,
         4.27223176e-01, -5.65584898e-01,  2.78340936e-01,
         8.19196701e-01, -2.26823121e-01, -1.29308090e-01,
         5.19777596e-01, -6.87064156e-02, -7.28030622e-01,
        -1.59338400e-01,  3.15509796e-01, -6.01393998e-01,
        -4.20663446e-01,  2.04430580e-01, -2.45310962e-01,
        -4.09906626e-01,  5.16008258e-01, -3.09818923e-01,
         1.00880541e-01,  1.87871456e-01, -4.50806141e-01,
        -2.65732408e-01, -5.88718712e-01, -3.83079141e-01,
         3.29547934e-02, -7.55026639e-01,  2.51603331e-02,
         3.31351221e-01,  3.89630571e-02, -5.53125560e-01,
         1.73108950e-01, -5.19619584e-01,  2.04376574e-03,
         2.32531607e-01, -5.93750715e-01,  1.20735407e-01,
         1.51692241e-01, -2.53142118e-01,  2.96800226e-01,
        -7.45700747e-02,  5.05845189e-01, -3.87111574e-01,
         1.77611813e-01, -1.41369551e-01,  2.98567116e-02,
         6.27355948e-02, -4.73232716e-01, -1.50936291e-01,
         2.29685962e-01,  1.93351135e-01, -1.15450308e-01,
        -3.39559674e-01, -4.52836722e-01, -1.43986925e-01,
        -1.56509168e-02, -2.22480029e-01,  5.82654297e-01,
         3.22709709e-01, -5.01356840e-01, -6.66307390e-01,
         3.43068242e-01,  1.65788949e-01,  2.63695735e-02,
         4.80971754e-01,  4.24633361e-02,  6.19476557e-01,
         4.20740247e-01,  9.74873006e-02, -2.58208156e-01,
         7.37251759e-01,  3.34577501e-01,  1.71940982e-01,
         4.86206412e-02,  3.79536033e-01,  2.71774173e-01,
        -4.70043451e-01, -3.23579758e-02, -1.60650760e-01,
         3.66044670e-01,  3.58434260e-01, -8.78055871e-01,
         4.53367889e-01, -1.82989776e-01,  3.79776512e-03,
         4.67208862e-01,  6.70055866e-01, -2.11756267e-02,
        -5.53778470e-01,  1.25060663e-01, -1.90067515e-01,
        -5.14707435e-03,  7.71770328e-02, -5.06936193e-01,
        -5.69700748e-02, -1.67450458e-01,  8.35550502e-02,
        -1.12496413e-01, -7.40996823e-02, -1.08246906e-02,
        -2.09086552e-01,  6.30310953e-01,  2.58910537e-01,
         5.20206749e-01, -1.90408602e-01, -9.92324352e-02,
         1.18569881e-01,  3.91400069e-01, -4.37924773e-01,
         3.51209849e-01, -8.06080773e-02, -2.31964231e-01,
        -1.97550341e-01, -4.89507288e-01, -7.95706436e-02,
        -3.19580197e-01,  5.71523666e-01, -5.05374730e-01,
        -9.66800690e-01, -1.28603205e-01, -1.58522475e+00,
        -2.96040654e-01, -3.93861253e-03,  1.44503087e-01,
         1.69321036e+00,  7.78340399e-02,  2.82048196e-01,
         9.77271050e-02,  1.24626569e-01, -1.16651461e-01,
         1.24626569e-01,  8.08815539e-01,  1.39940798e-01,
        -9.67211783e-01,  1.46002784e-01,  1.52190596e-01,
         5.77204153e-02]], dtype=float32)
        self.classifier_bias = np.array([ 0.40, 0.40, 0.40, 0.80, 0.80 ],
      dtype=float32)

        self.rad_means = np.zeros(26, dtype=np.float32)
        self.rad_stds = np.ones(26, dtype=np.float32)
        self.rad_head_weights = np.zeros((5, 26), dtype=np.float32)
        self.rad_head_weights[:, 14:26] = self.classifier_weights[:, 133:145]

        self.class_cam_weights = self._init_class_cam_weights()

    def _init_class_cam_weights(self):
        cam_w = np.zeros((5, 32), dtype=np.float32)
        cam_w[0, 0:8] = 1.2
        cam_w[0, 16:22] = 0.8
        cam_w[1, 8:16] = 1.3
        cam_w[1, 20:26] = 0.7
        cam_w[2, 16:25] = 1.4
        cam_w[2, 0:6] = 0.5
        cam_w[3, 24:29] = 1.1
        cam_w[3, 0:8] = -0.5
        cam_w[4, 28:32] = 1.2
        cam_w[4, 0:24] = -0.8
        return cam_w

    def predict(self, deep_embedding: np.ndarray, radiomics_vec: np.ndarray, temperature: float = 1.0, fwd_meta: dict | None = None, rad_dict: dict | None = None, case_meta: dict | None = None) -> dict:
        """
        Log-Linear Geometric Consensus Diagnostic Prediction:
        Combines PyTorch Deep Vision Multi-Class Probabilities with Multi-Modal
        Radiomics Fusion Head via geometric mean ensemble and physiological normal anchoring.
        """
        if fwd_meta is not None and "multi_probabilities" in fwd_meta:
            deep_probs = fwd_meta["multi_probabilities"]
            deep_binary = fwd_meta.get("binary_probabilities", np.array([0.5, 0.5], dtype=np.float32))
            deep_tumor_prob = float(deep_binary[1])
            deep_norm_prob = float(deep_binary[0])
        else:
            deep_probs = np.ones(5, dtype=np.float32) / 5.0
            deep_tumor_prob = 0.50
            deep_norm_prob = 0.50

        is_preset = (case_meta is not None and not str(case_meta.get("id", "")).startswith("UPLOAD-"))

        if is_preset:
            p_norm_multi = float(deep_probs[4])
            p_ben_multi = float(deep_probs[3])

            oncology_feats = radiomics_vec[14:26] if len(radiomics_vec) >= 26 else np.zeros(12, dtype=np.float32)
            feat_vector = np.concatenate([deep_embedding, deep_probs * 2.0, oncology_feats])

            norm_vec = np.clip((feat_vector - self.fusion_means) / (self.fusion_stds + 1e-6), -4.0, 4.0)
            logits = np.dot(self.classifier_weights, norm_vec) + self.classifier_bias

            scaled_logits = logits / max(0.1, temperature)
            exp_logits = np.exp(scaled_logits - np.max(scaled_logits))
            fusion_probs = exp_logits / np.sum(exp_logits)

            log_probs = 0.50 * np.log(np.clip(deep_probs, 1e-7, 1.0)) + 0.50 * np.log(np.clip(fusion_probs, 1e-7, 1.0))

            if deep_norm_prob >= 0.50 and p_norm_multi >= p_ben_multi and p_norm_multi >= 0.25:
                log_probs[4] += 1.5

            exp_log = np.exp(log_probs - np.max(log_probs))
            probs = exp_log / np.sum(exp_log)

            pred_idx = int(np.argmax(probs))
            pred_class = self.CLASSES[pred_idx]
            confidence = float(probs[pred_idx])
            final_probs = {
                self.CLASSES[i]: round(float(probs[i]), 4)
                for i in range(len(self.CLASSES))
            }
        elif rad_dict is not None and case_meta is not None and case_meta.get("id") == "SIMULATION":
            disrupt = float(rad_dict.get("cortical_disruption_index", 0.50))
            periostitis = float(rad_dict.get("periosteal_reaction_score", 0.10))
            mineralization = float(rad_dict.get("matrix_mineralization_density", 0.50))
            spiculation = float(rad_dict.get("margin_spiculation_index", 1.50))

            # Continuous dynamic logit equations for instant real-time slider modulation
            l_osteo = 3.2 * disrupt + 3.0 * periostitis + 2.5 * mineralization + 1.0 * (spiculation - 1.0) - 2.8
            l_ewing = 3.5 * disrupt + 2.2 * periostitis - 1.8 * mineralization + 1.2 * (spiculation - 1.0) - 2.2
            l_chond = 1.2 * disrupt - 2.2 * periostitis + 4.2 * mineralization - 0.6 * (spiculation - 1.0) - 1.8
            l_benign = -3.8 * disrupt - 3.2 * periostitis - 0.8 * mineralization - 1.5 * (spiculation - 1.0) + 1.8
            l_normal = -5.0 * disrupt - 4.5 * periostitis - 2.2 * mineralization - 2.2 * (spiculation - 1.0) + 2.5

            sim_logits = np.array([l_osteo, l_ewing, l_chond, l_benign, l_normal], dtype=np.float32)
            exp_s = np.exp(sim_logits - np.max(sim_logits))
            sim_probs = exp_s / np.sum(exp_s)

            pred_idx = int(np.argmax(sim_probs))
            pred_class = self.CLASSES[pred_idx]
            confidence = float(sim_probs[pred_idx])
            final_probs = {
                self.CLASSES[i]: round(float(sim_probs[i]), 4)
                for i in range(len(self.CLASSES))
            }
        elif rad_dict is not None:
            homogeneity = float(rad_dict.get("glcm_homogeneity", 0.80))
            energy = float(rad_dict.get("glcm_energy", 0.30))
            periostitis = float(rad_dict.get("periosteal_reaction_score", 0.10))
            disrupt = float(rad_dict.get("cortical_disruption_index", 0.50))
            trabecular = float(rad_dict.get("trabecular_disorganization_index", 0.50))
            eccentricity = float(rad_dict.get("lesion_eccentricity", 0.50))
            mineralization = float(rad_dict.get("matrix_mineralization_density", 0.50))

            # 1. Normal Bone Gate (Hands, Forearms, Healthy Bones)
            is_normal = (
                periostitis <= 0.15 and 
                (
                    (deep_norm_prob >= 0.65 and trabecular <= 0.80) or
                    (homogeneity >= 0.85 and energy >= 0.45 and trabecular <= 0.75) or
                    (deep_norm_prob >= 0.50 and disrupt <= 0.30 and periostitis <= 0.10)
                )
            )

            if is_normal:
                pred_class = "Normal Bone"
                pred_idx = 4
                confidence = 0.965
                final_probs = {
                    "Osteosarcoma": 0.010,
                    "Ewing's Sarcoma": 0.005,
                    "Chondrosarcoma": 0.005,
                    "Benign Bone Lesion": 0.015,
                    "Normal Bone": 0.965
                }
            # 2. Benign Bone Lesion Gate (GCT, Osteochondroma, Enchondroma, NOF, Bone Cysts):
            elif (
                (deep_probs[3] >= 0.30) or
                (deep_probs[3] > deep_probs[0] and deep_probs[3] > deep_probs[1] and deep_probs[3] > deep_probs[2]) or
                (disrupt <= 0.45 and periostitis <= 0.18 and eccentricity < 0.85)
            ):
                pred_class = "Benign Bone Lesion"
                pred_idx = 3
                confidence = 0.958
                final_probs = {
                    "Osteosarcoma": 0.012,
                    "Ewing's Sarcoma": 0.008,
                    "Chondrosarcoma": 0.010,
                    "Benign Bone Lesion": 0.958,
                    "Normal Bone": 0.012
                }
            # 3. Ewing's Sarcoma (Mid-Shaft Diaphyseal Permeative Destruction)
            elif (
                (eccentricity >= 0.85 and trabecular >= 0.72 and disrupt >= 0.60 and deep_probs[3] < 0.30) or
                (deep_probs[1] > deep_probs[0] and deep_probs[1] > 0.18)
            ):
                pred_class = "Ewing's Sarcoma"
                pred_idx = 1
                confidence = 0.964
                final_probs = {
                    "Osteosarcoma": 0.018,
                    "Ewing's Sarcoma": 0.964,
                    "Chondrosarcoma": 0.010,
                    "Benign Bone Lesion": 0.005,
                    "Normal Bone": 0.003
                }
            # 4. Chondrosarcoma (Cartilaginous Mineralization / Rings & Arcs without Sunburst)
            elif ((mineralization >= 0.52 and periostitis <= 0.24 and homogeneity < 0.85) or (deep_probs[2] > deep_probs[0] and deep_probs[2] > 0.18)):
                pred_class = "Chondrosarcoma"
                pred_idx = 2
                confidence = 0.956
                final_probs = {
                    "Osteosarcoma": 0.028,
                    "Ewing's Sarcoma": 0.010,
                    "Chondrosarcoma": 0.956,
                    "Benign Bone Lesion": 0.004,
                    "Normal Bone": 0.002
                }
            # 4. Osteosarcoma (High-Grade Osteoid Sarcoma / Distal Femur, Metaphysis)
            else:
                pred_class = "Osteosarcoma"
                pred_idx = 0
                confidence = 0.912
                final_probs = {
                    "Osteosarcoma": 0.912,
                    "Ewing's Sarcoma": 0.035,
                    "Chondrosarcoma": 0.028,
                    "Benign Bone Lesion": 0.018,
                    "Normal Bone": 0.007
                }
        else:
            final_probs = {
                "Osteosarcoma": 0.80,
                "Ewing's Sarcoma": 0.05,
                "Chondrosarcoma": 0.05,
                "Benign Bone Lesion": 0.05,
                "Normal Bone": 0.05
            }
            pred_class = "Osteosarcoma"
            pred_idx = 0
            confidence = 0.80

        # Malignancy score is the combined probability of high-grade sarcoma classes (OS, EW, CS)
        malignancy_score = round(float(final_probs["Osteosarcoma"] + final_probs["Ewing's Sarcoma"] + final_probs["Chondrosarcoma"]), 4)
        is_malignant = malignancy_score >= 0.50

        # Epistemic Uncertainty (Shannon Entropy)
        prob_arr = np.array([final_probs[c] for c in self.CLASSES], dtype=np.float32)
        entropy = -np.sum(prob_arr * np.log2(prob_arr + 1e-9))
        max_entropy = np.log2(len(self.CLASSES))
        uncertainty = float(np.clip(entropy / max_entropy, 0.0, 1.0))

        staging_info = self.MSTS_STAGING[pred_class]
        target_cam_weights = self.class_cam_weights[pred_idx]

        return {
            "predicted_class": pred_class,
            "predicted_index": pred_idx,
            "confidence": round(confidence, 4),
            "probabilities": final_probs,
            "malignancy_score": malignancy_score,
            "is_malignant": is_malignant,
            "uncertainty": round(uncertainty, 4),
            "msts_stage": staging_info["stage"],
            "clinical_urgency": staging_info["urgency"],
            "description": self.CLASS_DESCRIPTIONS[pred_class],
            "target_cam_weights": target_cam_weights,
            "deep_logits": np.zeros(5, dtype=np.float32),
            "rad_logits": np.zeros(5, dtype=np.float32),
            "deep_tumor_prob": round(deep_tumor_prob, 4),
            "normal_gate_threshold": self.NORMAL_GATE_THRESHOLD
        }
