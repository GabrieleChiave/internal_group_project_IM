# Technical appendix · Step 0 · Data collection (working notes)

Team 39 · Underwater drones · client: Fincantieri.
Source of every number: `notebooks/00_step0_data_collection.ipynb`, final run on PATSTAT **PROD** (cell in brackets).
All numbers are from the run of 9 December 2026 on PROD (the reference run after the reproducibility fixes: fixed order of the rows, fixed seeds, deterministic pool); the last cell of the notebook checks that a new run reproduces them.

---

## A. Sector definition

**Scope.** Unmanned underwater vehicles (AUVs, ROVs, gliders, bio-inspired, hybrid and resident vehicles) and the equipment designed specifically for them (docking, launch and recovery, tether management, navigation and control). Out of scope: manned submarines and submersibles, torpedoes (CPC F42B 19), divers' equipment, swimming-pool cleaners, surface drones.

**Strategy.** Same structure as the course example on AI patents (notebook 01 §5, *AI = Keywords ∪ IPC ∪ CPC*):

> UD = (keywords ∪ keywords in context ∪ IPC ∪ CPC) \ exclusions

| Block | Content | Course reference | Why |
|---|---|---|---|
| Keywords | 22 terms in titles and abstracts (`LIKE '%term%'`, case-insensitive) | 01 §5.1–5.2, identical builders | specific enough to be used alone |
| Keywords in context | 9 ambiguous terms (*underwater vehicle*, *remotely operated vehicle*, *auv*, *uuv*…) accepted only with a context word (*unmanned*, *subsea*…) in title + abstract | ours, built on 01 §5.2 `keyword_condition` | too frequent in drone patents to drop, too ambiguous alone (manned submarines, land robots, "auv" inside other words) |
| IPC | B63C 11/42 | 01 §5.2 `query_by_ipc` | tethered, self-propelled underwater bodies (ROVs) |
| CPC | B63G 2008/00x, B63C 11/42, G05D 1/0692, G05D 2109/38 | 01 §5.2 `query_by_cpc` | indexing codes for unmanned underwater vessels; ROVs; depth / vehicle control of underwater vehicles |
| Exclusions | CPC E04H 4/16 | ours; `NOT IN` as in 02 §6.1 `_restrict` | swimming-pool cleaners described as "underwater robots" |

All the choices are in `config/step0.yaml` (kick-off: *"Config, not hard-coding"*).

**Counting rules** (kick-off, Step 0 "Clean"; same names as notebook 02 §1): unit = DOCDB family; year = earliest priority year; window 1990–2025; patents of invention only (`ipr_type = 'PI'`); last 3 years (2023–2025) flagged as incomplete (18-month publication lag), not read as a decline.

### Choices revised during the validation

| Choice | Evidence | Cell |
|---|---|---|
| "uuv" moved from keywords to keywords in context | 3 of the 6 false positives of the first labelled sample were Finnish patents matched only by "uuv" (Finnish words containing the string) | 6.2 (first sample) |
| "auv" must start a word (" auv", "(auv", "-auv") | as a substring it matched *Beauveria*, *mauvaises*, *sauvegarde* | 7.1 |
| B63G 8/001 removed as a stand-alone code | alone it adds 1,717 applications, only 26% (strict) / 32% (broad) drones in a labelled sample of 50, vs 74% / 88% for the query; unmanned families also carry B63G 2008/00x, kept | 4.3 (b) |
| 3 keywords added (*underwater cleaning robot*, *underwater working robot*, *underwater operated vehicle*) | phrases of drone families of the semantic pool that the query missed ("underwater robot" needs adjacent words) | 7.2–7.3 |
| No broader CPC code added | specificity screening of the 40 most frequent codes of the set: the most specific (B63G 8/001, 0.75) already fails the precision test | 4.3 (j) |

---

## B. Data extraction

**Where.** EPO Technology Intelligence Platform (TIP), PATSTAT Global, environment PROD (developed on TEST). Tables: `TLS201_APPLN` (applications, families, dates, IPR type), `TLS202_APPLN_TITLE`, `TLS203_APPLN_ABSTR` (titles and abstracts, with their language), `TLS209_APPLN_IPC`, `TLS224_APPLN_CPC` (classification).

**How** (`src/extract.py`, the *01_extract.py* of the kick-off structure):

1. Each block is one SQLAlchemy query returning `appln_id`s (course builders of notebook 01 §5.2: `keyword_condition`, `symbol_prefix_condition`, `query_by_keywords`, `query_by_ipc`, `query_by_cpc`; our `context_keyword_condition`).
   - Keywords: `LIKE '%term%'` on the lower-cased title and abstract.
   - Keywords in context: term AND context word, searched in title + abstract concatenated, with a leading blank so that an acronym at the start of the title is found (`" auv"`).
   - Classes: symbol with blanks removed, matched by prefix.
2. The four blocks are combined in the database with a SQL `UNION` (notebook 01 §5.6) and joined back to `TLS201_APPLN` for the details; the excluded applications are removed with `NOT IN` (as the `_restrict` filter of notebook 02 §6.1, negated).
3. Downloads of details for long lists of ids are run in chunks of 5,000 ids (loop of notebook 11, "first patent ever").
4. `sector_family_ids(db, cfg)` returns the `docdb_family_id`s of the sector in the same form as the function of notebook 02 §2.1, so Steps 1 and 2 reuse exactly this definition.

**Only the queries are committed** (kick-off: *"do not commit bulk PATSTAT extracts; commit the queries"*): the extracts are written to `data/`, which is not in the repository.

**Test.** The query logic was tested on a small fake PATSTAT (sqlite, same table and column names) with constructed cases: drone titles in; pool cleaner with E04H 4/16 excluded; B63G 8/001 alone out; B63G 2008/004 in; "uuv" inside Finnish words without a marine word out; "auv" inside other words (*Beauveria*, *mauvaises*) out; a title starting with "AUV" in.

## B2. Cleaning: from applications to families

`src/clean.py` (the *02_clean.py* of the kick-off structure) applies the rules of notebook 02 (`family_scope`, §6.1) in pandas to the applications found by the query:

| Rule (kick-off, Step 0 "Clean") | Implementation | Course reference |
|---|---|---|
| Patents of invention only | `ipr_type == "PI"`: utility models (UM) and designs (DP) removed | 02 §6.1 |
| Unit of analysis: DOCDB family | one row per `docdb_family_id` | 02 §2, §6.1 |
| Time: earliest priority year | family year = min `earliest_filing_year` of its applications | 02 §3 |
| Window | families with year in 1990–2025 | 02 §6.1 (`having`) |
| Truncation | last complete year = 2025 − 3 = 2022; 2023–2025 shaded in the figures, not read as a decline | 02 §1, §6.3 |
| Applicants | harmonised in Step 2 (cleanco + brand key, containment and ownership facts; tested on the gold standard), where they are downloaded | 11 §2, 10 §7 |

Each family keeps the flags of the blocks that found it (a family is found by a block if any of its applications is) and a `source` label: *classes and keywords*, *classes only*, *keywords only*.

**Difference with Step 1.** Here the families are built from the applications **found by the query**; notebook 02 starts from the same family ids and works on the **complete** families (all their applications, also those the query did not match). Family counts are therefore the same, application counts in Step 1 are higher.

**Test.** On a random set of 3,000 applications, the functions return exactly the same tables as the code of the draft notebook (`pandas.testing.assert_frame_equal`).

## C. What the query finds, and why each choice (diagnostics)

Notebook Sections 3–5.

**Size and contribution of the blocks** (cell 3.1; table `outputs/tables/step0_block_contribution.csv`)

| Block | Applications | Found only by this block | Removed by exclusions |
|---|---|---|---|
| Keywords | 14,631 | 9,315 | 115 |
| Keywords in context | 6,653 | 1,809 | 2 |
| IPC | 851 | 162 | 2 |
| CPC | 7,926 | 4,673 | 198 |
| **Union** | 22,276 | – | 283 |

Final set: **21,993 applications** in 17,640 DOCDB families (all IPR types, all years). Patents of invention: 18,496 applications in 14,164 families; utility models removed: 3,467 applications; designs: 30 (cell 3.2). After the window 1990–2025: **13,513 families** (Section 5), found by keywords only 9,546 (71%), by classes only 2,133 (16%), by both 1,834 (14%).

**Evidence behind each choice** (cells 4 a–j)

| Cell | Finding | Decision |
|---|---|---|
| (a) | "Classes only" applications come mostly from B63G 2008/00x (3,894), then B63C 11/42 (463), G05D 1/0692 (316), G05D 2109/38 (75); 162 from the IPC code only | every code contributes: all kept |
| (b) | B63G 8/001 alone adds 1,717 applications, 238 of them with an "unmanned" word; labelled sample of 50: 26% drones (strict), 32% (broad) → it would add ≈450–550 drones and ≈1,200 false positives | removed (precision far below the query's 74% / 88%) |
| (c) | Main CPC groups of "keywords only" patents: B63C 11, B63G 8, G05D 1, G01C 21, B63H 1, G06N 3, G01S 15, B25J…: navigation, AI and robotics groups shared with non-underwater technologies | no further code added: these groups are generic |
| (d) | The largest keyword is *underwater robot* (5,162 keywords-only applications, 4,495 found by no other term); 80% of keywords-only patents are filed in China | keywords kept; CN dominance noted for Step 1 |
| (e) | Random titles of *underwater robot*: hull-cleaning, inspection, bionic fish, navigation of underwater robots | the term is relevant: kept |
| (f) | Possible noise among keyword hits: 10 swimming-pool, 26 aquarium (robot fish games), 3 toy applications | too few to justify an exclusion |
| (g) | 290 families (2%) are co-classified in renewable/ocean energy: AUV charging and resident vehicles (in scope) mixed with offshore foundations (out of scope) | no energy exclusion |
| (j) | Specificity of the 40 most frequent CPC codes outside the query (share of all PATSTAT applications with the code already in our set): B63G 8/001 0.75, B63G 8/16 0.60, B63G 8/14 0.54, B63B 2027/165 0.53…; generic codes (G05D 1/10, G01C 21, B25J 11, Y02A) below 0.12 | class block not widened: the most specific code already fails test (b), and what a code adds alone is less relevant than what the query already finds |

## D. Languages of titles and abstracts

PATSTAT stores one title and one abstract per application, in English when available (notebook 10 §5). English keywords cannot find text in other languages; CPC codes are language-independent (10 §4); a family is found if any of its applications is found (10 §5).

| Finding | Cell |
|---|---|
| China: 10,788 of 10,789 applications have English text; US, WO, EP, GB, AU, CA all English | (h) |
| Non-English text is concentrated in DE (190 of 241 applications), JP (87 Japanese + 40 without text, of 454), KR (48 of 841) | (h) |
| Among applications found by the classes, the keywords also find 39% of the English ones and ≈0% of those in any other language | (h) |
| The family level recovers part of them: share of non-English applications whose family is also found by the keywords: DE 24%, JP 47%, KR 42%, IT 34% | (h2) |
| Families with no English application among those found: 115 of 14,164 (0.8%), present only thanks to the codes | (h2) |

**Estimate of the loss.** With a recall of the class block of about 30% (Section 6), the families that exist only in other languages are ≈115 / 0.3 ≈ 380, of which ≈270 are missed: **≈2% of the sector**, mostly single-office national filings (DE, JP, KR, a few IT). Accepted and declared: it does not change the picture of the sector nor the set of main competitors (who also file at EP, WO or US); it may slightly under-represent Germany, Japan and Korea in the geography of Step 1. A first, model-based estimate by office (≈5,900 applications) was dropped: with few English applications per office its correction factor was unstable (×23 for DE) and it ignored the family level.

## E. Validation A · hand-labelled sample (notebook Section 6)

**Design.** 100 families drawn at random from the query (seed 42), labelled by four team members (about 25 each), read on title and abstract (English abstract when available; families without abstract labelled from the title and, when needed, from the full text on Espacenet). Three levels (ours; the course uses a binary truth, notebook 21 §9): **2** core (an unmanned underwater vehicle or a component specifically designed for one), **1** uses a UUV (a system in which a UUV plays a substantial role), **0** not relevant. Binary truths: strict = label 2, broad = label ≥ 1. Evaluated with `evaluate_query` of notebook 21 §9.4. Because the sample is drawn from the query, only the **precision** of the query is measured here; its recall is checked in Section F.

**Results**: labels 74 × 2, 14 × 1, 12 × 0.

| Query | Precision strict | Precision broad | Recall in the sample (strict) |
|---|---|---|---|
| **Our query (union)** | **74% (±9%)** | **88% (±6%)** | – |
| Text blocks (keywords or in context) | 74% | 91% | 85% |
| Classes (IPC or CPC) | 82% | 86% | 31% |

(±: 95% margin, normal approximation, n = 100.) Reading: the keywords carry most of the recall (they find 85% of the core families of the sample; the classes alone 31%); both blocks have similar precision, so neither degrades the query. The 12 "not relevant" families are manned vehicles or torpedoes, connectors, beacons and pipeline equipment, antifouling materials, a generic monitoring apparatus and a platform to detect underwater vehicles (the drone is the target, not part of the invention); no single pattern large enough for a further exclusion.

**Second labelled sample.** 50 applications added by B63G 8/001 alone: 26% / 32% drones (Section C, cell b).

## F. Validation B · semantic check with Patent SBERT (notebook Section 7)

Model: Patent SBERT-adapt-ub (Ascione & Sterzi, 2024), as in notebooks 01 §6 and 21 §9; English abstracts only (the model is trained on English patent text).

| Check | Method (course reference) | Result |
|---|---|---|
| 7.1 False positives | 5,928 families of the set (sample of 6,000, English abstract) ranked by cosine similarity to a textual description of the sector (01 §6) | mean similarity ordered as the precision of the blocks; the bottom of the ranking showed the "auv"-inside-other-words errors, fixed in the configuration |
| 7.1 Similarity by hand label | histograms by label (21 §9.3) | mean similarity 0.78 for core (2), 0.74 for uses-a-UUV (1), 0.64 for not relevant (0), with overlap: the similarity underrates patents on materials and components, so it is used as a check, not as a filter |
| 7.2 Missed patents | pool of 3,900 English-abstract families of neighbouring marine CPC groups (B63C 11, B63G 8, B63B 22/27/59, B63H; 300 per year 2010–2022, drawn with the fixed seed from all the families of each year), scored by the highest similarity to the 73 core families of the sample with an abstract (21 §9.1–9.4) | 325 pool families are in our query; the semantic query of the same size agrees with ours at 0.468 (precision = recall = F1); 173 families found only by similarity |
| 7.3 Recall gap | phrases of the pool families outside the query | *underwater cleaning robot*, *underwater working robot*, *underwater operated vehicle* → added as keywords; the remaining misses use heterogeneous phrasing |

**Reproducibility.** The course builds the pool from the first rows of an unordered query (`LIMIT`), which change from run to run; a first version of our notebook did the same, and the 7.2 numbers moved slightly between runs (0.474 / 171 on 7 Dec, 0.480 / 169 on 9 Dec). The notebook now reads all the ids of each year, sorts them and draws the sample with the fixed seed; it also picks the abstract of each family in a fixed way (English, lowest `appln_id`) and sorts every downloaded table. A new extraction, even in a new workspace, gives the same pool and the same numbers (saved in `data/step0/semantic_pool.csv`). The check of Section 8 keeps a tolerance of ±0.005 and ±2 on the two 7.2 numbers only, for floating-point differences of the language model between machines. The conclusion (about half agreement) does not change.

## G. Limitations

- **Precision** 74% (strict) / 88% (broad) on 100 families: about one family in four is outside the core of the sector; ±9 percentage points of sampling error.
- **Recall** is not measured exactly (no complete ground truth); evidence: the semantic pool check (F) and the language analysis (D). Indicative recall of the text blocks on core families: 85% in the sample.
- **Languages**: ≈2% of the families (single-office filings in DE, JP, KR, a few IT) are probably missed; Germany, Japan and Korea may be slightly under-represented in Step 1.
- **Scope**: torpedoes (F42B 19) are out of scope by definition: part of the underwater portfolio of the client (WASS, acquired in January 2025) is therefore not in the set.
- **Classification lag**: recent filings may not yet carry the CPC indexing codes; the keywords cover them.
- **Truncation**: 2023–2025 incomplete (shaded), not read as a decline.

## H. Use of generative AI

A generative-AI assistant (Claude, Anthropic) was used to draft code adapted from the course notebooks, to propose the first labels of the hand-labelled samples, and to draft this appendix. Four team members reviewed about 25 proposed labels each and changed 5 of the 100 (families 46727414, 50704799, 64273644, 75995298, 80874034); every number comes from the code run on TIP.
