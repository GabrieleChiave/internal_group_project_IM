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

PROD run of 12 December 2026 (firms named with the harmonisation of Step 2).

**Firms (2).** 24 firms scored on both axes, 16 below the gate of Step 3 (future score only). Cuts (medians of the 24): present 71.9, future 78.7. Rank correlation between present and future: 0.11: the two axes say different things, as the lecture expects.

**Quadrants (3).** 7 Leaders, 5 Challengers, 5 Visionaries and 7 Niche players among the scored firms; below the gate, 12 Visionaries and 4 Niche players.

| Quadrant | Feasible for the client (reading) | Not feasible (CN) |
|---|---|---|
| Leaders | Raytheon, Saudi Aramco, Kawasaki HI, TKMS; Thales and Boeing on fewer than 3 newest families | CSSC |
| Challengers (*partner?*) | Subsea 7, IHI, CGG, Lockheed Martin, Seabed Geosolutions: high present score, few or no newest families | – |
| Visionaries | *acquisition target?*: **Exail** (129, below the gate); *partner?* (large groups): Saipem, BAE Systems (both below the gate), Oceaneering | State Grid, Deepinfar, CNOOC, China Southern Power Grid; below the gate CRRC (680), China Huaneng Group and six other firms |
| Niche players | Artificial Intelligence Robot (2 newest families), Naval Group, LIG Nex1, Hanwha, Samsung HI; below the gate Mitsubishi HI, Mitsui, Schlumberger | CETC Ocean, Hangzhou Changdong, Robosea |

**Stability (4).** 17 of 24 scored firms keep their quadrant in at least 75% of the 16 variants. Not stable: Naval Group (38%, else Visionary), Samsung HI, Oceaneering, Thales and China Southern Power Grid (50%; else Challenger, Leader, Visionary, Niche player), TKMS (62%, else Visionary), IHI (62%, else Niche player).

**Reading for Step 6.** Three of the five Challengers (CGG, Seabed Geosolutions, Lockheed Martin) have **no** newest family: a strong portfolio of the past, not a capability that is still growing in the sector. Two of them have changed hands (Step 3: Viridien, PXGEO). The only acquisition target among the feasible firms is **Exail** (7 newest families). Artificial Intelligence Robot, a possible target in the earlier run, is now a Niche player, because the future-score cut rose from 66 to 79 (2 newest families). Raytheon becomes a stable Leader with 5 newest families, once its US subsidiaries are merged.

## B2. Sizes used for the list of large groups (checked 9 Dec 2026)

| Firm | Size | In `large_groups`? | Source |
|---|---|---|---|
| Fincantieri (client) | revenue EUR 9.2bn (2025); EUR 500m capital increase (Feb 2026) for selective acquisitions | – | Fincantieri, 2025 results press release (25 Mar 2026) |
| Oceaneering International | revenue USD 2.8bn (2025); market value USD 3.4–4.8bn (2026) | yes | Oceaneering, Q4 and FY 2025 results; market data |
| Exail Technologies | revenue EUR 503m (2025); market value about EUR 2.1–2.3bn (2026) | no: possible target; French screening of foreign investment is a risk (defence supplier, mine countermeasures) | Exail, 2025 annual results (18 Mar 2026); market data |
| CGG (Viridien) | revenue USD 1.07bn (2025); market value about USD 0.7–1.0bn (2026) | no | Viridien, 2025 annual results (26 Feb 2026); market data |

## C. Limitations

- The quadrant is relative: a Niche player of this field can still be a strong firm in absolute terms.
- The firms below the gate of Step 3 have no present score: their vertical position in the band carries no value.
- The cuts are medians of 24 firms: firms close to a cut are flagged by the stability check rather than read literally.
- The list of large groups is a judgement, written in the config so that anyone can change it and rerun.

## D. Use of generative AI

The code was written with an AI assistant from the course notebook 50 §8.1 and reviewed by the team; the list of large groups and the reading of the quadrant are team decisions.
