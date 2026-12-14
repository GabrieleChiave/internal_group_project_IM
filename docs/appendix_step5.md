# Technical appendix · Step 5 · Magic Quadrant (working notes)

Team 39 · Underwater drones · client: Fincantieri. Notebook `notebooks/05_step5_magic_quadrant.ipynb`; code `src/quadrant.py`; parameters `config/step5.yaml`. Course reference: `tutorial_5/50_predicting_future_value.ipynb` §8.1. No PATSTAT query: the step reads the tables of Steps 2–4.

## A. Design choices

| Choice | Value | Course (notebook 50 §8.1) | Why |
|---|---|---|---|
| Axes | y = present score (Step 3), x = future score (Step 4), unchanged | same | the two scores are built and tested in their own steps |
| Cuts | medians of the firms scored on both axes; high = strictly above | same | half of the firms on each side: the quadrant ranks relative to the field |
| Firms | the firms of the Step 2 shortlist scored on both axes (Step 3 gate at 5 families in 2010–2018, variant); the others are left out of the plot and listed under the table of Section 3 with their future score (`only_scored` in the config) | the firms scored in the present score (`TOP = PRESENT.index`; `.dropna()` in 50 §8.1) | as in the course; the list of the firms left out is ours, so that the reader sees who is missing and why. On the main branch (gate 10) they were drawn in a band under the plot |
| Reading | Visionary not large → *acquisition target?*; Challenger or large Visionary → *partner?* | same | course rule; a question mark, not a recommendation: Step 6 decides |
| Large groups | `large_groups` in the config: too large, or too strategic for their state, for Fincantieri (revenue EUR 9.2bn in 2025) to buy | `LARGE` set by hand | team decision, to be confirmed in Step 6 |
| Not feasible | firms of countries where a deal is not feasible (Step 2) in grey, no reading | – | they stay on the quadrant as competitors |
| Few newest families | hollow marker below `min_newest_families` (Step 4) | warning in 50 §5.2 | a future score on 1–2 families is fragile |
| Bubble size | families of the firm in the sector | kick-off illustration | size at a glance, without a third axis |
| Labels | one line, the reading shown by the colour; names of the grey firms in the band left to the table; a label moves to the first free place near its point | labels with the reading | readable in the deck |
| x-axis | cut at `x_cap` = 300, value written next to the firm | – | one outlier in Step 4 (CRRC, 613) would squeeze all the other firms; in this variant CRRC is off the quadrant (below the gate), so no firm is cut |
| Client | not on the quadrant | De'Longhi is one of the scored firms | Fincantieri has one family in the sector (Step 2, 5.2b): a buyer, not a player |
| Stability | each scored firm redrawn with the 8 weightings of Step 3 × the 2 versions of Step 4 (16 quadrants); stable if the same quadrant in ≥ 75% | robustness of 40 §9 for the present score | a firm near a cut can change quadrant with a small change of method; Step 6 should rely on stable positions |

## B. Results

Variant run of 14 December 2026 (branch `variant/course-gate`): the 40 firms are the first by families 2015–2022 (Step 2), the gate of Step 3 is 5 families in 2010–2018, and only the firms scored on both axes are on the quadrant, as in notebook 50.

**Firms (2).** 28 firms on the quadrant; 12 below the gate of Step 3 are left out: CRRC (613), China Huaneng Group (165), Qingdao Pengpai (149), Hebei Hanguang (112), Xi'an Thermal Power (108), China Three Gorges (91), Hunan Guotian (85), Kunming Haiwei (81), **Equinor (79)**, Robosea (62), Rubin (33), Shanghai Auto Subsea (32). All are Chinese or Russian except Equinor (3 families in the window). Cuts (medians of the 28): present 70.8, future 79.8. Rank correlation between present and future: 0.30: the two axes say different things, as the lecture expects.

**Quadrants (3).** 10 Leaders, 4 Challengers, 4 Visionaries and 10 Niche players.

| Quadrant | Feasible for the client (reading) | Not feasible (CN) |
|---|---|---|
| Leaders | Kongsberg Maritime (240), Raytheon, Saudi Aramco, Kawasaki HI, TKMS, Exail (116), Oceaneering; Magseis FF on 1 newest family | CSSC, State Grid |
| Challengers (*partner?*) | Boeing (2 newest families), Subsea 7 (1), Seabed Geosolutions (0), CGG (0) | – |
| Visionaries | *partner?* (large groups): **Saipem** (129; present 70.0, cut 70.8), BAE Systems (124); no *acquisition target?* | Deepinfar, CNOOC |
| Niche players | Artificial Intelligence Robot (2 newest families), Naval Group, LIG Nex1, Hanwha | China Southern Power Grid, Tianjin Hanhai, CETC Ocean, Hangzhou Changdong, Dongguan Qiqu, Nantong Haiou |

**Stability (4).** 21 of 28 firms keep their quadrant in at least 75% of the 16 variants; Saipem 88%. Not stable: CNOOC (31%, else Niche player), Naval Group (38%, else Visionary), Exail, LIG Nex1 and Hangzhou Changdong (50%; else Visionary, Challenger, Challenger), Kongsberg Maritime and State Grid (62%, else Visionary).

**Reading for Step 6.** The feasible Visionaries with a *partner?* reading are Saipem and BAE Systems; Saipem is stable, just below the present-score cut. There is no stable acquisition target: Exail, a Visionary with the gate at 10, is now a Leader just above the cut (71.4) and a Visionary in half of the variants; it is being bought by Thales (Step 6). Kongsberg Maritime has the highest future score of the feasible firms and is a Leader, not a stable one; as a Leader the course suggests no deal. Two of the four Challengers have changed hands (Step 3: Viridien, PXGEO) and have no newest family: a strong portfolio of the past, not a capability still growing in the sector. With the gate at 10, Saipem was a Visionary below the gate (*partner?*) too: the gate does not change its reading.

## B2. Sizes used for the list of large groups (checked 9 Dec 2026)

| Firm | Size | In `large_groups`? | Source |
|---|---|---|---|
| Fincantieri (client) | revenue EUR 9.2bn (2025); EUR 500m capital increase (Feb 2026) for selective acquisitions | – | Fincantieri, 2025 results press release (25 Mar 2026) |
| Oceaneering International | revenue USD 2.8bn (2025); market value USD 3.4–4.8bn (2026) | yes | Oceaneering, Q4 and FY 2025 results; market data |
| Exail Technologies | revenue EUR 503m (2025); market value about EUR 2.1–2.3bn (2026) | no: possible target; French screening of foreign investment is a risk (defence supplier, mine countermeasures) | Exail, 2025 annual results (18 Mar 2026); market data |
| Kongsberg Maritime | part of Kongsberg Gruppen (state about 50%) until the demerger; listed on Oslo Børs since 23 Apr 2026 with state ownership unchanged | yes | Kongsberg, demerger press release; MarketScreener (listing, 23 Apr 2026) |
| Equinor | Norwegian state oil company (state about 67%) | yes | Equinor, annual report 2025 |
| CGG (Viridien) | revenue USD 1.07bn (2025); market value about USD 0.7–1.0bn (2026) | no | Viridien, 2025 annual results (26 Feb 2026); market data |

## C. Limitations

- The quadrant is relative: a Niche player of this field can still be a strong firm in absolute terms.
- The firms below the gate of Step 3 (fewer than 5 families in 2010–2018) are not on the quadrant; among the feasible firms this leaves out only Equinor, scored on its future alone in Step 4. The gate at 5 puts small portfolios on the y axis: firms near the present-score cut (Saipem, Exail) are read with the stability check.
- The cuts are medians of 28 firms: firms close to a cut are flagged by the stability check rather than read literally.
- The list of large groups is a judgement, written in the config so that anyone can change it and rerun.

## D. Use of generative AI

The code was written with an AI assistant from the course notebook 50 §8.1 and reviewed by the team; the list of large groups and the reading of the quadrant are team decisions.
