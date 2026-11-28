import numpy as np

# Labels: [Normal, Benign, Osteosarcoma, Ewing, Chondrosarcoma]
LABELS = ["NORMAL", "BENIGN", "OSTEOSARCOMA", "EWING", "CHONDROSARCOMA"]
counts = np.array([336.0, 272.0, 54.0, 11.0, 12.0])
priors = counts / np.sum(counts)
log_priors = np.log(priors)

cases = [
    ('User 1 (Osteo)', 'OSTEOSARCOMA', np.array([-0.83,  2.69, -2.93,  0.11, -0.52])),
    ('User 2 (Osteo)', 'OSTEOSARCOMA', np.array([-1.59,  1.46, -2.79, -0.55,  2.32])),
    ('User 3 (Ewing)', 'EWING', np.array([ 0.08,  0.75, -1.43, -0.04, -0.57])),
    ('User 4 (Ewing)', 'EWING', np.array([ 0.4 ,  1.31, -2.7 , -0.31, -0.05])),
    ('User 5 (Chondro)', 'CHONDROSARCOMA', np.array([-2.6 ,  2.66, -1.51,  0.66, -0.23])),
    ('Bench Osteo', 'OSTEOSARCOMA', np.array([-2.04, -1.41,  3.39, -0.81,  0.27])),
    ('Bench Ewing', 'EWING', np.array([-0.22, -0.4 , -1.83,  2.95, -1.47])),
    ('Bench Chondro', 'CHONDROSARCOMA', np.array([-1.28,  0.15, -2.66, -1.2 ,  4.29])),
    ('Bench Benign', 'BENIGN', np.array([ 0.09,  3.67, -3.05, -2.22, -0.8 ])),
    ('Bench Normal', 'NORMAL', np.array([ 4.71, -0.79, -2.97, -1.58, -1.54]))
]

print(f"{'tau':5} | {'Bench':7} | {'User':7} | Details")
for tau in np.linspace(0.0, 1.2, 25):
    b_corr = 0
    u_corr = 0
    preds = []
    for label, target, l in cases:
        adj = l - tau * log_priors
        pred = LABELS[np.argmax(adj)]
        is_c = (pred == target)
        if "Bench" in label:
            if is_c: b_corr += 1
        else:
            if is_c: u_corr += 1
        preds.append((label, pred, is_c))
    
    if b_corr >= 4 and u_corr >= 2:
        print(f"{tau:5.2f} | {b_corr}/5    | {u_corr}/5    | " + 
              ", ".join([f"{l.split()[0]}:{p[:3]}" for l, p, c in preds if not c]))
