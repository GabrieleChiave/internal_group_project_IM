# Underwater drones · Patent landscape for Fincantieri

**Innovation Management · A.Y. 2026/27 · Politecnico di Torino** · Project Work · **Team 39**

| | |
|---|---|
| **Sector** | Underwater drones: unmanned underwater vehicles (AUVs, ROVs, gliders, bio-inspired and resident vehicles) and the equipment designed for them |
| **Client** | Fincantieri |
| **Data** | PATSTAT Global on the EPO Technology Intelligence Platform (TIP), environment PROD |
| **Team** | *(names and student IDs)* |

The project follows the steps of the Project Work kick-off: data collection (Step 0), general description of the sector (Step 1), competitive landscape and PEST (Step 2), present and future value of the top firms (Steps 3–4), Magic Quadrant (Step 5) and recommendation to the client (Step 6).

## Status

| Step | Content | Notebook | Status |
|---|---|---|---|
| 0 | Data collection: sector query, cleaning, validation | `notebooks/00_step0_data_collection.ipynb` | done |
| 1 | General description of the sector | – | to do |
| 2 | Competitive landscape and PEST | `notebooks/02_step2_competitive_landscape.ipynb`, `docs/step2_pest.md` | code ready, to run on TIP (PROD) |
| 3–6 | Firm valuation, Magic Quadrant, recommendation | – | to do |

## Repository structure

```text
├── README.md
├── requirements.txt          Python packages used on TIP, with versions
├── config/
│   ├── sector.yaml           the sector definition: every choice of the query, with its reason
│   ├── validation_labels.csv           hand labels of 100 random families (ids + labels)
│   └── b63g8001_alone_labels.csv       hand labels of 50 applications added by B63G 8/001 alone
├── src/
│   ├── extract.py            SQL queries run on TIP (the "01_extract.py" of the kick-off structure)
│   └── clean.py              families, dates, truncation (the "02_clean.py" of the kick-off structure)
├── notebooks/
│   └── 00_step0_data_collection.ipynb  runs src/, diagnostics and validation of Step 0
├── docs/
│   └── appendix_step0.md     technical appendix of Step 0: choices, evidence, results, limitations
├── outputs/
│   ├── figures/              figures used in the deck
│   └── tables/               small result tables (e.g. step0_key_results.csv)
└── data/                     bulk PATSTAT extracts: NOT in the repository (see below)
```

The modules are named `extract.py` and `clean.py` instead of `01_extract.py` and `02_clean.py` because Python cannot import a module whose name starts with a digit.

## The sector definition in one line

> UD = (keywords ∪ keywords in context ∪ IPC ∪ CPC) \ exclusions

Same structure as the AI example of the course (notebook 01 §5). The lists are in `config/sector.yaml`; the evidence behind each choice is in `docs/appendix_step0.md`. Main numbers (PATSTAT PROD, November 2026): **21,993 applications**, **13,513 DOCDB families** of patents of invention with earliest priority 1990–2025; precision on 100 hand-labelled families **74%** (core) / **88%** (broad).

## How to run on TIP

1. Clone the repository in your TIP workspace (*File → New → Terminal*):
   ```bash
   git clone https://github.com/GabrieleChiave/internal_group_project_IM.git
   ```
2. Install the packages that are not pre-installed on TIP (from a notebook cell):
   ```python
   %pip install -r ../requirements.txt
   ```
3. Open `notebooks/00_step0_data_collection.ipynb` and run *Kernel → Restart Kernel and Run All Cells*. The PATSTAT environment is set in `config/sector.yaml` (`patstat_env`).
4. The notebook writes the bulk extracts to `data/step0/` and the figures and tables to `outputs/`. Its last cell checks that the run reproduces the numbers documented in the technical appendix.

**Reproducing Section 7.2 exactly.** The pool of marine patents is extracted with a `LIMIT` without ordering, so a new extraction gives a slightly different pool. The run documented in the appendix used `data/step0/pool_marine.csv`; without that file the notebook extracts a new pool and the numbers of Section 7.2 change slightly.

## Data policy

Following the kick-off (*"do not commit bulk PATSTAT extracts; commit the queries"*), the repository contains the queries (`src/`), the configuration and the hand labels (`config/`), and small result tables and figures (`outputs/`). The PATSTAT extracts in `data/` are excluded by `.gitignore`. No access credentials are stored in the repository.

## Conventions in the code

| Tag | Meaning |
|---|---|
| `[COURSE nb §x]` | code taken from the course notebook *nb* (repository [innovation-management-datascience26](https://github.com/graziasveva/innovation-management-datascience26)), section *x*, identical unless stated |
| `[COURSE nb §x, adapted]` | course code with a change, explained in the comment |
| `[OURS]` | code written by the team, with the reason in the comment |

## Use of generative AI

A generative-AI assistant (Claude, Anthropic) was used to draft code adapted from the course notebooks, to propose the first labels of the hand-labelled samples and to draft the technical appendix. Every label was reviewed and corrected by the team, and every number comes from the code run on TIP.
