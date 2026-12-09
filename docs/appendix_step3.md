# Technical appendix · Step 3 · Present score (working notes)

Team 39 · Underwater drones · client: Fincantieri. Notebook `notebooks/03_step3_present_score.ipynb`; code `src/extract_step3.py`, `src/score.py`; parameters `config/step3.yaml`. Course reference: `tutorial_4/40_present_value_score.ipynb`.

## A. Design choices

| Choice | Value | Course (notebook 40) | Why |
|---|---|---|---|
| Unit, time | DOCDB family, priority year | same | – |
| Sample | the 13,513 families of Step 0 (all offices) | EP applications of one CPC group | our sector is defined in Step 0 |
| Window | 2010–2018 | 2010–2018 | grants decided, complete 5-year citation window (first publication + 5 ≤ 2025) |
| Firms | the 40 firms of the Step 2 shortlist with ≥10 families in the window | top `N_FIRMS` companies with ≥`MIN_FAMILIES` | kick-off: "pick the most interesting companies"; the gate as in 40 §3.2 |
| Names | consolidated applicants of Step 2 (43 rules) | `GROUPS` patterns | same idea, already checked in Step 2 |
| Volume | share of all families of the window; change of share 2015–18 vs 2010–14 | same | – |
| Influence | 5-year forward family citations / mean of the **CPC subclass × priority year** cohort (year only if the cohort has <20 families) | / mean of the priority year | kick-off rule; our families span several subclasses |
| Success | **across offices** (40 §6.2) as basic; EP grant rate (40 §6.1) as refinement | EP grant rate as basic | most scored firms file few or no EP applications |
| Globalization | offices per family; quadrilateral share as refinement | same; plus EP validated states (40 §7.2) | 7.2 not used: few granted EP patents for most firms |
| Weights | influence 0.30, globalization 0.30, success 0.20, volume 0.20 | example 0.40 / 0.25 / 0.20 / 0.15 | team choice (9 Dec 2026), see B |
| Method | RRF on ranks, c = number of firms | RRF (example) | volume very skewed: the mean would let size decide |

## B. Weights

Influence and globalization weigh most: impact on later inventions is the core of value, and the client sells abroad and needs protected markets, while most families of the sector are filed in China only (counts alone overstate domestic portfolios). Volume weighs less because in defence and dual-use many firms keep inventions secret (Cohen, Nelson & Walsh 2000; Arundel 2001). Section 9 of the notebook tests equal weights, the course example, "size first" and leaving each indicator out.

## C. Data

PROD run, 9 Dec 2026.

- 18,600 applications in the 13,513 families of Step 0 (1.4 per family: most families are filed in one office); 83% of the families have a CPC subclass (most frequent: B63G 2,607, G05D 1,080, B63C 948, B63B 911).
- **Window 2010–2018: 3,699 families**, 99.5% with a complete 5-year citation window; 45 cohorts, 50.3% of the families in a CPC subclass × year cohort (the others: year only, cohort < 20 families or no CPC).
- Companies own 1,683 of the 3,699 families (801 companies). **24 of the 40 firms of the shortlist** have ≥10 families in the window and are scored. Below the gate (to Step 4): BAE Systems 7, Exail 7, Tianjin Hanhai Lanfan 6, Mitsubishi Heavy Industries 5, Saipem 5, Mitsui E&S 4, Shenzhen Chasing 3, CRRC (with SMD) 3, Equinor 3, Robosea 1, and six firms with no family in the window (China Three Gorges, Xi'an Thermal Power, Guangdong Power Grid, Kunming Haiwei, Shengdong Rudong Offshore Wind, Qingdao Pengpai).

## D. Indicators

- **Volume**: CSSC 116 families (3.1% of the window), Samsung Heavy Industries 76, thyssenkrupp/Atlas 52, Hanwha 36, CNOOC 30; ten firms have 10–13.
- **Influence**: 34,191 citing-cited family pairs from 22,171 citing families; mean 5-year citations per family 5.9–8.2 by year. Highest normalised influence: Saudi Aramco 3.27, State Grid 2.48, Seabed Geosolutions 2.36, CGG 1.82, Lockheed Martin 1.71, Boeing 1.65; lowest: Naval Group 0.21, Artificial Intelligence Robot 0.34, LIG Nex1 0.36. The 3- and 7-year windows give almost the same ranking (Spearman 0.98 and 0.99 with 5 years).
- **Check on the offices (5.1)**: families filed only in China have the same normalised influence as the others (1.00 / 1.00; raw 6.42 vs 6.71 citations): Chinese-only filing does **not** bias the influence indicator in this sector, because Chinese families are cited a lot by other Chinese families.
- **Blocking (5.4)**: 701 blocking families of 3,699; highest shares: Seabed Geosolutions 67%, State Grid 62%, IHI 60%, Fairfield 55%, CGG 46%; CSSC has the most blocking families (25).
- **Success**: grant rate by office in the window CN 59%, US 83%, EP 68%, KR 67%, JP 72%. Across offices: from 20% (Artificial Intelligence Robot) and 23% (State Grid) to 100% (LIG Nex1, Naval Group). Only 13 of 24 firms have ≥5 EP applications, which confirms the choice of the across-offices measure as basic; where both exist they can differ a lot (Lockheed Martin 72% vs 33% at the EPO; Saudi Aramco 61% vs 36%).
- **Globalization**: offices per family from 1.0 (all Chinese firms, Hanwha) to 6.2 (Subsea 7), 5.6 (Thales), 4.8 (Saudi Aramco), 4.5 (Kawasaki); quadrilateral families are rare (0.9% of the window).

## E. Ranking and robustness

- **Final ranking (RRF, our weights)**: 1 Boeing (82.8), 2 Saudi Aramco (81.9), 3 Subsea 7 (80.2), 4 Seabed Geosolutions (78.5), 5 Kawasaki Heavy Industries (77.3), 6 Raytheon (77.0), 7 CGG (76.9), 8 Lockheed Martin (75.3), 9 Fairfield Industries (74.9), 10 CSSC (73.4); last: Artificial Intelligence Robot (60.3). The top of the ranking is made of firms with small but much-cited, much-granted and international portfolios; the large Asian portfolios (CSSC 10th, Samsung Heavy Industries 16th, Hanwha 21st) are domestic and less cited.
- **A (mean) vs B (RRF)**: Spearman 0.89; with the mean, Saudi Aramco is first and CSSC second (its volume weighs), which is why RRF was chosen.
- **Robustness (Section 9)**: Spearman with our ranking 0.98 for equal weights and for the course example, 0.87–0.89 without success or volume, 0.71 for "size first" and without globalization, **0.54 without influence**: the ranking rests mainly on influence. Only Boeing stays in the top 5 under every weighting; Saudi Aramco falls to 16th without influence, Subsea 7 to 14th without globalization.
- **Refinements (Section 10)**: plus blocking patents 0.99, EP success instead of success across offices 0.90, quadrilateral instead of offices 0.84 (Subsea 7 3rd → 11th, Thales 13th → 23rd).

- **Saipem7, the merged firm (Section 8.4, input of Step 6)**: the four basic indicators on the union of the Saipem and Subsea 7 portfolios (a family of both counts once) and the RRF ranking redone with Saipem7 in place of its members, saved in `outputs/tables/step3_present_score_merged.csv`. A **pro forma** score, added after the pick of Step 6 and reported as it is; the ranking above (Steps 4–5) is unchanged. *Results: to be filled in after the TIP run.*

**Reading for the client.** (i) The present score measures the *quality* of a portfolio in this sector, not its size: several leaders have 10–18 families. (ii) Many of the high scorers are large groups (Boeing, Lockheed Martin, Raytheon, Saudi Aramco, Kawasaki, IHI) that are realistic partners or licensors rather than acquisition targets; Step 6 must separate the two. (iii) Three of them are ocean-bottom seismic specialists whose node portfolios are deployed by ROVs (CGG, Seabed Geosolutions, Fairfield), at the edge of our scope; and their portfolios have **changed owner** since filing: Seabed Geosolutions' business and IP went to PXGEO (2021); Fairfield's seismic technologies to Magseis (2019, Magseis Fairfield), acquired by TGS (January 2023); CGG is now Viridien (May 2024). The table for the quadrant carries the current owner (`current_owner` in `config/step3.yaml`).

Sources for the owners: Offshore Energy, *Fugro completes Seabed Geosolutions divestment* (https://offshore-energy.biz/?p=463337); World Oil, *Magseis acquires Fairfield Geotechnologies' seismic technologies business* (https://worldoil.com/news/2018/10/31/magseis-acquires-fairfield-geotechnologies-seismic-technologies-business); TGS, *Magseis Fairfield is now TGS* (https://www.tgs.com/press-releases/magseis-fairfield-is-now-tgs); Offshore Magazine, *CGG changes name to Viridien* (https://www.offshore-mag.com/home/article/55040272/cgg-changes-name-to-viridien).

## F. Limitations

- Citations depend on where a family is filed: a family filed in one office only has fewer publications that can be cited (check in 5.1).
- Success mixes offices with different standards (40 §6.2); `granted = N` also includes pending applications.
- Young firms with fewer than 10 families in 2010–2018 are not scored here: they are scored on recent filings in Step 4.
- The weights are a team judgement; Section 9 shows how much they matter (most: influence).
- PATSTAT gives the applicant at filing: portfolios sold later (Seabed Geosolutions, Fairfield) are attributed to the seller; the current owner is added by hand.
- Small portfolios (10–18 families) make the rates of the leaders sensitive to a few families (e.g. Saudi Aramco's influence 3.27 on 12 families).

## G. Use of generative AI

The code was written with an AI assistant from the course notebook 40 and reviewed by the team; the weights and the choice of the firms were decided by the team.
