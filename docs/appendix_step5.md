# Technical appendix · Step 5 · Magic Quadrant (working notes)

Team 39 · Underwater drones · client: Fincantieri. Notebook `notebooks/05_step5_magic_quadrant.ipynb`; code `src/quadrant.py`; parameters `config/step5.yaml`. Course reference: `tutorial_5/50_predicting_future_value.ipynb` §8.1. No PATSTAT query: the step reads the tables of Steps 2–4.

## A. Design choices

| Choice | Value | Course (notebook 50 §8.1) | Why |
|---|---|---|---|
| Axes | y = present score (Step 3), x = future score (Step 4), unchanged | same | the two scores are built and tested in their own steps |
| Cuts | medians of the firms scored on both axes; high = strictly above | same | half of the firms on each side: the quadrant ranks relative to the field |
| Firms | the 40 of the Step 2 shortlist: the ones scored in Step 3 on both axes, the others (below the gate of Step 3, fewer than 10 families in 2010–2018) in a band under the plot, at their future score | the firms scored in the present score | the firms below the gate include recent entrants with strong newest filings, exactly what a buyer looks for; they have a small portfolio today, so they belong to the lower half, but they do not move the cuts |
| Reading | Visionary not large → *acquisition target?*; Challenger or large Visionary → *partner?* | same | course rule; a question mark, not a recommendation: Step 6 decides |
| Large groups | `large_groups` in the config: too large, or too strategic for their state, for Fincantieri (revenue EUR 9.2bn in 2025) to buy | `LARGE` set by hand | team decision, to be confirmed in Step 6 |
| Not feasible | firms of countries where a deal is not feasible (Step 2) in grey, no reading | – | they stay on the quadrant as competitors |
| Few newest families | hollow marker below `min_newest_families` (Step 4) | warning in 50 §5.2 | a future score on 1–2 families is fragile |
| Bubble size | families of the firm in the sector | kick-off illustration | size at a glance, without a third axis |
| Labels | one line, the reading shown by the colour; names of the grey firms in the band left to the table; a label moves to the first free place near its point | labels with the reading | readable in the deck |
| x-axis | cut at `x_cap` = 300, value written next to the firm | – | one outlier in Step 4 (CRRC, 680) would squeeze all the other firms |
| Client | not on the quadrant | De'Longhi is one of the scored firms | Fincantieri has one family in the sector (Step 2, 5.2b): a buyer, not a player |
| Stability | each scored firm redrawn with the 8 weightings of Step 3 × the 2 versions of Step 4 (16 quadrants); stable if the same quadrant in ≥ 75% | robustness of 40 §9 for the present score | a firm near a cut can change quadrant with a small change of method; Step 6 should rely on stable positions |

## B. Results

Variant run of 14 December 2026 (branch `variant/course-gate`): the 40 firms are the first by families 2015–2022 (Step 2), firms named with the harmonisation of Step 2.

**Firms (2).** 22 firms scored on both axes, 18 below the gate of Step 3 (future score only). Cuts (medians of the 22): present 71.7, future 78.6. Rank correlation between present and future: 0.28: the two axes say different things, as the lecture expects.

**Quadrants (3).** 8 Leaders, 3 Challengers, 3 Visionaries and 8 Niche players among the scored firms; below the gate, 13 Visionaries and 5 Niche players.

| Quadrant | Feasible for the client (reading) | Not feasible (CN, RU) |
|---|---|---|
| Leaders | Raytheon, Saudi Aramco, Kawasaki HI, TKMS, Oceaneering; Magseis FF and Boeing on fewer than 3 newest families | CSSC |
| Challengers (*partner?*) | Subsea 7, Seabed Geosolutions, CGG: high present score, one or no newest family | – |
| Visionaries | *acquisition target?*: **Exail** (116, below the gate); *partner?* (large groups, all below the gate): Kongsberg Maritime (240), Saipem (129), BAE Systems (124), Equinor (79) | State Grid, Deepinfar, CNOOC; below the gate CRRC (613), China Huaneng Group, Qingdao Pengpai and seven other firms |
| Niche players | Artificial Intelligence Robot (2 newest families), Naval Group, LIG Nex1, Hanwha | China Southern Power Grid, CETC Ocean, Hangzhou Changdong, Dongguan Qiqu; below the gate Tianjin Hanhai, Robosea, Rubin (RU), Shanghai Auto Subsea, Nantong |

**Stability (4).** 18 of 22 scored firms keep their quadrant in at least 75% of the 16 variants. Not stable: Naval Group (38%, else Visionary), Boeing (50%, else Challenger), TKMS and Magseis FF (62%, else Visionary).

**Reading for Step 6.** The feasible Visionaries are the pool Step 6 chooses from: one acquisition target (**Exail**, 7 newest families) and four large groups to partner with. Kongsberg Maritime has the highest future score among them, Saipem the second, both below the gate of Step 3 (5 families in 2010–2018 each). Two of the three Challengers have changed hands (Step 3: Viridien, PXGEO) and have no newest family: a strong portfolio of the past, not a capability still growing in the sector. Artificial Intelligence Robot stays a Niche player (2 newest families).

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
- The firms below the gate of Step 3 have no present score: their vertical position in the band carries no value.
- The cuts are medians of 22 firms: firms close to a cut are flagged by the stability check rather than read literally.
- The list of large groups is a judgement, written in the config so that anyone can change it and rerun.

## D. Use of generative AI

The code was written with an AI assistant from the course notebook 50 §8.1 and reviewed by the team; the list of large groups and the reading of the quadrant are team decisions.
