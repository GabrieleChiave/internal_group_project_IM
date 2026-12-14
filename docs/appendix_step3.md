# Technical appendix · Step 3 · Present score (working notes)

Team 39 · Underwater drones · client: Fincantieri. Notebook `notebooks/03_step3_present_score.ipynb`; code `src/extract_step3.py`, `src/score.py`; parameters `config/step3.yaml`. Course reference: `tutorial_4/40_present_value_score.ipynb`.

## A. Design choices

| Choice | Value | Course (notebook 40) | Why |
|---|---|---|---|
| Unit, time | DOCDB family, priority year | same | – |
| Sample | the 13,513 families of Step 0 (all offices) | EP applications of one CPC group | our sector is defined in Step 0 |
| Window | 2010–2018 | 2010–2018 | grants decided, complete 5-year citation window (first publication + 5 ≤ 2025) |
| Firms | the 40 firms of the Step 2 shortlist with ≥5 families in the window (variant; 10 on the main branch) | top `N_FIRMS` companies with ≥`MIN_FAMILIES` (10) | kick-off: "pick the most interesting companies"; the gate of 40 §3.2 is the volume gate of Clarivate scaled to one sector: ours is small (1,685 families of 711 companies in the window), so we use 5, the same minimum as the Step 2 shortlist. With 10, 22 firms are scored and Saipem is a Visionary below the gate (commit 04ca25a of this branch); with 5 it is a Visionary on the quadrant (Step 5): the gate does not decide the pick |
| Names | consolidated applicants of Step 2 (harmonisation of 3.2) | `GROUPS` patterns | same idea, already checked in Step 2 |
| Volume | share of all families of the window; change of share 2015–18 vs 2010–14 | same | – |
| Influence | 5-year forward family citations / mean of the **CPC subclass × priority year** cohort (year only if the cohort has <20 families) | / mean of the priority year | kick-off rule; our families span several subclasses |
| Success | **across offices** (40 §6.2) as basic; EP grant rate (40 §6.1) as refinement | EP grant rate as basic | most scored firms file few or no EP applications |
| Globalization | offices per family; quadrilateral share as refinement | same; plus EP validated states (40 §7.2) | 7.2 not used: few granted EP patents for most firms |
| Weights | influence 0.30, globalization 0.30, success 0.20, volume 0.20 | example 0.40 / 0.25 / 0.20 / 0.15 | team choice (9 Dec 2026), see B |
| Method | RRF on ranks, c = number of firms | RRF (example) | volume very skewed: the mean would let size decide |

## B. Weights

Influence and globalization weigh most: impact on later inventions is the core of value, and the client sells abroad and needs protected markets, while most families of the sector are filed in China only (counts alone overstate domestic portfolios). Volume weighs less because in defence and dual-use many firms keep inventions secret (Cohen, Nelson & Walsh 2000; Arundel 2001). Section 9 of the notebook tests equal weights, the course example, "size first" and leaving each indicator out.

## C. Data

Variant run, 14 Dec 2026 (branch `variant/course-gate`, gate 5).

- 18,600 applications in the 13,513 families of Step 0 (1.4 per family: most families are filed in one office); 83% of the families have a CPC subclass (most frequent: B63G 2,607, G05D 1,080, B63C 948, B63B 911).
- **Window 2010–2018: 3,699 families**, 99.5% with a complete 5-year citation window; 45 cohorts, 50.3% of the families in a CPC subclass × year cohort (the others: year only, cohort < 20 families or no CPC).
- Companies own 1,685 of the 3,699 families (711 companies). **28 of the 40 firms of the shortlist** (Step 2: the first 40 by families 2015–2022) have ≥5 families in the window and are scored; six of them have 5–9 (Nantong Haiou 9, BAE Systems 7, Exail 7, Tianjin Hanhai Lanfan 6, Saipem 5, Kongsberg Maritime 5). Below the gate (to Step 4): CRRC (with SMD) 4, Robosea 3, Rubin 3, Equinor 3, China Three Gorges 2, Shanghai Auto Subsea Vehicles 1, and six firms with no family in the window (China Huaneng Group, Hunan Guotian, Xi'an Thermal Power, Kunming Haiwei, Qingdao Pengpai, Hebei Hanguang): most of them started to file in the sector after 2015.

## D. Indicators

- **Volume**: CSSC 116 families (3.1% of the window), thyssenkrupp/Atlas 52, Hanwha 36, CNOOC 30, CGG and Oceaneering 26; seven firms have 10–13 and six have 5–9.
- **Influence**: 34,191 citing-cited family pairs from 22,171 citing families; mean 5-year citations per family 5.9–8.2 by year. Highest normalised influence: Saudi Aramco 3.27, State Grid 2.48, Seabed Geosolutions 2.36, CGG 1.82, Boeing 1.65, Magseis FF 1.35; lowest: Nantong Haiou 0.06, Naval Group 0.21, Artificial Intelligence Robot 0.34.
- **Check on the offices (5.1)**: families filed only in China have the same normalised influence as the others (1.00 / 1.00; raw 6.42 vs 6.71 citations): Chinese-only filing does **not** bias the influence indicator in this sector, because Chinese families are cited a lot by other Chinese families.
- **Blocking (5.4)**: 701 blocking families of 3,699; highest shares: Saipem 80% (4 of 5 families), Seabed Geosolutions 67%, State Grid 62%, Magseis FF and Kongsberg Maritime 60%; CSSC has the most blocking families.
- **Success**: grant rate by office in the window CN 59%, US 83%, EP 68%, KR 67%, JP 72%. Across offices: from 17% (BAE Systems) and 20% (Artificial Intelligence Robot) to 100% (LIG Nex1, Naval Group). Only 13 of 28 firms have ≥5 EP applications, which confirms the choice of the across-offices measure as basic; where both exist they can differ a lot (Saudi Aramco 61% vs 36% at the EPO; thyssenkrupp/Atlas 47% vs 71%).
- **Globalization**: offices per family from 1.0 (all Chinese firms, Hanwha, LIG Nex1) to 5.9 (Subsea 7), 5.2 (Kongsberg Maritime), 4.8 (Saudi Aramco), 4.5 (Kawasaki); quadrilateral families are rare (0.9% of the window).

## E. Ranking and robustness

- **Final ranking (RRF, our weights)**: 1 Boeing (84.8), 2 Subsea 7 (84.2), 3 Saudi Aramco (83.6), 4 Kawasaki Heavy Industries (81.7), 5 Seabed Geosolutions (80.4), 6 Magseis FF (79.2), 7 CGG (78.9), 8 Raytheon (78.5), 9 CSSC (77.3), 10 Kongsberg Maritime (75.0); Exail 14th (71.4), Saipem 16th (70.0); last: Nantong Haiou (57.0). The top of the ranking is made of firms with small but much-cited, much-granted and international portfolios; the large Asian portfolios (CSSC 9th, Hanwha 20th) are domestic and less cited.
- **A (mean) vs B (RRF)**: Spearman 0.95; with the mean, CSSC's volume weighs much more, which is why RRF was chosen.
- **Robustness (Section 9)**: Spearman with our ranking 0.99 for the course example, 0.97 for equal weights, 0.90 without volume, 0.86 without success, 0.83 without globalization and for "size first", **0.72 without influence**: the ranking rests mainly on influence. Only Boeing stays in the top 5 under every weighting; Saudi Aramco falls to 16th without influence, Subsea 7 to 7th without globalization. Saipem ranks 11th–24th across the weightings, Kongsberg Maritime 8th–25th: small portfolios move more.
- **Refinements (Section 10)**: plus blocking patents 0.99, quadrilateral instead of offices 0.87 (Subsea 7 2nd → 8th, CSSC 9th → 4th, Kongsberg Maritime 10th → 22nd), EP success instead of success across offices 0.93.

**Reading for the client.** (i) The present score measures the *quality* of a portfolio in this sector, not its size: several leaders have 10–18 families, and Kongsberg Maritime (10th) has 5. (ii) Many of the high scorers are large groups (Boeing, Raytheon, Saudi Aramco, Kawasaki, thyssenkrupp) that are realistic partners or licensors rather than acquisition targets; Step 6 must separate the two. (iii) Three of them are ocean-bottom seismic specialists whose node portfolios are deployed by ROVs (CGG, Seabed Geosolutions, Magseis FF), at the edge of our scope; and their portfolios have **changed owner** since filing: Seabed Geosolutions' business and IP went to PXGEO (2021); CGG is now Viridien (May 2024). Magseis Fairfield is now TGS (Jan 2023). The table for the quadrant carries the current owner (`current_owner` in `config/step3.yaml`).

Sources for the owners: Offshore Energy, *Fugro completes Seabed Geosolutions divestment* (https://offshore-energy.biz/?p=463337); World Oil, *Magseis acquires Fairfield Geotechnologies' seismic technologies business* (https://worldoil.com/news/2018/10/31/magseis-acquires-fairfield-geotechnologies-seismic-technologies-business); TGS, *Magseis Fairfield is now TGS* (https://www.tgs.com/press-releases/magseis-fairfield-is-now-tgs); Offshore Magazine, *CGG changes name to Viridien* (https://www.offshore-mag.com/home/article/55040272/cgg-changes-name-to-viridien).

## F. Limitations

- Citations depend on where a family is filed: a family filed in one office only has fewer publications that can be cited (check in 5.1).
- Success mixes offices with different standards (40 §6.2); `granted = N` also includes pending applications.
- Young firms with fewer than 5 families in 2010–2018 are not scored here (Equinor, with 3, is the only feasible one): they are scored on recent filings in Step 4.
- The weights are a team judgement; Section 9 shows how much they matter (most: influence).
- PATSTAT gives the applicant at filing: portfolios sold later (Seabed Geosolutions) are attributed to the seller; the current owner is added by hand.
- Small portfolios make the rates sensitive to a few families (e.g. Saudi Aramco's influence 3.27 on 12 families; Saipem's blocking share 80% on 5): with the gate at 5 this is truer than with 10, so the positions near a cut are read with the stability check of Step 5.

## G. Use of generative AI

The code was written with an AI assistant from the course notebook 40 and reviewed by the team; the weights and the choice of the firms were decided by the team.
