# Technical appendix · Step 6 · Strategic analysis and recommendation (working notes)

Team 39 · Underwater drones · client: Fincantieri. Notebook `notebooks/06_step6_recommendation.ipynb`; code `src/recommend.py`, `src/quadrant.py`; parameters `config/step6.yaml`. No new PATSTAT query: the step reads the tables of Steps 1–5 and the extracts cached by Steps 2 and 4.

**In one line.** Fincantieri should **ally with Saipem** (Saipem7 after the merger), a stable Visionary of the quadrant: an alliance with co-development of a resident drone for the protection of critical underwater infrastructure, with a joint offer to the Italian Navy; Kongsberg Maritime is the second partner to watch.

## A. Design choices

| Choice | Value | Kick-off / theory | Why |
|---|---|---|---|
| Candidates | feasible for the client (not CN/RU), on the quadrant of Step 5, future score above its median, ≥ 3 newest families | "pick the most promising company on the quadrant; justify the pick from its position, not from its fame" | firms building the technologies of tomorrow, on a future score that does not rest on one or two families |
| Deal status | `deal_status` in the config, with sources (C) | – | PATSTAT shows who filed, not who owns the firm today: a firm being bought by someone else is no longer a target |
| Pick | **Saipem**, as an **ally** | course reading: a Visionary that is not a large group is an *acquisition target?*, a Challenger or a large Visionary a *partner?* | team decision: the only *partner?* that is Italian, already linked to the client (MoU 2024) and complementary to it; Exail, the only feasible firm small enough to buy, signed with Thales (6 Jul 2026) |
| Position of the pick | the scores of Steps 3–4, as for every firm; the merger with Subsea 7 is not in the scores | "justify the pick from its position on the quadrant" | the firms of Steps 2–5 are the organisations that control the patents today; a pro forma Saipem7 was considered and dropped for this reason |
| Core competences (3.1–3.3) | access to many markets: CPC subclasses and main groups, offices per family, share at 2+ offices; hard to imitate: RTA, share of highly cited families (target of Step 4), other sector firms citing the portfolio, persistence; customer value: main CPC groups linked to products (`product_features`) | Prahalad & Hamel (1990), three tests; Patel & Pavitt (1997) | each test with the simplest measure the kick-off names; the link to products is a judgement, written in the config with sources |
| VRIO (3.4) | V: future score above the median; R: a specialised subclass (RTA > 1) where at most 5 other quadrant firms are specialised; I: at most 5 firms of the sector filed in 2018–2022 in the combination of the pick's largest and most specialised subclasses; O: qualitative | lecture *Step 6 · Matching the client's needs* (7 Dec 2026); Barney (1991); technology fusion (Prahalad & Hamel) | the patent evidence the lecture names for each letter; "a few" = 5 (`vrio_few_firms`) is our threshold; the combination rule was fixed before the run |
| Fit (4.1) | cosine of CPC subclass profiles with the client; share of the candidate's technologies new to the client | Teece (1986): complementary assets | close enough to integrate, new enough to add |
| Client portfolio | families, in all of PATSTAT, of Fincantieri (with WASS) and of the four firms it agreed to buy in July 2026 (Step 2, 5.2b) | – | the client as it will be after its 2026 acquisitions |
| AS-IS → TO-BE (4.2) | unit: CPC subclass where the client (≥ 2 families) or the pick (≥ 3) files; x: maturity = relative recency in the sector, 2003–2022 (Step 2, 6.3); y: client's RTA (> 1 differentiating); arrow: RTA with the pick's families added | lecture: "Map the client: from AS-IS to TO-BE"; theory slides *Strategy*: maturity × competitive position | the project slide puts appropriability on x, the theory slide maturity: we use maturity because the data measure it; appropriability enters through Teece (5) |
| Overlap (4.3) | acquirer overlap: share of the candidate's main groups where the client files; target overlap: share of the client's sector groups where the candidate files; high / low against the candidates' median | lecture; Sears & Hoetker (2014); Cohen & Levinthal (1990) | the lecture's patent measure, in both directions as the matrix needs |
| Pick against the highest future score (4.4) | if another candidate has a higher future score, both compared on Sections 3–4 and deal status | "justify the pick from its position on the quadrant" | answers the obvious question of the reader |
| Form of the deal (5) | stance (core / non-core, specialised / generic), scope, size, experience, ambidexterity, VRIO and overlap in one table → form | lecture: "core is owned, specialised is shared, generic is bought" and the forms of deal; Teece (1986); Bhaskaran & Krishnan (2009) | the lecture's chain from the client's map to the form of the deal; the stance is the team's reading (sources in C) |
| Risks (5) | (1) dependency and IP governance; (2) freedom to operate: families of others in the pick's 3 main groups, priority 2007+ (within the 20-year term in 2026), with a member at EP or US | kick-off: "two risks, e.g. litigation, freedom to operate, dependency, valuation" | two of the kick-off's examples, the second measured on the data; valuation does not apply to an alliance |

## B. Results

Variant run of 14 December 2026 (branch `variant/course-gate`): the 40 firms are the first by families 2015–2022 (Step 2), the gate of Step 3 is 5 families in 2010–2018, and only the firms scored on both axes are on the quadrant (Step 5). Tables in `outputs/tables/step6_*.csv`; key numbers in `step6_key_results.csv`.

**Candidates (2).** Kongsberg Maritime (240), Raytheon (182), Saudi Aramco (130), Saipem (129), Kawasaki HI (128), BAE Systems (124), TKMS (117), Exail (116, being bought by Thales), Oceaneering (99); median future score 80. Saipem and BAE Systems are Visionaries (*partner?*); the other seven are Leaders, for which the course suggests no deal. Equinor (79) is not on the quadrant (3 families in 2010–2018).

**Saipem on the quadrant (2).** 6 newest families, future score 129 (8th of 40), present score 70.0 (cut 70.8; 16th of 28): a **Visionary**, stable in 88% of the variants of Step 5. With the gate of Step 3 at 10 it is a Visionary below the gate: the reading does not depend on the gate.

**Core competences (3.1).**

| | families | newest | CPC subclasses | main groups | offices per family | at 2+ offices (%) | highly cited (%) | sector firms citing it | persistence |
|---|---|---|---|---|---|---|---|---|---|
| **Saipem** | 18 | 6 | 14 | 31 | 3.12 | 83 | 17 | 37 | 0.60 |
| Kongsberg Maritime | 11 | 4 | 19 | 35 | 4.64 | 82 | 9 | 13 | 0.25 |
| Raytheon | 27 | 5 | 26 | 56 | 3.00 | 52 | 7 | 21 | 0.69 |
| Saudi Aramco | 17 | 3 | 26 | 50 | 4.57 | 71 | 24 | 33 | 1.00 |
| Kawasaki HI | 24 | 6 | 11 | 25 | 3.33 | 75 | 4 | 40 | 0.50 |
| BAE Systems | 31 | 18 | 23 | 36 | 1.62 | 23 | 0 | 19 | 0.45 |
| TKMS | 88 | 11 | 35 | 73 | 3.19 | 68 | 5 | 78 | 0.76 |
| Exail | 21 | 7 | 9 | 19 | 3.76 | 100 | 0 | 24 | 0.48 |
| Oceaneering | 48 | 6 | 32 | 61 | 2.07 | 50 | 10 | 69 | 0.67 |
| sector | | | | | 1.31 | 11 | 17 | | |

Saipem among the 9 candidates: 6th on offices per family, 2nd on highly cited, 4th on citing firms, 5th on persistence. International families and an impact in line with the sector, on a small portfolio (0.9 families a year): its value is in the newest filings.

**Specialisation and products (3.2–3.3).** RTA: F16L 19.0 (pipes laid and repaired under water), E21B 6.3 (wells), B63B 2.0, B63G 1.9. Among the candidates only the energy firms share F16L or E21B (Saudi Aramco, Oceaneering, Kongsberg Maritime); the defence firms do not. Main groups: B63G8 (11), F16L1 (4), B63B27 (3), B63C11 (3), B63B21, E21B33, E21B19, G01V1 (2 each): resident drones for inspection, maintenance and repair of subsea installations (links in `product_features`).

**VRIO (3.4): a temporary advantage.**

| | Patent evidence | Answer |
|---|---|---|
| V | future score 129 (median 80); 3.12 offices per family (sector 1.31); highly cited 17% (sector 17%) | yes, in the newest filings |
| R | other quadrant firms (of 39) also specialised: B63G 28, B63B 21, **F16L 5**, **E21B 5** | yes, in F16L and E21B: where its drones are used, not the vehicle itself |
| I | firms filing in 2018–2022 in both B63G and F16L: **11** (among them Baker Hughes, CNOOC, DeepOcean, Equinor, Exail, Kawasaki HI) | no: the fusion is already pursued, mostly by offshore energy firms |
| O | Sonsub designs, builds and operates the Hydrone drones; Hydrone-R under a long-term Equinor contract; Hydrone-D selected by the Italian Navy | yes (qualitative) |

Many of these families use a ROV as one step of a subsea method: they show know-how on where and how the drone works, which the client lacks. A temporary advantage is a reason to access it through a contract, not to pay to own it.

**Fit (4.1–4.3).** Client portfolio: 117 families, mainly B63B (49), B63H (16), F42B (15), B63G (13), H01M (10). Saipem: closeness 0.49, 39% new to the client (2nd after Saudi Aramco, 51%, the farthest at 0.35; Exail is the closest, 0.70, but adds 12%). AS-IS the client is basic in the vehicles (B63G 0.34, B63C 0.07, G05D 0.14); Saipem raises B63C (→ 0.19) and B63G (→ 0.55), both current hot topics, and E21B (1.93 → 2.51), and turns F16L from basic to differentiating (0 → 2.53). Overlap: acquirer 29%, target 7% (medians 33% / 11%): **low absorptive capacity, high diversity, room for innovation, low conflict** (Nvidia–Mellanox): the client must invest to absorb, hence engineers from both sides.

**Saipem against Kongsberg Maritime (4.4).**

| | Saipem | Kongsberg Maritime |
|---|---|---|
| quadrant, reading (stability) | Visionary, *partner?* (88%) | Leader, no reading (62%; else Visionary) |
| present / future score | 70.0 / 129 | 75.0 / 240 |
| newest families / families in the sector | 6 / 18 | 4 / 11 |
| growth vs sector (Step 4) | 1.79 | 0.71 |
| persistence / citing firms / highly cited (%) | 0.60 / 37 / 17 | 0.25 / 13 / 9 |
| closeness / new to the client (%) / overlap | 0.49 / 39 / low-low | 0.54 / 38 / low-low |

Kongsberg is above on both axes, but as an unstable Leader, on a thin base (4 newest families, growth below the sector, low persistence, few citing firms). After the demerger of April 2026 its AUVs stayed with KONGSBERG, and it competes with the client in underwater vehicles; Saipem is complementary and already linked to the client. **The pick stays Saipem; Kongsberg Maritime is the second partner to watch.**

**Form of the deal and recommendation (5).** Stance: resident drones for subsea infrastructure are non-core and specialised for the client today, becoming strategic (WSense, Next Geosolutions); Saipem is larger than the client and its advantage is temporary → **alliance with co-development** (innovation sharing: both firms put engineers on a product with ambiguous specifications) and a **joint offer to the Italian Navy**; a joint venture later, if the programme grows after the merger. Arguments: (1) position: stable Visionary, *partner?*; (2) competences: rare in subsea works, international families, a temporary advantage; (3) fit: 39% new to the client, raises it where it is weakest, low conflict. Risks: (1) dependency and IP governance, made concrete by Hydrone-D, which Saipem already sells to the Navy on its own: mitigated by the joint offer and an IP contract (background, foreground, sideground, postground); (2) freedom to operate: **1,048 families** of others in B63G8, F16L1 and B63B27 with priority 2007+ and a member at EP or US (main holders thyssenkrupp/Atlas 44, Raytheon 25, Oceaneering 22): an FTO search at the start of the co-development. Also to watch: 6 newest families only; the merger absorbing management in 2027; B63B27 and B63B21 among the segments losing share, none among those gaining.

**The client's three questions (6).**

1. *How is the sector doing overall?* Growing: 122 families in 2010, 1,244 in 2022, +21% a year against +6% for all patents (Step 1); unconcentrated and fragmented (HHI 92 out of 10,000, CR4 16.3%), consolidating since about 2000, stable in the last decade (Step 2).
2. *Which segments are growing, and which are fading?* Gaining share: G05D1, G06N3, B63B3, G06F30, G06T7; losing: B63B59, B25J11, B25J9, B63B27, B63B21 (Step 2, Section 6).
3. *Who are the emerging players to buy or partner with?* Ally with Saipem; Exail, the only feasible firm small enough to buy, is being bought by Thales; second partner to watch: Kongsberg Maritime; others: Raytheon, Saudi Aramco, Kawasaki HI, BAE Systems, TKMS, Oceaneering.

## C. Sources (checked 9 Dec 2026; Kongsberg 14 Dec 2026)

The works of theory are listed in `docs/references.md`.

| Fact | Source |
|---|---|
| Thales signed on 6 Jul 2026 for the Gorgé family's 35.51% of Exail (EUR 134 per share), to be followed by a tender offer for 100%; EV EUR 3.9bn; closing of the stake expected in Q3 2027. Safran's exclusive talks (26 Jun) ended on 3 Jul 2026 | [Thales press release](https://www.thalesgroup.com/en/news-centre/press-releases/thales-acquire-gorge-familys-stake-exailwith-view-launching-tender-offer); [Inside Unmanned Systems](https://insideunmannedsystems.com/thales-to-acquire-exail-in-e3-9-billion-deal-beating-out-safran/) |
| Exail: revenue EUR 503m (2025); A9-M and A18-M AUVs, DriX USVs, mine countermeasures, inertial navigation | Exail annual results (18 Mar 2026) |
| French screening of foreign investment: control of a French company in a sensitive sector needs authorisation (Decree 2026-718 widened the scope): a bid for Exail would need it | [Skadden, Aug 2026](https://www.skadden.com/insights/publications/2026/08/france-tightens-fdi-control) |
| Saipem and Subsea 7 merger into Saipem7: agreement of 24 Jul 2025, about EUR 21bn combined revenue (2024); completion targeted early 2027 | [Maritime Executive, 24 Jul 2025](https://maritime-executive.com/article/saipem-and-subsea-7-agree-to-merger-terms-to-form-offshore-giant); [OE Digital, 19 Nov 2026](https://www.oedigital.com/news/544461-saipem-subsea7-target-early-2027-merger-completion) |
| Fincantieri and Saipem MoU (19 Mar 2024) on autonomous subsea vehicles, signed at the Italian Navy headquarters | [Saipem press release](https://www.saipem.com/en/media/press-releases/2024-03-19/fincantieri-and-saipem-collaboration-subsea-domain); [Naval News](https://www.navalnews.com/naval-news/2024/03/fincantieri-and-saipem-collaboration-in-the-subsea-domain/) |
| Hydrone programme (Sonsub, Marghera and Trieste): Hydrone-R resident drone on Equinor's Njord field since 2019, contract extended through 2034 (Nov 2026) | [Equinor, Oct 2019](https://www.equinor.com/news/archive/2019-10-wireless-subsea-drone); [World Oil, 25 Nov 2026](https://worldoil.com/news/2026/11/25/saipem-wins-equinor-extension-for-njord-subsea-drone-services-through-2034/) |
| Hydrone-D, hybrid AUV-ROV for mine countermeasures and infrastructure inspection, selected by the Italian Navy for its new-generation minehunters (Seafuture 2025) | [EDR Magazine](https://www.edrmagazine.eu/seafuture-2025-saipems-sonsub-unveils-hydrone-d-mcm-for-italian-navy) |
| Fincantieri: revenue EUR 9.2bn (2025), about EUR 500m capital increase (Feb 2026); majority stakes in Next Geosolutions, WSense, Graal Tech and Defcomm (Jul 2026), after WASS (2025) | [Fincantieri, 2025 results](https://www.fincantieri.com/en/newsroom/press-releases/2026/2025-financial-results-approved); Fincantieri press release (Jul 2026) |
| Kongsberg Maritime demerged from Kongsberg Gruppen and listed on Oslo Børs on 23 Apr 2026 (Norwegian state about 50%); the AUVs (HUGIN, Kongsberg Discovery) stay with KONGSBERG | Kongsberg press release on the demerger; MarketScreener (23 Apr 2026) |

## D. Limitations

- Saipem's present score rests on 5 families in 2010–2018 and is just below the cut: its quadrant is stable (88%), but the value should not be read to the decimal. After the merger the client will deal with Saipem7, whose portfolio also includes Subsea 7's.
- All measures are taken inside the sector of Step 0 (the client: all of PATSTAT): competences outside underwater drones are not seen.
- Kongsberg Maritime's families do not tell whether they went to Kongsberg Maritime or to KONGSBERG at the demerger: its future score may include AUV families that now belong to KONGSBERG.
- VRIO thresholds ("a few" = 5 firms; the last 5 complete years) are ours, and O is qualitative. The link of CPC groups to products and the strategic stance are team judgements.
- Freedom to operate is a screen of families that could still be in force at EP or US, without checking legal status or claims: not a legal opinion.
- Deal status changes fast: the facts in C are as of the dates above.

## E. Use of generative AI

The code was written with an AI assistant and reviewed by the team; the web sources in C were collected with the assistant and checked by the team; the pick (Saipem, ally), the strategic stance and the links to products are team decisions.
