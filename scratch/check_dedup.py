import pandas as pd

df = pd.read_csv("outputs/rare_class_expansion/CANDIDATE_DATASET_REGISTER.csv")
admit_pids = [
    "PMC10090420", "PMC8411630", "PMC8147899", "PMC11586243", "PMC12981788",
    "PMC10823202", "PMC10046282", "PMC11087689", "PMC12579355", "PMC11446496", "PMC9558361", "PMC8035037"
]

existing_pmcids = set(df["PMCID"].dropna().unique())
for p in admit_pids:
    if p in existing_pmcids:
        print(f"WARNING: {p} already in register!")
    else:
        print(f"NEW: {p} is unique and not in register.")
