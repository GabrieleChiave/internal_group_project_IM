# Underwater drones · Patent landscape for Fincantieri

**Innovation Management · A.Y. 2026/27 · Politecnico di Torino** · Project Work · **Team 39**

| | |
|---|---|
| **Sector** | Underwater drones: unmanned underwater vehicles (AUVs, ROVs, gliders, bio-inspired and resident vehicles) and the equipment designed for them |
| **Client** | Fincantieri |
| **Data** | PATSTAT Global on the EPO Technology Intelligence Platform (TIP), environment PROD (runs of 27 November – 9 December 2026) |
| **Team** | Chiaverina Gabriele (s360701) · Golkar Khouzani Negin (s359010) · Lanzoni Raiteri Maurizio (s353995) · Ulas Zeynep Sude (s364189) |
| **Submitted version** | tag `v1.0-submission` (commit hash on the title slide of the deck) |

## The client's three questions and our answers

The kick-off asks three questions for the client. Every number below is in `outputs/tables/` and comes from the notebooks run on TIP.

| Question | Answer | Where |
|---|---|---|
| 1. How is the sector doing overall? | Growing fast: 122 families in 2010, 1,244 in 2022 (+21% a year, against +6% for all patents), and younger than patenting in general. Unconcentrated and fragmented (HHI 92 out of 10,000, CR4 16%), with China filing 84% of the 2020–2022 families. Part of the field is secret (defence): patents show only part of it. | Steps 1–2, `step1_key_results.csv`, `step2_key_results.csv` |
| 2. Which segments are growing, and which are fading? | Gaining share (CPC main groups): control of position or course of vehicles (G05D1), neural networks (G06N3), hull structure (B63B3), computer-aided design (G06F30), image analysis (G06T7). Losing share: hull protection and cleaning (B63B59), manipulators (B25J11, B25J9), loading and handling equipment (B63B27), towing and anchoring (B63B21). Over 20 years (Innovation Maturity Matrix): the effort moves from ROV intervention (manipulators, launch and recovery, oil and gas: mature) to autonomy, perception, energy and underwater communication (the youngest groups). | Step 2, `step2_key_results.csv` |
| 3. Who are the emerging players to buy or partner with? | Ally with Saipem, a Visionary on the quadrant (merging with Subsea 7 into Saipem7): an alliance with co-development of a resident drone for critical underwater infrastructure. The only feasible firm with a solid future score small enough to buy, Exail, is being bought by Thales. Second partner to watch: Kongsberg Maritime (variant branch). | Steps 5–6, `step6_key_results.csv` |

## Pipeline

Each step is a notebook in `notebooks/` that reads its parameters from `config/stepN.yaml`, calls the functions in `src/` and writes figures and tables to `outputs/`. The technical appendix of each step is in `docs/`; all the works cited are in `docs/references.md`.

| Step | Content | Notebook | Config | Code in `src/` | Appendix |
|---|---|---|---|---|---|
| 0 | Data collection: sector query, cleaning, validation | `00_step0_data_collection` | `step0.yaml` | `extract.py`, `clean.py` | `appendix_step0.md` |
| 1 | General description of the sector | `01_step1_general_description` | `step1.yaml` | `landscape_step1.py` | `appendix_step1.md` |
| 2 | Competitive landscape and PEST | `02_step2_competitive_landscape` | `step2.yaml` | `extract_step2.py`, `landscape_step2.py` | `appendix_step2.md`, `step2_pest.md` |
| 3 | Present score of the top firms | `03_step3_present_score` | `step3.yaml` | `extract_step3.py`, `score.py` | `appendix_step3.md` |
| 4 | Future score (our algorithm) and its backtest | `04_step4_future_score` | `step4.yaml` | `extract_step4.py`, `future.py` | `appendix_step4.md` |
| 5 | Magic Quadrant | `05_step5_magic_quadrant` | `step5.yaml` | `quadrant.py` | `appendix_step5.md` |
| 6 | Strategic analysis and recommendation | `06_step6_recommendation` | `step6.yaml` | `recommend.py` | `appendix_step6.md` |

`config/step0.yaml` is the sector definition (the `config/sector.yaml` of the kick-off structure): the window, the family year, the truncation and the patent type set there are used by every step. The modules are named `extract.py` and `clean.py` instead of `01_extract.py` and `02_clean.py` because Python cannot import a module whose name starts with a digit.

## Repository structure

```text
├── README.md
├── requirements.txt          Python packages used on TIP, with versions
├── config/
│   ├── step0.yaml … step6.yaml         parameters of each step, every choice with its reason
│   ├── validation_labels.csv           hand labels of 100 random families (Step 0)
│   ├── b63g8001_alone_labels.csv       hand labels of 50 applications added by B63G 8/001 alone (Step 0)
│   ├── step2_owners.csv                who owns whom, with sources (Step 2, names)
│   ├── step2_names_checked_by_hand.csv names merged by hand in the first version (Step 2, reference of 3.1)
│   └── step2_name_pair_labels.csv      100 merged pairs labelled by hand (Step 2, precision of 3.3)
├── src/                      SQL queries run on TIP and the indicators, as functions (see the table above)
├── notebooks/                one notebook per step, run on TIP with all outputs
├── tests/                    unit tests of the indicators (no PATSTAT connection needed)
├── docs/                     technical appendix of each step, PEST analysis, references.md (all works cited)
├── outputs/
│   ├── figures/              figures used in the deck
│   └── tables/               result tables; stepN_key_results.csv = the numbers quoted in the deck
└── data/                     bulk PATSTAT extracts: NOT in the repository (see "Data policy")
```

## How to run on TIP

1. Open a terminal in your TIP workspace (*File → New → Terminal*) and clone this repository. To also run the check of the name-cleaning methods on the course gold standard (Step 2, cell 3.1), clone the course repository **next to it**, in the same folder:
   ```bash
   git clone https://github.com/GabrieleChiave/internal_group_project_IM.git
   git clone https://github.com/graziasveva/innovation-management-datascience26.git   # optional, Step 2 cell 3.1
   ```
   Without the course repository, that cell prints a message and the rest of Step 2 runs unchanged.
2. Install the packages that are not pre-installed on TIP (from a notebook cell):
   ```python
   %pip install -r ../requirements.txt
   ```
3. Run the notebooks **in order, 00 to 06**, each with *Kernel → Restart Kernel and Run All Cells*. The PATSTAT environment is set in `config/step0.yaml` (`patstat_env: PROD`). The order matters because later steps read the extracts and tables written by earlier ones:

   | Notebook | Reads | Writes |
   |---|---|---|
   | 00 | PATSTAT | `data/step0/` (sector families), Step 0 tables and figures |
   | 01 | PATSTAT, `config/step0.yaml` | Step 1 tables and figures |
   | 02 | `data/step0/`, PATSTAT | `data/step2/` (applicants, CPC codes), `outputs/tables/step2_shortlist_for_step3.csv` |
   | 03 | `data/step0/`, `data/step2/`, the shortlist, PATSTAT | `data/step3/`, `outputs/tables/step3_present_score.csv`, `step3_robustness.csv` |
   | 04 | `data/step2/`, the shortlist, Step 3 table, PATSTAT | `data/step4/` (incl. `family_scores.csv`), `outputs/tables/step4_future_score.csv` |
   | 05 | the tables of Steps 2–4 only (no query) | `outputs/tables/step5_quadrant.csv`, quadrant figures |
   | 06 | the tables of Steps 1–5, `data/step2/`, `data/step4/` (no query) | Step 6 tables and figures |

4. **Check of the run.** Each notebook saves the numbers it quotes in `outputs/tables/stepN_key_results.csv`; the last cell of notebook 00 compares a new run with the numbers documented in the technical appendix and prints `OK` for each, and notebook 06 checks that it reproduces the future scores of Step 4. All the samples are drawn with the fixed seed of `config/step0.yaml` (`random_state: 42`), from ids sorted beforehand: a new run on the same PATSTAT edition gives the same numbers.

## Tests

The indicators of Steps 0 and 2–6 (families and truncation, harmonisation of the applicant names, HHI, CR4, Gini, cohort-normalised citations, success, globalization, RRF, originality, new CPC pairs, the target of Step 4, the quadrant, RTA, fit with the client, VRIO counts, exploration, overlap, freedom-to-operate screen) are tested on small tables whose result can be computed by hand. The tests need no PATSTAT connection and run on TIP or on any computer, from the repository folder:

```bash
pip install -r requirements.txt
python -m pytest tests/
```

## Data policy

Following the kick-off (*"do not commit bulk PATSTAT extracts; commit the queries"*), the repository contains the queries (`src/`), the configuration and the hand labels (`config/`), and the result tables and figures (`outputs/`). The PATSTAT extracts in `data/` are excluded by `.gitignore` and are rebuilt by running the notebooks. No access credentials are stored in the repository.

## Conventions in the code

| Tag | Meaning |
|---|---|
| `[COURSE nb §x]` | code taken from the course notebook *nb* (repository [innovation-management-datascience26](https://github.com/graziasveva/innovation-management-datascience26)), section *x*, identical unless stated |
| `[COURSE nb §x, adapted]` | course code with a change, explained in the comment |
| `[OURS]` | code written by the team, with the reason in the comment |

## Submission

The version submitted is tagged `v1.0-submission`; its commit hash goes on the title slide of the deck (kick-off, "Submission deadline"). To create the tag on the final commit of `main`:

```bash
git tag -a v1.0-submission -m "Team 39 · Underwater drones · submission"
git push origin v1.0-submission
git rev-parse v1.0-submission^{commit}     # the commit hash for the deck
```

## Use of generative AI

A generative-AI assistant (Claude, Anthropic) was used to draft code adapted from the course notebooks, to propose the first labels of the hand-labelled samples, to draft the technical appendix and to review the repository. Every label was reviewed and corrected by the team, and every number comes from the code run on TIP.
