---
title: "Technical appendix · Underwater drones · Patent landscape for Fincantieri"
subtitle: "Innovation Management · A.Y. 2026/27 · Politecnico di Torino · Project Work · Team 39"
---

**Team 39** · Chiaverina Gabriele (s360701) · Golkar Khouzani Negin (s359010) · Lanzoni Raiteri Maurizio (s353995) · Ulas Zeynep Sude (s364189)\
**Repository** <https://github.com/polito-IM26/im26-pw-team-39.git> · tag `v1.0-submission`, commit [hash]\
**Data** PATSTAT Global on the EPO Technology Intelligence Platform (TIP), environment PROD, runs of 20 December 2026.

This appendix holds what the deck does not show: how the data were built, the formulas and thresholds, why each choice was made, the checks of robustness, and the limits. Every number comes from a notebook of the repository and is saved in `outputs/tables/stepN_key_results.csv`.

| Part of the deck | Appendix section | Notebook |
|---|---|---|
| Landscape: field, growth, technologies, protection | A, B | 00, 01 |
| Competition: geography, players, segments, PEST | C | 02 |
| Quadrant: shortlist, present score, future score, quadrant | D, E, F | 03, 04, 05 |
| Recommendation: candidates, competences, VRIO, fit, deal, risks | G | 06 |

# A. Data construction (Step 0)

## A.1 Sector definition

**Scope.** Unmanned underwater vehicles (AUVs, ROVs, bio-inspired, hybrid vehicles) and the equipment designed for them (docking, launch and recovery, tether management, navigation and control). Out of scope: manned submarines, torpedoes (CPC F42B 19), divers' equipment, swimming-pool cleaners, surface drones.

**Query**: UD = (keywords ∪ keywords in context ∪ IPC ∪ CPC) \\ exclusions. All terms and codes are in `config/step0.yaml`.

| Block | Content | Applications | Only this block |
|---|---|---|---|
| Keywords | 22 terms in titles and abstracts | 14,631 | 9,315 |
| Keywords in context | 9 ambiguous terms (*underwater vehicle*, *auv*, *uuv*…) accepted only with a context word (*unmanned*, *subsea*…) | 6,653 | 1,809 |
| IPC | B63C 11/42 (tethered self-propelled underwater bodies) | 851 | 162 |
| CPC | B63G 2008/00x, B63C 11/42, G05D 1/0692, G05D 2109/38 | 7,926 | 4,673 |
| Exclusion | CPC E04H 4/16 (pool cleaners) | −283 | |

**Counting rules**: unit = DOCDB family; year = earliest priority year; window 1990–2025; patents of invention only (`ipr_type = 'PI'`); last complete year 2022 (18-month publication lag; 2023–2025 shaded, never read as a decline). Result: 21,993 applications → **13,513 families**, found by keywords only (71%), classes only (16%), both (14%).

**Choices revised by the validation.** "uuv" moved to keywords in context (3 of 6 false positives of the first sample were Finnish words); "auv" must start a word (it matched *Beauveria*, *sauvegarde*); B63G 8/001 dropped as a stand-alone code (alone it adds 1,717 applications, only 26% drones in a labelled sample of 50); three keywords added from the semantic check (*underwater cleaning robot*, *underwater working robot*, *underwater operated vehicle*); no broader CPC code added (the most specific candidate code already fails the precision test).

![Figure 1. Families of the sector per earliest priority year, by the block that found them. Keywords carry most of the growth; 2023–2025 (shaded) are incomplete because of the publication lag.](../outputs/figures/step0_families_per_year.png)

## A.2 Extraction and cleaning

Queries in `src/extract.py`, combined with a SQL `UNION` and filtered with `NOT IN` for the exclusion; long id lists downloaded in chunks of 5,000. `src/clean.py` applies the counting rules of the course (patents of invention, family, priority year, window). Only the queries are committed; extracts go to `data/` (excluded by `.gitignore`). The query logic was unit-tested on a small fake PATSTAT (sqlite) with constructed cases, and the cleaning functions reproduce the draft notebook exactly on 3,000 random applications.

## A.3 Validation

**Precision on a hand-labelled sample.** 100 families drawn at random (seed 42), about 25 labelled by each member on title and abstract, three levels: 2 core (a UUV or a component designed for one), 1 uses a UUV, 0 not relevant. Labels: 74 × 2, 14 × 1, 12 × 0.

| | Precision strict (label 2) | Precision broad (label ≥ 1) | Recall in the sample (strict) |
|---|---|---|---|
| **Query** | **74% (±9%)** | **88% (±6%)** | – |
| Text blocks | 74% | 91% | 85% |
| Class blocks | 82% | 86% | 31% |

± is the 95% margin (normal approximation, n = 100). The keywords carry the recall; both blocks have similar precision. The 12 non-relevant families have no common pattern large enough for a further exclusion.

**Semantic check (Patent SBERT-adapt-ub; Ascione & Sterzi, 2024).** 

(i) Similarity to a description of the sector separates the hand labels (mean 0.78 core, 0.74 uses, 0.64 not relevant) but with overlap: used as a check, not a filter. 

(ii) Recall: a pool of 3,900 English-abstract families of neighbouring marine CPC groups (300 a year, 2010–2022, fixed seed) scored by similarity to the 73 core families of the sample; a semantic query of the same size agrees with ours at F1 0.468; its phrases gave the three added keywords. 

A random selection of the same size would agree with ours at about 0.08 (325 of 3,900 families): 0.468 is about six times better than chance. Full agreement is not expected, because the semantic query reads only English abstracts and judges similarity to a sample of 73 families. We use it to find what our query misses, not as a measure of recall.

**Reproducibility of the pool:** we read all ids of each year of the pool, sort them and sample with the fixed seed.

![Figure 2. Similarity of the hand-labelled families to the description of the sector (Patent SBERT). Core families score higher, but the labels overlap: similarity is a check, not a filter.](../outputs/figures/step0_similarity_by_label.png)

**Languages.** PATSTAT keeps one title and abstract per application, in English when available. Families with no English text are found only by the codes; we estimate that about 270 families (≈2% of the sector), mostly single-office filings in Germany, Japan and Korea, are missed. Accepted and declared.

## A.4 Data pipeline (all steps)

Every PATSTAT query is a function in `src/` (SQLAlchemy on the TIP PATSTAT client).

| Step | PATSTAT tables read | Extracts saved in `data/` | Main results in `outputs/tables/` |
|---|---|---|---|
| 0 Data | TLS201 applications, TLS202 titles, TLS203 abstracts, TLS209 IPC, TLS224 CPC | `step0/`: `ud_applications`, `ud_families`, `validation_sample_to_label`, `b63g8001_alone_to_label`, `semantic_pool` | `step0_*`: blocks, families per year, validation, semantic check |
| 1 Sector | TLS201, TLS206 persons, TLS207 person–application links, TLS224, TLS230 and TLS901 WIPO fields | none (aggregate counts only) | `step1_*`: growth, CPC and WIPO mix, offices, countries, appropriability |
| 2 Competitors | TLS201, TLS206, TLS207, TLS224 | `step2/`: `applicants_raw`, `family_cpc`, `first_patents`, `first_word_counts`, `client_check`, `client_check_cpc` | `step2_*`: applicant names, concentration, top applicants, entry and exit, subfields, shortlist of 40 firms |
| 3 Present score | TLS201, TLS211 publications, TLS212 citations, TLS215 citation categories, TLS228 family citations | `step3/`: `family_members`, `publications`, `family_citations`, `citations_received`, `citing_publications`, `citing_family_years`, `citation_categories` | `step3_*`: indicators, ranking, robustness |
| 4 Future score | TLS201, TLS207, TLS211, TLS212, TLS224 | `step4/`: `member_dates`, `inventors`, `family_publications`, `citations_made`, `cited_cpc`, `family_citations_all`, `citing_family_years_all`, `family_scores` | `step4_*`: ingredients, recipe, test, firm scores |
| 5 Quadrant | none (reads Steps 2–4) | none | `step5_quadrant`, `step5_robustness` |
| 6 Recommendation | none (reads Steps 1–5 and the extracts of Steps 2 and 4) | none | `step6_*`: candidates, RTA, VRIO, fit, AS-IS → TO-BE, overlap |

Each step also writes `stepN_key_results.csv`, the numbers it quotes; the deck and this appendix take their numbers from those files.

# B. General description (Step 1)

**Measures.** Families and applications per year; growth against all patents and three comparison fields selected by CPC only (flying drones B64U/B64C 2201, surface drones B63B 2035/006–008, ships B63); CPC subclass and WIPO sector mix with **fractional counting** (a family with *k* subclasses counts 1/*k* in each); filing offices and applicant countries; appropriability indicators.

| 2010 → 2022, families | Underwater drones | All patents | Ships | Flying drones | Surface drones |
|---|---|---|---|---|---|
| CAGR | **+21.3%** | +6.2% | +9.5% | +25.7% | +29.9% |

The comparison fields answer two questions: is the sector growing only because patenting grows (all patents), and is it growing faster than the industry of the client (ships)? Flying and surface drones are the neighbouring drone sectors of the project. Underwater drones grow more than three times faster than patenting as a whole and twice as fast as ships: they are part of a general boom of drone technologies, in which flying and surface drones grow even faster (surface drones from a very small base).

![Figure 3. Growth since 2010 of the sector against all patents and the comparison fields, families (left) and applications (right).](../outputs/figures/step1_growth_vs_benchmarks.png)

**Technology mix.** B63G 18.5%, B63C 12.3%, G05D 8.9% (4.6% in 2008–12 → 10.4% in 2018–22: autonomy doubles its share), B63B 6.9%; 40% of the mix is outside the eight largest subclasses.

**Appropriability (Table 2 of the notebook, families 1990–2022).**

| | Via PCT | At > 1 office | Mean family size | Granted* |
|---|---|---|---|---|
| All patents | 11.5% | 19.6% | 1.7 | 48.3% |
| **Underwater drones** | 11.9% | 15.8% | 1.5 | 67.5% |
| … filed outside China | 34.2% | 43.9% | 2.5 | 76.9% |
| Ships and marine technology | 17.7% | 25.8% | 1.9 | 65.2% |

\* decided cohorts only.

Inventions are usually granted but protected in few countries, mostly China, where filing subsidies raise counts more than quality (Dang & Motohashi, 2015). Outside China, families are international and granted more often. Several of the best-known makers file little (families in the sector 1990–2025: Kongsberg 14, Saab 13, Leonardo 1, the client 1): the field is **partly secrecy-heavy**, as expected for defence and dual-use products (Cohen, Nelson & Walsh, 2000). Patents show only part of the activity, and appropriability is weak, which matters for the form of the deal (G.4).

**Country coverage.** Only 33% of the families have an applicant country in PATSTAT, and Chinese records are the most incomplete. The deck therefore uses the country shares of Step 2, where each applicant takes its most frequent country across all its records and, failing that, the country of its single national filing office: 84% of the 2020–2022 families then have a Chinese applicant.

# C. Competitive landscape (Step 2)

## C.1 Applicant names

*Goal:* one applicant per organisation at **group level** (who controls the patents today), tested on the course gold standard and on our sector.

**Method** (`harmonise` in `src/landscape_step2.py`). Each PATSTAT name is cleaned with cleanco (method B of the course), then: (1) **ownership facts** (`config/step2_owners.csv`: 51 links such as WASS → Fincantieri, Atlas Elektronik → thyssenkrupp, each with a public source); (2) **brand key**: the first word plus the following words while they are *generic*, i.e. a word that starts ≥ 3,000 PATSTAT names, appears inside ≥ 3 sector names, is a Chinese city (GeoNames), or is a function word; (3) **containment**: a name containing another sector name of ≥ 2 words joins it, followed to the end of the chain; (4) individuals keep their own name. The two thresholds are the pair of a grid (1,000–10,000 × 3–20) with the best mean F1 on the two references.

| Method | F1 on the course gold standard | Recall of the hand merges in the sector |
|---|---|---|
| A dictionary / B cleanco (course) | 0.004 / 0.005 | 0.61 / 0.63 |
| First word after B | 0.942 | 0.82 (precision 0.008: merges by city) |
| OECD HAN | – | 0.41 |
| **Ours** | **0.937** | **0.97** |

*Precision* on 100 merged pairs drawn by a fixed hash and labelled by hand: **0.87 (95% Wilson interval 0.79–0.92)**; errors are organisations sharing a city and a type, a former parent, or a surname. *Pairwise* measures: over all pairs of PATSTAT names, precision P = share of the pairs put together by the method that are together in the reference, recall R = share of the pairs together in the reference that the method puts together, F1 = 2PR / (P + R). Pairs that file most families together (`step2_cofiling_candidates.csv`) revealed links no name shows (TKMS → thyssenkrupp; the Chinese names of Saudi Aramco and Boeing), added with a source.

## C.2 Concentration

The six measures of the course (Liston-Heyes & Pilkington, 2004) on families (a family with two applicants counts for both): CR*k* = share of the *k* largest; HHI = Σ *s*ᵢ² × 10,000 with *s*ᵢ the share of applicant *i*; 1/HH = equivalent number of equal applicants; Gini = 1 − 2 × (area under the Lorenz curve of families per applicant), 0 = all equal, 1 = one applicant holds everything; Lotka = slope *b* of log(number of applicants with *n* families) on log(*n*), the steeper (more negative) the more the field is made of occasional filers. Over time on 3-year windows (described in the course, code ours), read from the first window with ≥ 100 families.

| 1990–2022, 8,961 families | All applicants | Firms only |
|---|---|---|
| Applicants | 3,787 | 1,280 |
| HHI · CR4 · CR8 | 92 · 16.3% · 21.2% | 105 · 14.7% · 20.2% |
| 1/HH · Gini | 108 · 0.61 | 95 · 0.58 |

Trend: HHI 79 (1999–2001) → 123 (2020–2022), peak 146 in 2014–2016 when the large Chinese applicants enter; from 2011–2013 the HHI falls slightly while CR4 rises slightly: *consolidating* since 2000, *mixed* (stable) in the last decade. By country: Germany is the most concentrated (CR4 52%, thyssenkrupp/Atlas), the US the least.

No applicant dominates. The field behaves as if 108 applicants of equal size shared it, the four largest hold 16%, and most applicants file only occasionally (Gini 0.61; Lotka slope −1.15). For the client this means that no single competitor controls the technology: a partner must be chosen for the quality of its portfolio, not for its size. The recent rise of the HHI comes from the entry of large Chinese applicants, which are not feasible partners.

![Figure 4. Concentration on 3-year windows: HHI, CR4 and CR8, number of applicants and numbers-equivalent (1/HH). The dotted line marks the first window with at least 100 families.](../outputs/figures/step2_concentration_over_time.png)

## C.3 Players, entrants and the shortlist

Incumbent = first family in the sector before 2015, entrant from 2015. *Young firm* (start-up proxy, ours) = a firm whose first patent ever, in any field, is from 2012 on: PATSTAT has no founding year. Top 20 applicants: 15 Chinese, 13 universities. Entrants: 32.8% of the families of 2018–2022 have an applicant new to the sector; 533 applicants filed their first patent ever there. Universities are kept in the tables as research partners but not scored as deal targets.

**Screen:** Firms and young firms with ≥ 5 families in the sector and ≥ 1 after 2015: **158 firms**. Five families is the minimum for the indicators of Steps 3–4 (shares, citations, offices) to mean something for a firm (the same gate as Step 3). At least one family after 2015, the year that separates incumbents from entrants, keeps only firms still active. We keep 40 because about half of the most active firms are Chinese or Russian and not feasible: with 40, 19 feasible firms remain, and 28 pass the gate of Step 3, enough to place medians on the quadrant. The 40 kept for scoring are the first **by families 2015–2022** (the 40th has 9), so that the list follows recent activity, in line with the client's question on *emerging* players; with all families 1990–2025, 9 firms would change. Firms of China and Russia stay in the analysis as competitors but are marked *deal feasible: no* (EU sanctions; export controls on dual-use technology): 19 of the 40 are feasible. The client is left out; the firms it agreed to buy in July 2026 are kept and marked.

**The client.** Fincantieri (with WASS): 114 families in all of PATSTAT, 1 in the sector; its most frequent groups are torpedoes (F42B19), hull construction (B63B3) and manned submarines (B63G8). The July 2026 targets (Next Geosolutions, WSense, Graal Tech, Defcomm) have 3 families, none in the sector.

## C.4 Segments

**Growth map**: change of the share of sector families per CPC main group between 2013–2017 and 2018–2022 (groups with ≥ 30 recent families, without Y tagging and 2000-series codes, without the two groups that define the sector). We report the change of share and not the growth rate because the whole sector grows ×2.3 and almost every group grows. Vehicle types: among families with a B63G 2008/00x code, *unmanned* +7.5 pp, *remotely controlled* −7.3 pp, *tethered* −4.3 pp.

![Figure 5. Growth map of the CPC main groups: change of share 2013–2017 → 2018–2022 (y) against size today (x). Above zero: segments gaining share.](../outputs/figures/step2_subfield_growth_map.png)

**Innovation Maturity Matrix** (WIPO, 2024). For each main group, recency R = Σᵢ wᵢ·i / (n·Σᵢ wᵢ) over the 20 complete years 2003–2022 (wᵢ = families of year *i*), divided by R of the whole sector; intensity = families in the window (≥ 50). The sector itself is younger than patenting in general (relative recency 1.26). Youngest groups: neural networks, image processing and recognition, charging of electric vehicles, wireless networks; mature: manipulators, launch and recovery, salvage, subsea wells. *Mature* means less recent effort, not a technology that is ending: it marks where the field sits in the technology life cycle, from the fluid phase of many competing designs to the specific phase of incremental improvement (Utterback & Abernathy, 1975).

![Figure 6. Innovation Maturity Matrix: relative recency (x, > 1 younger than the sector) and intensity (y). Right: current hot topics and emerging interest; left: mature fields.](../outputs/figures/step2_maturity_matrix.png)

## C.5 PEST

14 factors with sources outside PATSTAT and patent evidence where available (`docs/step2_pest.md`, sources checked 8 Dec 2026). Political and economic forces favour the client (NATO 5% target, EU SAFE loans, seabed security after the Baltic incidents, Italian Law 9/2026 and National Underwater Hub, offshore wind, the client's €500m capital increase); threats are on the technology side (Chinese volume, export controls, a shortage of subsea engineers, the client's patents outside the technologies gaining share). Market sizes come from private research firms and are used as orders of magnitude.

# D. Present score (Step 3)

Window **2010–2018** (grants decided, complete 5-year citation window). Firms: the 40 of the shortlist with **≥ 5 families in the window** (the course uses 10, the Clarivate volume gate scaled to one sector; our sector is small, 1,685 company families in the window, so we use the same minimum as the Step 2 screen): **28 firms scored**. With the gate at 10, 22 firms are scored and Saipem is a Visionary below the gate: the gate does not change the pick.

| Indicator | Definition | Source | Departure from the course, and why |
|---|---|---|---|
| Volume | share of the window's families; change of share 2015–18 vs 2010–14 | Ernst (1998) | – |
| Influence | 5-year forward family citations ÷ mean of the **CPC subclass × priority year** cohort (year only if the cohort has < 20 families) | Hall, Jaffe & Trajtenberg (2001, 2005) | course divides by the year mean; our families span many subclasses (kick-off rule) |
| Success | grant rate **across offices** | Guellec & van Pottelsberghe (2000) | EP grant rate as basic in the course; most firms file few EP applications (13 of 28 have ≥ 5) |
| Globalization | offices per family | Harhoff, Scherer & Vopel (2003) | EP validated states dropped: few granted EP patents |

**Aggregation:** *reciprocal rank fusion* (Cormack et al., 2009): score = 100 · Σₖ wₖ (c + 1)/(c + rankₖ), with *c* = number of firms, so 100 = first on every indicator. Chosen over the weighted mean of normalised values because volume is very skewed and the mean lets size decide (Spearman between the two: 0.95). **Weights** (team choice): influence 0.30, globalization 0.30, success 0.20, volume 0.20; influence and globalization weigh most because impact and protected markets matter to an exporting client, and volume less because many defence firms keep inventions secret.

**Checks.** Families filed only in China have the same normalised influence as the others (1.00 vs 1.00): Chinese-only filing does not bias influence here. Robustness: Spearman with our ranking 0.99 for the course weights, 0.97 equal weights, 0.83–0.90 dropping volume, success or globalization, **0.72 without influence** (the ranking rests mainly on influence). Refinements: blocking patents 0.99; quadrilateral families instead of offices 0.87; EP success 0.93.

**Results.** Boeing 84.8, Subsea 7 84.2, Saudi Aramco 83.6, Kawasaki 81.7, Seabed Geosolutions 80.4 … Saipem 70.0 (16th). The top is made of small, much-cited, international portfolios; large domestic Asian portfolios rank lower. Three seismic firms have changed owner since filing (Seabed → PXGEO, CGG → Viridien, Magseis → TGS): the table carries the current owner.

![Figure 7. Present score of the 28 scored firms (reciprocal rank fusion, 100 = first on every indicator). Navy: deal feasible; grey: not feasible (CN/RU); orange: already acquired.](../outputs/figures/step3_present_score.png)

# E. Future score (Step 4)

**Rule-based recipe** tested like a supervised model: the test shows whether it works.

**Target.** A family is *highly cited* if it is in the top 20% of its priority year by citations within 3 years (and > 0); forward citations measure the value of an invention (Hall, Jaffe & Trajtenberg, 2005). Base rate: 16.7% (train), 18.3% (test).

Both choices follow the course (notebook 50): 3 years, because citations in PATSTAT stop in 2025 and 2022 + 3 = 2025 is the last cohort with a complete window; a threshold for each priority year, because citation habits change over time; 20%, the course value, so that "highly cited" marks a clear minority.

**Groups.** History 1990–2007; **train 2008–2012**; **test 2016–2019**; newest 2020–2022 (scored, no outcome yet). Train stops at 2012 so that its outcome is known at T = 2015 for the frozen-time check.

![Figure 8. The four groups of families of Step 4 by priority year: history, train (weights), test (check), newest (scored).](../outputs/figures/step4_groups.png)

**Ingredients.** The 12 ingredients of the course, all known at publication (no leakage): backward patent and non-patent citations (made by **all** publications of the family, not only EP ones), inventors, applicants, PCT, family size at publication, originality, subclasses, groups, new CPC pairs, academic applicant. Sources: backward patent and non-patent citations, inventors and applicants (Squicciarini, Dernis & Criscuolo, 2013); PCT and family size (Harhoff, Scherer & Vopel, 2003); subclasses and groups, i.e. breadth (Lerner, 1994); originality (Trajtenberg, Henderson & Jaffe, 1997); new CPC pairs (Fleming, 2001; Verhoeven, Bakker & Veugelers, 2016). Originality = 1 − Σⱼ *s*ⱼ², with *s*ⱼ the share of the cited patents in CPC subclass *j* (each cited patent split over its subclasses; missing with fewer than 2 cited patents). New CPC pair = 1 if the family combines two CPC main groups never combined before in the sector (first seen in its priority year).

**Measures of the test.** Average precision (AP) = mean, over the highly cited families, of the precision of the ranking down to each of them; lift = AP ÷ base rate, so 1 = a random ranking; ROC AUC = probability that a random highly cited family ranks above a random other one; precision@100 = share of highly cited families among the 100 ranked first.

**Weights learned on train.** An ingredient enters if its lift alone (average precision ÷ base rate) is ≥ 1.10; weight ∝ (lift − 1). The threshold only removes ingredients that alone rank the train families almost like chance: since the weight is proportional to lift − 1, an ingredient just above 1 would get a weight close to zero anyway (subclasses and groups enter with 0.02). Result: backward non-patent 0.19, inventors 0.17, backward patent 0.17, applicants 0.16, PCT 0.10, originality 0.10, family size 0.08, subclasses 0.02, groups 0.02. Family score = 100 · Σₖ wₖ · xₖ / x̄ₖ, where x̄ₖ is the mean of the ingredient **among families of the same group and filing route** (only in China / elsewhere): 72% of the families are filed only in China and score lower on office-dependent ingredients (search reports, family size), the same logic as the cohorts of Step 3. This comparison was added after a first run and adopted because the reason comes first and it improves the test (lift 1.32 vs 1.18); both versions are shown.

| Test 2016–2019 | Lift (AP ÷ base) | Precision@100 |
|---|---|---|
| **Recipe** | **1.32** (ROC AUC 0.64) | 0.19 |
| Recipe, all families compared together | 1.18 | 0.17 |
| Logistic regression (yardstick) | 1.23 | 0.24 |
| Originality alone / family size alone | 1.00 / 0.98 | 0.18 / 0.10 |

![Figure 9. Precision–recall of the recipe on the test families 2016–2019, against the logistic regression and single ingredients. The dashed line is the base rate (a random ranking).](../outputs/figures/step4_precision_recall.png)

**Firm level.** Future score = mean of the firm's **three best** newest families (`top3`), rescaled so that the mean of the 40 firms is 100; < 3 newest families flagged. Chosen for the client (a partner is chosen for its best technology, not its volume), not by the check: with 10 firms the best aggregation is noise.

**Frozen-time check (T = 2015).** 10 firms with ≥ 5 families in 2013–2015 and ≥ 3 in 2016–2019. Spearman with the share of highly cited 2016–2019 families: recipe 0.29 (other aggregations 0.23–0.38), families filed −0.20, past impact 0.41. None is significant with 10 firms (critical value ≈ 0.65): the recipe points the right way where counting patents does not; past impact is already in the present score and is not available for new filings. The family-level test is the main evidence.

**Results.** 29 of 40 firms have ≥ 3 newest families. CRRC 613 (CN, outlier), Kongsberg Maritime 240, Raytheon 182 … Saipem 129 (8th). Comparing all families together would move Chinese firms down and some Western firms up (Spearman 0.83), but 8 of the 9 feasible candidates of Step 6 stay in the top 14 in both versions (Oceaneering 18th → 10th).

# F. Magic Quadrant (Step 5)

y = present score, x = future score; **cuts at the medians** of the 28 firms scored on both axes (present 70.8, future 79.8); only scored firms are drawn (`.dropna()` as in the course); the 12 below the Step 3 gate are listed under the plot with their future score (all Chinese or Russian except Equinor). Visionary not a large group → *acquisition target?*; Challenger or large Visionary → *partner?*; Leaders and Niche players → no reading. **Large groups** (`large_groups` in the config): too large or too strategic for their state for Fincantieri (revenue €9.2bn, 2025) to buy, with sources. Bubble size = families in the sector; hollow marker = < 3 newest families; grey = not feasible. Present and future agree little (Spearman 0.30): the two axes say different things.

**Stability** *(built on the robustness check of Step 3).* Each firm is redrawn with the 8 weightings of Step 3 × the 2 versions of Step 4 (16 quadrants); stable if it keeps its quadrant in ≥ 75%. 75% means 12 of the 16 variants: a firm is called stable if three variants out of four agree. The threshold is a team choice; Saipem (88%) stays stable up to 87.5%. **21 of 28 stable; Saipem 88%**. Not stable: Kongsberg Maritime and State Grid (62%, else Visionary), Exail, LIG Nex1, Hangzhou Changdong (50%), Naval Group (38%), CNOOC (31%).

| Quadrant | Feasible | Not feasible |
|---|---|---|
| Leaders (10) | Kongsberg Maritime, Raytheon, Saudi Aramco, Kawasaki HI, TKMS, Exail, Oceaneering, Magseis FF | CSSC, State Grid |
| Challengers (4), *partner?* | Boeing, Subsea 7, Seabed Geosolutions, CGG | – |
| Visionaries (4) | Saipem, BAE Systems (*partner?*, large groups) | Deepinfar, CNOOC |
| Niche players (10) | Artificial Intelligence Robot, Naval Group, LIG Nex1, Hanwha | six Chinese firms |

The four Challengers have 0–2 newest families and two have changed hands: strong past portfolios, not capabilities still growing.

![Figure 10. The Magic Quadrant: present score (y) against future score (x), cuts at the medians. Orange: acquisition target?; blue: partner?; grey: not feasible; hollow: fewer than 3 newest families; bubble size: families in the sector.](../outputs/figures/step5_quadrant.png)

# G. Recommendation (Step 6)

No new PATSTAT query: Step 6 reads the tables of Steps 1–5 and the extracts cached by Steps 2 and 4.

## G.1 Candidates and pick

**Candidates:** feasible, on the quadrant, future score above its median (80), ≥ 3 newest families: Kongsberg Maritime, Raytheon, Saudi Aramco, Saipem, Kawasaki HI, BAE Systems, TKMS, Exail, Oceaneering. **Deal status** is checked outside PATSTAT (PATSTAT shows who filed, not who owns the firm today): Exail, the only one small enough to buy, signed with Thales on 6 Jul 2026. **Pick: Saipem**, the only *partner?* that is Italian, stable and already linked to the client (MoU of 19 Mar 2024 on autonomous subsea vehicles). Saipem is scored as the organisation that controls the patents today; the merger with Subsea 7 (Saipem7, completion targeted early 2027) is context and risk, not part of the scores.

**Against the highest future score.** Kongsberg Maritime is above Saipem on both axes but is an unstable Leader on a thin base:

| | Saipem | Kongsberg Maritime |
|---|---|---|
| Quadrant (stability) | Visionary, *partner?* (88%) | Leader (62%) |
| Present / future | 70.0 / 129 | 75.0 / 240 |
| Newest families / families in the sector 1990–2022 | 6 / 18 | 4 / 11 |
| Growth vs sector · persistence · citing firms | 1.79 · 0.60 · 37 | 0.71 · 0.25 · 13 |

After its April 2026 demerger Kongsberg Maritime is listed with the Norwegian state at about 50% (a large group in Step 5). It is the second partner to watch.

## G.2 Core competences and VRIO

Prahalad & Hamel's three tests (1990) with the simplest measure for each: access to many markets (offices per family 3.12 vs 1.31 for the sector; 83% at ≥ 2 offices), hard to imitate (specialisation, highly cited share 17% = sector, 37 other sector firms cite it, persistence 0.60), customer value (main CPC groups linked to products in `product_features`, with sources).

**Revealed technological advantage** (Patel & Pavitt, 1997): RTA_f,c = (n_f,c / n_f) / (N_c / N), with *n* the families of the firm and *N* those of the sector; shown only where the firm has ≥ 3 families. Saipem: F16L (pipes laid and repaired under water) **19.0**, E21B (wells) **6.3**, B63B 2.0, B63G 1.9.

![Figure 11. Revealed technological advantage of the candidates by CPC subclass (blue > 1: specialised). Saipem stands out in F16L (pipes under water) and E21B (wells).](../outputs/figures/step6_rta.png)

**VRIO** with thresholds fixed before the run: V = future score above the median; R = a specialised subclass where at most 5 of the other 39 quadrant firms are specialised; I = at most 5 sector firms filed in 2018–2022 in the combination of the pick's largest and most specialised subclasses (technology fusion); O = qualitative, with sources. "A few" was fixed at 5 before the run: 5 of the 39 other firms of the quadrant (about one in eight) for rarity, and 5 of the several hundred firms of the sector filing in a subclass (321 in B63G) for imitability. It is a team judgement, declared as such. Result: V yes; R yes in F16L and E21B (5 firms each; but 28 in B63G, the vehicle); **I no** (11 firms filed in both B63G and F16L, mostly offshore energy); O yes (Sonsub designs, builds and runs the Hydrone drones; Hydrone-R on Equinor's Njord field since 2019, extended to 2034; Hydrone-D selected by the Italian Navy). Reading: a **temporary advantage**, to be accessed through a contract rather than owned.

## G.3 Fit with the client

Client portfolio = Fincantieri with WASS plus the four firms bought in July 2026, in all of PATSTAT: 117 families. **Closeness** = cosine similarity of the CPC-subclass profiles of client and candidate, cos(*a*, *b*) = Σ *a*ᵢ*b*ᵢ / (‖*a*‖ ‖*b*‖) with *a*ᵢ, *b*ᵢ their families in subclass *i* (0.49 for Saipem; 1 = same profile, 0 = no subclass in common); **new to the client** = share of the candidate's families in subclasses where the client has none (39%). **AS-IS → TO-BE**: for each subclass, x = maturity (relative recency in the sector, C.4), y = client's RTA (> 1 differentiating), arrow = RTA with Saipem's families added. The project slide puts appropriability on x; we use maturity because the data measure it, and treat appropriability through Teece. Saipem raises B63C (0.07 → 0.19) and B63G (0.34 → 0.55) and turns F16L from basic to differentiating (0 → 2.53).

![Figure 12. AS-IS → TO-BE: the client's position in each subclass (bubble, y = its RTA) against the maturity of the subclass (x); the arrows show the position with Saipem's families added.](../outputs/figures/step6_as_is_to_be.png)

**Overlap**: acquirer overlap = share of the candidate's main groups where the client files (29%); target overlap = share of the client's sector groups where the candidate files (7%); both below the candidates' medians (33%, 11%). Reading: low conflict and room for new combinations, but low absorptive capacity (Cohen & Levinthal, 1990): the client must invest to learn, hence engineers from both sides.

## G.4 Form of the deal

Strategic stance: the client's underwater defence (WASS, submarines) is **core**; resident drones for subsea infrastructure are **non-core and specialised** today, becoming strategic with WSense and Next Geosolutions. Lecture rule: *core is owned, specialised is shared, generic is bought*. Appropriability is weak (B), so value goes to the holder of specialised complementary assets (Teece, 1986): the client's shipyards, naval customers and underwater hub. Saipem is larger than the client and its advantage is temporary. Hence an **alliance with co-development** (both firms put engineers on a product whose specification is still open), a **joint offer to the Italian Navy**, and a joint venture later if the field becomes core.

## G.5 Risks

1. **Dependency and IP governance.** Saipem already sells Hydrone-D to the Navy on its own. Mitigation: joint offer to the Navy, steering committee, contract on background, foreground, sideground and postground IP, time-limited exclusivity in defence.
2. **Freedom to operate.** Families of other applicants in Saipem's three main groups (B63G8, F16L1, B63B27) with priority from 2007 (still within the 20-year term in 2026) and a member at EP or US: **1,048**; main holders thyssenkrupp/Atlas 44, Raytheon 25, Oceaneering 22. A screen, not a legal opinion (no legal status or claims read): an FTO search comes first.

Also: a young, thin base (6 newest families); the merger may absorb Saipem's management in 2027; two of its groups (B63B27, B63B21) are among those losing share.

# H. Limitations

- **Coverage.** Precision 74% strict on 100 families (±9 pp); recall not measured exactly; ≈2% of families missed for language; torpedoes out of scope (much of WASS); the defence part of the field is partly secret.
- **Names.** Precision 0.87 on merged pairs; ownership facts cover the large groups only; PATSTAT gives the applicant at filing (portfolios sold later are attributed to the seller, corrected by hand where known).
- **Countries.** Applicant country missing for most Chinese records; filled with the single national office.
- **Scores.** Citations are a proxy of value and depend on where a family is filed; the weights of Step 3 are a judgement (influence matters most); the future score is weakly validated on firms (10-firm check) and rests on few families for small firms; positions near a cut are read with the stability check.
- **Step 6.** VRIO thresholds, links of CPC groups to products and the strategic stance are team judgements; deal status changes fast (sources as of December 2026); all measures are inside the sector except the client's portfolio.
- **Truncation.** All measures stop at 2022.

# I. Statements

**Contribution statement.**

| Member | Main contributions |
|---|---|
| Chiaverina Gabriele (s360701) | Magic Quadrant (Step 5) and recommendation (Step 6): candidates, core competences and VRIO, fit with the client, form of the deal and risks |
| Golkar Khouzani Negin (s359010) | Present score (Step 3) and future score (Step 4): indicators, aggregation, recipe and checks |
| Lanzoni Raiteri Maurizio (s353995) | Applicant-name harmonisation at group level (brand key, containment, ownership facts with sources) and the screen of the 40 firms (Step 2) |
| Ulas Zeynep Sude (s364189) | Sector definition (Step 0): scope, keywords and IPC/CPC codes, keywords accepted only in context, and the three-level labels (2 / 1 / 0) of the validation |

**Joint work.** All four members labelled about 25 of the 100 families of the Step 0 validation sample and took part in labelling the 100 merged name pairs of Step 2; the deck and the pitch were prepared together. Every step was discussed and reviewed by the whole team, and the main choices (sector definition, weights, thresholds, pick and form of the deal) were agreed together.

**Use of generative AI.** A generative-AI assistant (Claude, Anthropic) was used to draft code adapted from the course notebooks, to propose first labels for the hand-labelled samples, to collect web sources for the PEST analysis and the deal status. The team chose the sector definition, the weights, the thresholds, the pick and the form of the deal, reviewed every label, checked every source, and every number.

# J. References

For references, see the references.md file.
