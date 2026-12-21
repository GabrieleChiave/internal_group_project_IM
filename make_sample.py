"""Write a small sample of every extract in data/ to data/sample/.

The kick-off asks to commit "the queries, a small sample and a data dictionary"
instead of the bulk PATSTAT extracts. Run once on TIP, after the notebooks:

    python make_sample.py

Twenty families are drawn at random (fixed seed) from the Step 0 family list;
every extract that has a docdb_family_id column keeps only the rows of those
families (at most 50 rows), every other extract keeps 20 random rows.
The column list of each file is printed, for the data dictionary.
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
OUT = DATA / "sample"
SEED, N_FAMILIES, MAX_ROWS = 42, 20, 50

families = pd.read_csv(DATA / "step0" / "ud_families.csv")
picked = set(families["docdb_family_id"].drop_duplicates().sample(N_FAMILIES, random_state=SEED))

for path in sorted(DATA.rglob("*.csv")):
    if OUT in path.parents:
        continue
    table = pd.read_csv(path, low_memory=False)
    if "docdb_family_id" in table.columns:
        sample = table[table["docdb_family_id"].isin(picked)].head(MAX_ROWS)
    else:
        sample = table.sample(min(len(table), 20), random_state=SEED)
    target = OUT / path.relative_to(DATA)
    target.parent.mkdir(parents=True, exist_ok=True)
    sample.to_csv(target, index=False)
    print(f"{path.relative_to(ROOT)}: {len(table):,} rows -> {len(sample)} | {', '.join(table.columns)}")
