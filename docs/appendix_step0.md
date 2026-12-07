# Technical appendix · Step 0 · Data collection (working notes)

Team 39 · Underwater drones · client: Fincantieri.
Source of every number: `notebooks/00_step0_data_collection.ipynb`, final run on PATSTAT **PROD** (cell in brackets).
Numbers marked *(to confirm)* come from the last draft run and are confirmed by the final Restart & Run All.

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

All the choices are in `config/sector.yaml` (kick-off: *"Config, not hard-coding"*).

**Counting rules** (kick-off, Step 0 "Clean"; same names as notebook 02 §1): unit = DOCDB family; year = earliest priority year; window 1990–2025; patents of invention only (`ipr_type = 'PI'`); last 3 years (2023–2025) flagged as incomplete (18-month publication lag), not read as a decline.

### Choices revised during the validation

| Choice | Evidence | Cell |
|---|---|---|
| "uuv" moved from keywords to keywords in context | 3 of the 6 false positives of the first labelled sample were Finnish patents matched only by "uuv" (Finnish words containing the string) | 6.2 (first sample) |
| "auv" must start a word (" auv", "(auv", "-auv") | as a substring it matched *Beauveria*, *mauvaises*, *sauvegarde* | 7.1 |
| B63G 8/001 removed as a stand-alone code | alone it adds 1,717 applications, only 26% (strict) / 32% (broad) drones in a labelled sample of 50, vs 77% / 90% for the query *(to confirm)*; unmanned families also carry B63G 2008/00x, kept | 4.3 (b) |
| 3 keywords added (*underwater cleaning robot*, *underwater working robot*, *underwater operated vehicle*) | phrases of drone families of the semantic pool that the query missed ("underwater robot" needs adjacent words) | 7.2–7.3 |
| No broader CPC code added | specificity screening of the 40 most frequent codes of the set: the most specific (B63G 8/001, 0.75) already fails the precision test | 4.3 (j) |

---

## B. Data extraction
*(filled at step 2)*

## C. Diagnostics of the query
*(filled at step 4)*

## D. Languages
*(filled at step 4)*

## E. Validation A · hand-labelled sample
*(filled at step 4)*

## F. Validation B · semantic check (Patent SBERT)
*(filled at step 4)*

## G. Limitations
*(filled at step 4)*

## H. Use of generative AI
*(filled at step 4)*
