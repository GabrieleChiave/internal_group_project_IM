# Data dictionary

The notebooks save every PATSTAT extract as a CSV in `data/stepN/`, so a later run, or a later step, reads the file instead of querying PATSTAT again. These extracts are not in the repository (kick-off: "do not commit bulk PATSTAT extracts"). A small sample of each one is in `data/sample/`, written by `python make_sample.py`: 20 families drawn at random (seed 42), the same in every file that has a family id.

The queries are in `src/extract*.py`; the PATSTAT tables are named as in the PATSTAT Data Catalog (TLS201 applications, TLS206 persons, TLS207 person–application links, TLS211 publications, TLS212 citations, TLS215 citation categories, TLS224 CPC codes, TLS228 family citations).

Common columns:

| Column | Meaning |
|---|---|
| `docdb_family_id`, `unit_id` | DOCDB family id (TLS201). `unit_id` is the same id under the name the course code uses for the unit of analysis |
| `appln_id` | application id (TLS201) |
| `pat_publn_id` | publication id (TLS211) |
| `appln_auth` | office of the application, e.g. CN, EP, US, WO (TLS201) |
| `cpc` | CPC symbol with the blanks removed, e.g. `B63G8/001` (TLS224) |
| `year` | earliest priority year of the family, unless the file says otherwise |

## Step 0 · `data/step0/` (notebook 00)

**`ud_applications.csv`**: the applications found by the sector query (one row per application, all IPR types).

| Column | Meaning |
|---|---|
| `appln_nr`, `appln_kind`, `appln_filing_date` | application number, kind code and filing date (TLS201) |
| `ipr_type` | PI patent of invention, UM utility model, DP design (TLS201); only PI is kept for the families |
| `appln_filing_year`, `earliest_filing_year` | filing year of the application and earliest priority year of the application (TLS201) |
| `granted` | Y if the application was granted (TLS201) |
| `appln_title` | title in English (TLS202) |
| `by_keywords`, `by_context_keywords`, `by_ipc`, `by_cpc` | True if the application is found by that block of the query (`config/step0.yaml`) |
| `source` | `keywords only`, `classes only`, or `classes and keywords` |

**`ud_families.csv`**: the sector, one row per DOCDB family of patents of invention with priority year 1990–2025. This is the input of every later step.

| Column | Meaning |
|---|---|
| `year` | earliest priority year of the family |
| `n_applications` | applications in the family |
| `offices` | offices of its applications, separated by spaces |
| `title` | title of one of its applications |
| `by_*`, `source` | as above: a family is found by a block if any of its applications is |

**`b63g8001_alone_to_label.csv`**: the applications that only code B63G 8/001 would add, to label by hand (labels in `config/b63g8001_alone_labels.csv`).

| Column | Meaning |
|---|---|
| `has_unmanned_word` | True if title or abstract has a word such as "unmanned" or "autonomous" (named `has_context_word` in the file of the first run) |
| `appln_title`, `appln_abstract` | title and abstract (TLS202, TLS203) |
| `label`, `note` | empty here; the labels are in `config/` |

**`validation_sample_to_label.csv`**: the 100 families of the validation sample (seed 42), to label by hand; the labels are in `config/validation_labels.csv`. Columns as in `ud_families.csv`, plus `appln_abstract` and the empty `label`, `labeller`, `note`.

**`semantic_pool.csv`**: the pool of the recall check: families with a CPC code under the pool prefixes of `config/step0.yaml` and an English abstract, a fixed number per priority year (seed 42), whether the query finds them or not. `abstract` is the abstract of the first application (`appln_id`) of the family.

## Step 2 · `data/step2/` (notebook 02; also read by 03, 04, 06)

**`applicants_raw.csv`**: one row per family and applicant (TLS207 `applt_seq_nr > 0`).

| Column | Meaning |
|---|---|
| `psn_id`, `psn_name`, `psn_sector` | PATSTAT standardised name, its id and sector (COMPANY, UNIVERSITY, INDIVIDUAL, ...) (TLS206) |
| `ctry` | country of the applicant (TLS206 `person_ctry_code`), empty if missing |
| `han_name` | OECD HAN name, only to compare harmonisations (TLS206) |
| `appln_auth` | office of the application, to give a country to applicants that PATSTAT leaves without one |

**`family_cpc.csv`**: one row per family and CPC symbol of any of its applications.

**`first_patents.csv`**: `first_patent_year`, the earliest priority year of any patent, in any field, of each `psn_id` (entry year of the applicant into patenting).

**`first_word_counts.csv`**: `names`, how many PATSTAT names (all of PATSTAT) start with each `word`; used to decide which first words are generic (e.g. UNIVERSITY) and cannot identify a group.

**`client_check.csv`**: the families in all of PATSTAT of the client and of the companies checked with it (names matched by the patterns in `config/step2.yaml`), patents of invention 1990–2025: `psn_name`, `unit_id`, `year`.

**`client_check_cpc.csv`**: the CPC symbols of those families (`unit_id`, `cpc`).

## Step 3 · `data/step3/` (notebook 03)

**`family_members.csv`**: every application of the families of the sector, with `appln_kind`, `granted` and `earliest_publn_year` (TLS201).

**`family_citations.csv`**: pairs `citing_family` → `cited_family` (TLS228), for the families of the sector in the window of the present score (`config/step3.yaml`). The next five files cover the same families.

**`citing_family_years.csv`**: first publication year (`year`) of each citing family (9999 = unknown, dropped).

**`publications.csv`**: the publications (`pat_publn_id`) of each family (`cited_family`).

**`citations_received.csv`**: the citations received by those publications (TLS212).

| Column | Meaning |
|---|---|
| `citing_publn` | the citing publication |
| `citn_replenished`, `citn_id` | key of the citation in TLS212 (with `citing_publn`) |
| `citn_origin` | who added the citation: SEA search report, APP applicant, EXA examiner, ... |
| `cited_pat_publn_id` | the cited publication of the sector |

**`citing_publications.csv`**: office (`citing_office`, TLS211 `publn_auth`) and family (`citing_family`) of each citing publication.

**`citation_categories.csv`**: category of each citation (`citn_categ`: X, Y, A, I, ...; TLS215), same key as `citations_received.csv`.

## Step 4 · `data/step4/` (notebook 04; `member_dates` and `family_citations_all` also read by 06)

**`member_dates.csv`**: every application of the families with `appln_filing_date` and `earliest_publn_date` (TLS201), to count the offices filed by the first publication of the family.

**`inventors.csv`**: the inventors (`person_id`, TLS207 `invt_seq_nr > 0`) of each family.

**`family_publications.csv`**: the publications (`pat_publn_id`) of each family.

**`citations_made.csv`**: the references of those publications (TLS212): `citn_origin` as above, `cited_pat_publn_id` a cited patent (0 if none), `cited_npl_publn_id` a cited non-patent document (0 if none).

**`cited_cpc.csv`**: the CPC symbols of the cited patent publications.

**`family_citations_all.csv`**, **`citing_family_years_all.csv`**: as in Step 3, for all the families of the sector instead of the window of Step 3.

**`family_scores.csv`**: written by notebook 04, one row per family, read by notebook 06.

| Column | Meaning |
|---|---|
| `priority_year` | earliest priority year |
| `role` | `train` 2008–2012, `test` 2016–2019, `newest` 2020–2022 (`config/step4.yaml`), `history` for every other year |
| `cn_only` | True if the family was filed only in China |
| `recipe` | future score of the family, compared within its filing route (China only / elsewhere) |
| `recipe_one_pool` | the same score with all families compared together (check) |
| `fwd_t1` | citing families within 3 years of the priority year; empty where the 3 years are not yet in the data |
| `y` | the target: 1 if `fwd_t1` is above the 80th percentile of its priority year and above 0 (highly cited), else 0; empty where `fwd_t1` is |
