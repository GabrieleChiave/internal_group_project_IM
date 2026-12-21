# Underwater drones · Patent landscape for Fincantieri

A patent-data study of the underwater drone sector (AUVs, ROVs, gliders and their equipment), built on PATSTAT, to answer one question for **Fincantieri**: *which emerging players should it buy or partner with?*

Project Work of **Team 39** · Innovation Management, A.Y. 2026/27 · Politecnico di Torino

---

## Question

An investment bank's client, **Fincantieri**, an established shipbuilder looking for growth, asks three questions about the underwater drone sector (kick-off of the Project Work):

1. How is the sector doing overall?
2. Which segments are growing, and which are fading?
3. Who are the emerging players to buy or partner with?

Our evidence is patent data: patents show where firms invest in R&D years before products and revenues appear.

## Overview

The project follows the six steps of the course Project Work. Each step is one Jupyter notebook that runs on the EPO Technology Intelligence Platform (TIP), reads its settings from a YAML file and saves its tables and figures in `outputs/`.

```
PATSTAT ──► 0 Data ──► 1 Sector ──► 2 Competitors ──► 3 Present score ─┐
                                        │                               ├──► 5 Magic Quadrant ──► 6 Recommendation
                                        └──── 40 firms ──► 4 Future score ┘
```

| Step | What it does |
|---|---|
| **0 · Data** | finds the patents of the sector with keywords and CPC/IPC codes, groups them into families, and checks the result on 100 families labelled by hand |
| **1 · Sector** | size and growth of the field, its technologies, where it happens, how much firms rely on patents |
| **2 · Competitors** | harmonises the applicant names, measures concentration, finds incumbents and entrants, growing subfields, PEST; picks the 40 firms to score |
| **3 · Present score** | how strong each firm's portfolio is today: volume, citations, grants, international protection |
| **4 · Future score** | how promising each firm's newest patents are, with a recipe learned on the past and tested on later years |
| **5 · Magic Quadrant** | places the firms on present × future score and checks how stable each position is |
| **6 · Recommendation** | picks the firm, analyses its competences (RTA, VRIO) and its fit with the client, and proposes the form of the deal |

## Results

- **1 · The sector grows fast and is open.** 1,244 new patent families in 2022, +21% a year since 2010 (all patents: +6%). No applicant dominates (HHI 92 out of 10,000), and Chinese applicants file 84% of the families of 2020–2022.
- **2 · The effort moves from the mechanics of the vehicle to its brain.** Autonomy and control, neural networks and image analysis gain share; manipulators, launch-and-recovery and mooring lose it.
- **Scoring.** 28 firms get both a present score (portfolio strength 2010–2018) and a future score (promise of their 2020–2022 families, tested on 2016–2019, where it finds highly cited families 1.32 times better than chance). The two axes agree little (Spearman 0.30), so the Magic Quadrant separates strong portfolios from promising ones; 21 of 28 positions are stable across 16 variants of the weights.
- **3 · Recommendation: an alliance with Saipem**, a stable *Visionary* on the Magic Quadrant (88% of the alternative weightings), strong in subsea works and already linked to the client (MoU 2024): co-development of a resident drone for critical underwater infrastructure and a joint offer to the Italian Navy. Exail, the only feasible firm small enough to buy, is being bought by Thales. Kongsberg Maritime is the second partner to watch. Fincantieri itself is not yet a player in the sector: 114 patent families in total, 1 in the sector.

<p align="center">
  <img src="outputs/figures/step6_quadrant_pick.png" width="640" alt="Magic Quadrant of the scored firms">
</p>

The full reasoning, the formulas and the checks are in the **[technical appendix](docs/technical_appendix.md)**; its PDF is part of the deck.

## Repository contents

```text
.
├── notebooks/        one notebook per step, already run on TIP with all outputs
├── src/              the code: PATSTAT queries and indicators, as functions
├── config/           the settings of each step and the hand-made inputs
├── outputs/
│   ├── figures/      all the figures (stepN_*.png)
│   └── tables/       all the result tables (stepN_*.csv)
├── docs/             technical appendix, PEST, references
├── tests/            unit tests of the indicators
├── run_all.py        one command that runs the notebooks 00 to 06 in order
├── make_sample.py    writes a small sample of every extract to data/sample/
└── requirements.txt  Python packages with pinned versions
```

**Notebooks** (`notebooks/`)

| File | Step |
|---|---|
| `00_step0_data_collection.ipynb` | builds and validates the set of patent families of the sector |
| `01_step1_general_description.ipynb` | describes the sector: growth, technologies, geography, protection |
| `02_step2_competitive_landscape.ipynb` | competitors, concentration, entrants, subfields, the 40 firms for Step 3 |
| `03_step3_present_score.ipynb` | present score of the firms |
| `04_step4_future_score.ipynb` | future score of the firms and its back-test at T = 2015 |
| `05_step5_magic_quadrant.ipynb` | Magic Quadrant and stability check |
| `06_step6_recommendation.ipynb` | choice of the partner, VRIO, fit with the client, deal, answers to the client |

**Code** (`src/`)

| File | Contents |
|---|---|
| `extract.py`, `clean.py` | Step 0: SQL queries of the sector, families, priority years, truncation |
| `landscape_step1.py` | Step 1: counts, growth rates, technology and country shares |
| `extract_step2.py`, `landscape_step2.py` | Step 2: applicant and CPC queries, name harmonisation, concentration, entry and exit, subfields, shortlist |
| `extract_step3.py`, `score.py` | Step 3: citation, grant and office queries; the four indicators and the ranking |
| `extract_step4.py`, `future.py` | Step 4: the ingredients known at publication, the target, the recipe and the firm score |
| `quadrant.py` | Step 5: the quadrant and its reading |
| `recommend.py` | Step 6: RTA, VRIO, fit with the client, overlap, freedom to operate |

**Settings and hand-made inputs** (`config/`)

| File | Contents |
|---|---|
| `step0.yaml` … `step6.yaml` | every parameter of each step, with the reason for each choice; `step0.yaml` is the sector definition and sets years and PATSTAT environment for all steps |
| `validation_labels.csv`, `b63g8001_alone_labels.csv` | families and applications labelled by hand to measure the precision of the search (Step 0) |
| `step2_owners.csv` | who owns whom, with a public source for each row (Step 2) |
| `step2_names_checked_by_hand.csv`, `step2_name_pair_labels.csv` | references used to choose and check the name harmonisation (Step 2) |

**Documents** (`docs/`)

| File | Contents |
|---|---|
| `technical_appendix.md` | the technical appendix of the deck: data construction, methods, checks, limits, team statements, references |
| `step2_pest.md` | PEST analysis with its sources |
| `references.md` | all the works cited, and the web sources of Step 6 |
| `data_dictionary.md` | the columns of every PATSTAT extract saved in `data/`; a sample of each is in `data/sample/` |

Each step also writes `outputs/tables/stepN_key_results.csv`, the list of the numbers it quotes.

## How to run

**Read the results.** Open any notebook on GitHub: they are saved with all their outputs. Each one starts with the question it answers and the answer in short.

**Run it again on TIP.**

1. In a TIP terminal, clone the repository (and, optionally, the course repository next to it, used only by one check in Step 2):
   ```bash
   git clone https://github.com/GabrieleChiave/internal_group_project_IM.git
   git clone https://github.com/graziasveva/innovation-management-datascience26.git   # optional
   ```
2. Install the missing packages from a notebook cell: `%pip install -r ../requirements.txt`
3. Run everything with one command from the repository folder:
   ```bash
   python run_all.py              # notebooks 00 to 06, in order, saved with their outputs
   python run_all.py --from 3     # only from Step 3 on, e.g. after changing a weight
   ```
   or open the notebooks and run them **in order, 00 to 06**, each with *Kernel → Restart Kernel and Run All Cells*. Later steps read the data saved by earlier ones in `data/` (created by the run, not stored in the repository; a small sample of each extract is in `data/sample/`, written by `python make_sample.py`; columns in `docs/data_dictionary.md`). Notebooks 05 and 06 make no PATSTAT query and run in seconds.

The PATSTAT environment is set in `config/step0.yaml` (`patstat_env: PROD`). All samples use a fixed seed, so a run on the same PATSTAT edition gives the same numbers.

**Change an assumption.** Every threshold, weight and list is in `config/`: change it and rerun the notebooks from that step on.

**Run the tests** (no PATSTAT connection needed):

```bash
pip install -r requirements.txt
python -m pytest tests/
```

## Notes

- **Data.** Bulk PATSTAT extracts are not committed (`data/` is in `.gitignore`); the repository holds the queries, the settings, the hand labels and the results. No credentials are stored.
- **Submitted version.** Tag `v1.0-submission`; its commit hash is on the title slide of the deck.

## Team

Chiaverina Gabriele (s360701) · Golkar Khouzani Negin (s359010) · Lanzoni Raiteri Maurizio (s353995) · Ulas Zeynep Sude (s364189)

The contribution of each member and the statement on the use of generative AI are in Section I of the [technical appendix](docs/technical_appendix.md).
