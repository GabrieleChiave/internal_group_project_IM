# Technical appendix · Step 6 · Strategic analysis and recommendation (working notes)

Team 39 · Underwater drones · client: Fincantieri. Notebook `notebooks/06_step6_recommendation.ipynb`; code `src/recommend.py`, `src/quadrant.py`; parameters `config/step6.yaml`. No new PATSTAT query: the step reads the tables of Steps 1–5 and the cached extracts of Steps 2 and 4.

## A. Design choices

| Choice | Value | Kick-off / theory | Why |
|---|---|---|---|
| Candidates | feasible for the client, on the quadrant of Step 5, future score above its median, ≥ 3 newest families | "justify the pick from its position on the quadrant, not from its fame" | firms building the technologies of tomorrow, on a future score that does not rest on one or two families |
| Deal status | `deal_status` in the config, checked on 9 Dec 2026 (sources in C) | – | PATSTAT shows who filed, not who owns the firm today: a firm being bought by someone else is no longer a target |
| Pick | **Saipem**, a Visionary of the quadrant, as an **ally** (alliance with co-development) | "a Visionary may be an acquisition target; a Leader or Challenger may be a partner: argue your case" | team decision (9 Dec 2026), after Exail, the only solid acquisition target of Step 5, signed with Thales (6 Jul 2026); Saipem is a large group, so the course reading for a large Visionary is *partner?* |
| Position of the pick | exactly as in Step 5: future score of Step 4 and present score of Step 3 (5 families in 2010–2018: on the quadrant with the gate at 5 of this variant; below the gate of 10 on the main branch) | "justify the pick from its position on the quadrant, not from its fame" | the pick scored with the same rules as every other firm; the merger with Subsea 7 (Saipem7, closing targeted 2027) is context and risk of the deal, not part of the scores, because the firms of Steps 2–5 are the organisations that control the patents today (Step 2). A pro forma score of Saipem7 was considered and dropped for this reason |
| Access to many markets | CPC subclasses and main groups; offices per family and share at 2+ offices | breadth of CPC classes and application domains | breadth of technologies and of the markets where the firm protects them (globalization of notebook 40 §7.1) |
| Hard to imitate | RTA by CPC subclass inside the sector; share of highly cited families (target of Step 4); other sector firms citing the portfolio; persistence (share of the years since entry with a family) | RTA (Patel & Pavitt, 1997), citation centrality, persistence over time | each measure named in the kick-off, in its simplest form |
| Customer value | main CPC groups of the pick, linked by the team to products (`product_features`, filled after the PROD run) | "link patented technologies to product features and segments" | the link is a judgement: written in the config, with sources |
| Fit | cosine similarity of CPC subclass profiles with the client's portfolio; share of the candidate's technologies new to the client | Teece (1986): fit and complementary assets | close enough to integrate, new enough to add |
| Client portfolio | families, in all of PATSTAT, of Fincantieri (with WASS) and of the four firms it agreed to buy in July 2026 (Step 2, 5.2b) | – | the client as it will be after its 2026 acquisitions |
| VRIO (3.4) | V: future score above the median of Step 5 (with offices per family and highly cited share as context); R: at least one subclass where the pick is specialised (RTA > 1) and at most 5 of the other quadrant firms are; I: at most 5 firms of the sector filed in 2018–2022 in the combination of the pick's largest specialised subclass and its most specialised one (highest RTA); O: qualitative, with sources (C) | lecture *Step 6 · Matching the client's needs* (7 Dec 2026): VRIO from a technological perspective; Barney (1991); Prahalad & Hamel (1990) on technology fusion | each letter with the patent evidence the lecture names (value proxies, concentration, many firms in similar fields); "a few" = 5 firms (`vrio_few_firms`), a threshold of ours, stated in the config; the combination rule was fixed before the TIP run |
| AS-IS → TO-BE map (4.2) | unit: CPC subclass of the sector where the client (≥ 2 families) or the pick (≥ 3) files; x: technological maturity = relative recency of the subclass in the sector, 2003–2022 (Step 2, 6.3); y: client's RTA against the sector (> 1 differentiating); bubble: client families; arrow: client's RTA with the pick's families added | lecture: "Map the client: from AS-IS to TO-BE"; theory slides *Strategy*, "Managing dynamic capabilities" (maturity × competitive position) | the lecture's project slide puts appropriability on x, the theory slide maturity: we use maturity because the patent data measure it (Step 2), while appropriability by technology would need a proxy of our own; appropriability enters the choice of the deal through Teece (5) |
| Overlap (4.3) | acquirer overlap = share of the candidate's main groups (sector) where the client files; target overlap = share of the client's main groups that appear in the sector where the candidate files; high / low against the median of the candidates (a value on the median is read as low and flagged) | lecture: "consider the acquirer–target overlap"; Sears & Hoetker (2014); Cohen & Levinthal (1990) | the lecture's own patent measure, taken in both directions as the matrix needs |
| Form of the deal (5) | stance: underwater defence is core for the client, resident drones for subsea infrastructure are non-core and specialised today, though becoming strategic (WSense, Next Geosolutions, July 2026) → ally, with a joint venture left open; size, scope, experience, ambidexterity (share of the newest families with a subclass new to the firm) in one table; Teece on weak appropriability; alliance with co-development (innovation sharing) and a joint offer to the Italian Navy, joint venture as a later option | lecture: "core is owned, specialised is shared, generic is bought" and the five forms (acquisition, corporate venturing, alliance, JV, co-development); Teece (1986); Bhaskaran & Krishnan (2009) | the lecture's chain from the client's map to the form of the deal; the stance is the team's reading of the client's business (sources in C) |
| Risks (5) | (1) dependency and IP governance; (2) freedom to operate: families of other applicants in the pick's 3 main groups, still within the 20-year term at the time of the deal (priority 2007+, `fto_as_of` 2026), with a member at EP or US, and their main holders; "also to watch": thin patent base, merger, segments losing share | kick-off: "two risks: e.g. litigation, freedom to operate, dependency, valuation"; lecture: freedom to operate, relationship, price | two of the kick-off's examples, the second measured on the data; price (winner's curse) does not apply to an alliance |

## B. Results

Variant run of 14 December 2026 (branch `variant/course-gate`: the 40 firms are the first by families 2015–2022, Step 2; the gate of Step 3 is 5 families; only the firms scored on both axes are on the quadrant, Step 5). Compared with the main run, Kongsberg Maritime enters the candidates; Saipem now has a present score (70.0, just below the cut 70.8) and stays a Visionary (*partner?*), stable in 88% of the variants; Exail becomes a Leader at the edge of the cut. Saipem's own patent measures do not change. The pick and its reading do not change; section 4.4 compares it with Kongsberg Maritime, the candidate with the highest future score.

**Candidates (2).** Feasible, on the quadrant, future score above the median (80), at least 3 newest families: Kongsberg Maritime (240), Raytheon (182), Saudi Aramco (130), Saipem (129), Kawasaki HI (128), BAE Systems (124), TKMS (117), Exail (116, being bought by Thales), Oceaneering (99). Equinor (79) is not on the quadrant (3 families in 2010–2018, below the gate of Step 3).

**Saipem (2).** The Step 4 future score is reproduced exactly from the family scores. Saipem: 6 newest families, future score 129 (8th of the 40 firms; cut 80), present score 70.0 (cut 70.8; 16th of 28): **Visionary**, stable in 88% of the variants of Step 5, reading *partner?* (large group), with BAE Systems; unlike it, Italian and linked to the client by the 2024 memorandum. The other candidates are Leaders, for which the course suggests no deal.

**Core competences (3.1).**

| | families | newest | CPC subclasses | main groups | offices per family | at 2+ offices (%) | highly cited (%) | sector firms citing it |
|---|---|---|---|---|---|---|---|---|
| **Saipem** | 18 | 6 | 14 | 31 | 3.12 (6th) | 83 | 17 (2nd) | 37 (4th) |
| Raytheon | 27 | 5 | 26 | 56 | 3.00 | 52 | 7 | 21 |
| Saudi Aramco | 17 | 3 | 26 | 50 | 4.57 | 71 | 24 | 33 |
| Kawasaki HI | 24 | 6 | 11 | 25 | 3.33 | 75 | 4 | 40 |
| BAE Systems | 31 | 18 | 23 | 36 | 1.62 | 23 | 0 | 19 |
| TKMS | 88 | 11 | 35 | 73 | 3.19 | 68 | 5 | 78 |
| Exail | 21 | 7 | 9 | 19 | 3.76 | 100 | 0 | 24 |
| Oceaneering | 48 | 6 | 32 | 61 | 2.07 | 50 | 10 | 69 |
| Kongsberg Maritime | 11 | 4 | 19 | 35 | 4.64 | 82 | 9 | 13 |
| sector | | | | | 1.31 | 11 | 17 | |

Saipem's families are international (3.12 offices per family, 6th of 9; 83% filed at two or more offices) and its past impact is in line with the sector: 17% of its labelled families became highly cited (sector 17%, 2nd among the candidates), 37 other firms of the sector cite it (4th of 9); its persistence is 0.60 (5th). The value of a Visionary is in the newest filings (6 newest families, future score 129).

**RTA (3.2).** Saipem is specialised in F16L (pipes, laying and repair under water: 19.0), E21B (wells: 6.3), B63B (vessels and their equipment: 2.0) and B63G (underwater vessels: 1.9): the underwater vehicle subclasses of the sector plus subsea construction and well work, which the defence candidates lack.

**Main CPC groups (3.3).** B63G8 (11 families), F16L1 (4), B63B27 (3), B63C11 (3), B63B21 (2), E21B33 (2), E21B19 (2), G01V1 (2), B63B22 (1), B60L53 (1); product links in `product_features`.

**Fit (4).** Client portfolio (Fincantieri, WASS and the July 2026 acquisitions): 117 families, mainly B63B (49), B63H (16), F42B (15), B63G (13), H01M (10). Saipem: closeness 0.49, 39% of its technologies new to the client; Exail is closer (0.70) but adds less (12%); Kongsberg Maritime is close to Saipem (0.54, 38%); Saudi Aramco adds the most (51%) but is the farthest (0.35).

**VRIO (3.4).** V yes, R yes, I no, O yes: by the lecture's reading, **a temporary advantage**.

| | Patent evidence | Answer |
|---|---|---|
| V | future score 129 (8th of 40; median 80); 3.12 offices per family (sector 1.31); highly cited 17% (sector 17%) | yes, in the newest filings |
| R | specialised subclasses of Saipem and how many of the other 39 quadrant firms are specialised in them too: B63G (RTA 1.9) 28, B63B (2.0) 21, **F16L (19.0) 5**, **E21B (6.3) 5** | yes, in F16L and E21B: the fields where its drones are used, not the vehicle itself (B63G: 28 of the other 39 firms specialised) |
| I | firms filing in 2018–2022: B63G 321, B63B 165, E21B 31, F16L 25; in both B63G and F16L (largest + most specialised subclass): **11** (among them Baker Hughes, CNOOC, DeepOcean, Equinor, Exail, Kawasaki HI) | no: more than 5 firms already combine the two fields |
| O | Sonsub (Marghera, Trieste) designs, builds and operates the Hydrone drones; Hydrone-R under a ten-year Equinor contract; subsea services to the energy majors; already in defence with Hydrone-D, selected by the Italian Navy for its new-generation minehunters | yes (qualitative) |

Reading: Saipem is not rare in the underwater vehicle itself (B63G: 28 of the other 39 firms specialised); its distinctive fields are subsea construction and well work, where its drones are used (F16L: only 5 other quadrant firms specialised; E21B: 5). Many of these families use a ROV as one step of the method (e.g. to release equipment from the vessel): they show know-how on where and how the drone works, which the client lacks, not on the drone. But the fusion with underwater vehicles is already pursued by 11 firms, mostly from offshore energy: an advantage that can be imitated. This supports an alliance rather than an acquisition: there is no reason to pay to own an advantage that is temporary, while a contract gives access to it now.

**AS-IS → TO-BE (4.2).** 17 subclasses on the map (`step6_as_is_to_be.csv`, figure `step6_as_is_to_be.png`). AS-IS the client is differentiating (RTA > 1) in H04L, H04W, G06Q, H02K, G01S, B63H, B63B, H01M, E21B and F42B (the highest: F42B torpedoes 15.7, H01M batteries 13.9, B63B 3.1), and basic in the subclasses of the underwater vehicles themselves: B63G 0.34, B63C 0.07, G05D 0.14, H04B 0.78. Saipem raises the client's position in **B63C** (0.07 → 0.19), **B63G** (0.34 → 0.55), **F16L** (0 → 2.53, from basic to differentiating) and **E21B** (1.93 → 2.51). Maturity of these subclasses in the sector: B63C 1.05 and B63G 1.01 (current hot topics), F16L 0.89 (modest development), E21B 0.81 (mature). Reading: Saipem moves the client's bubbles where the client is weakest, the vehicles and underwater work, and adds a field (subsea construction) that the client does not have; it does not make the client differentiating in B63G or B63C on its own, so the client's own effort (WASS, Graal Tech) remains needed. Adding Saipem's 18 families slightly dilutes the client's other subclasses (e.g. F42B 15.7 → 13.6): an arithmetic effect, not a loss.

**Overlap (4.3).** The client has 143 main groups, 121 of them in groups that appear in the sector. Saipem: acquirer overlap 29% (the client files in 29% of Saipem's 31 groups; median of the candidates 33%), target overlap 7% (Saipem files in 7% of the client's sector groups; median 11%). Reading (lecture): **low absorptive capacity, high diversity, room for innovation, low conflict** (Nvidia–Mellanox). Two firms that know different things: the alliance has room to create something new with little conflict, but the client must invest in absorbing Saipem's knowledge (engineers on the co-development: the case for *innovation sharing*).

**The pick against the highest future score (4.4).** Kongsberg Maritime has the highest future score among the feasible candidates (240), but on 4 newest families; Saipem has 129 on 6.

| | Saipem | Kongsberg Maritime |
|---|---|---|
| quadrant, reading (stability) | Visionary, *partner?* (88%) | Leader, no reading (62%; else Visionary) |
| present score (cut 70.8) | 70.0 | 75.0 |
| future score (newest families) | 129 (6) | 240 (4) |
| families in the sector | 18 | 11 |
| growth vs sector (Step 4) | 1.79 | 0.71 |
| persistence | 0.60 | 0.25 |
| other sector firms citing it | 37 | 13 |
| highly cited (%) | 17 | 9 |
| offices per family | 3.12 | 4.64 |
| closeness / new to the client (%) | 0.49 / 39 | 0.54 / 38 |
| overlap | low / low | low / low |

Reading (team): Kongsberg Maritime is above Saipem on both axes, but it is not a stable Leader (a Visionary in 6 of the 16 variants), and as a Leader the course suggests no deal for it, while Saipem is a stable Visionary (*partner?*); the two firms have the same fit and overlap with the client. Kongsberg's future score rests on a thin base: 4 newest families, growth below the sector, low persistence, few citing firms; Saipem is above it on each of these, and on highly cited families. After the demerger of April 2026 the AUVs (HUGIN, Kongsberg Discovery) stayed with KONGSBERG, not with Kongsberg Maritime (C). Kongsberg is also a direct competitor of the client in underwater vehicles, while Saipem is complementary (subsea works) and already linked to the client by the 2024 memorandum. **The pick stays Saipem; Kongsberg Maritime is the second partner to watch.**

**Form of the deal (5).** Stance: non-core today, becoming strategic; specialised (team reading); scope 14 subclasses / 31 main groups; size 0.9 families a year in the sector (18 families since 2003); ambidexterity: 33% of the newest families in subclasses new to Saipem; VRIO: a temporary advantage; overlap: low/low. Form: **alliance with co-development (innovation sharing)** and a joint offer to the Italian Navy, a joint venture later if the programme grows after the merger (or if the competence becomes core for the client).

**Recommendation (5).** Fincantieri should **ally with Saipem** (Saipem7 after the merger), a Visionary that brings subsea construction and resident underwater drones: an alliance with the co-development of a resident drone for the protection of critical underwater infrastructure. Arguments: position (stable Visionary: future score 129, 8th of 40, present 70.0 just below the cut; reading *partner?*; Italian, MoU 2024); competences (3.12 offices per family, 6th of 9; specialised in F16L, E21B, B63B, B63G; VRIO a temporary advantage; past impact in line with the sector: 17% highly cited, 37 citing firms, 4th of 9); fit (39% new to the client, closeness 0.49; raises the client in B63C, B63G, F16L, E21B, basic → differentiating in F16L; overlap low/low). Risks: (1) dependency and IP governance, made concrete by Hydrone-D, which Saipem already sells to the Italian Navy on its own (C), mitigated first by a joint offer to the Navy; (2) freedom to operate: in B63G8, F16L1 and B63B27, **1,048 families** of other applicants with priority from 2007 (still within the 20-year term at the time of the deal) have a member at EP or US; main holders thyssenkrupp/Atlas (44), Raytheon (25), Oceaneering (22), Boeing (19), CGG (18). Also to watch: 6 newest families only; the merger absorbing management in 2027; B63B27 (3 families) and B63B21 (2) among the segments losing share, none in those gaining most.

**The client's three questions (6).**

1. *How is the sector doing overall?* Growing: 122 families in 2010, 1,244 in 2022, +21% a year against +6% for all patents (Step 1); concentration: unconcentrated and fragmented (HHI 92 out of 10,000, CR4 16.3%); consolidating since about 2000 by the course rule, stable in the last decade (Step 2).
2. *Which segments are growing, and which are fading?* Gaining share: G05D1, G06N3, B63B3, G06F30, G06T7; losing: B63B59, B25J11, B25J9, B63B27, B63B21 (CPC main groups, Step 2, Section 6).
3. *Who are the emerging players to buy or partner with?* Ally with Saipem (a Visionary on the quadrant, merging with Subsea 7 into Saipem7): an alliance with co-development of a resident drone for critical underwater infrastructure. Exail, the only feasible firm with a solid future score small enough to buy, is being bought by Thales. Second partner to watch: Kongsberg Maritime, the highest future score among the candidates (240) but on 4 newest families and a thinner, less persistent portfolio (4.4). Other partners worth watching: Raytheon, Saudi Aramco, Kawasaki HI, BAE Systems, TKMS, Oceaneering.

## C. Sources for the deal status and the recommendation (checked 9 Dec 2026)

All the works cited in the repository are listed in `docs/references.md`.

| Fact | Source |
|---|---|
| Thales signed a binding agreement on 6 Jul 2026 for the Gorgé family's 35.51% of Exail (EUR 134 per share), to be followed by a tender offer for 100%; EV EUR 3.9bn; closing of the stake expected in Q3 2027, of the offer by early 2028 | [Thales press release](https://www.thalesgroup.com/en/news-centre/press-releases/thales-acquire-gorge-familys-stake-exailwith-view-launching-tender-offer); [Inside Unmanned Systems](https://insideunmannedsystems.com/thales-to-acquire-exail-in-e3-9-billion-deal-beating-out-safran/) |
| Safran had entered exclusive talks for the same stake on 26 Jun 2026 (EUR 128.5 per share), ended without agreement on 3 Jul 2026 | Exail press release (26 Jun 2026); [Inside Unmanned Systems](https://insideunmannedsystems.com/thales-to-acquire-exail-in-e3-9-billion-deal-beating-out-safran/) |
| Exail: revenue EUR 503m (2025); products: A9-M and A18-M AUVs, DriX USVs, stand-off mine countermeasure systems, inertial navigation (Phins, Octans) | Exail annual results (18 Mar 2026); exail.com |
| Saipem and Subsea 7 merger into Saipem7: binding agreement announced 24 Jul 2025, about EUR 21bn combined revenue (2024); 13 of 16 antitrust approvals obtained, completion targeted early 2027 | [Maritime Executive, 24 Jul 2025](https://maritime-executive.com/article/saipem-and-subsea-7-agree-to-merger-terms-to-form-offshore-giant); [OE Digital, 19 Nov 2026](https://www.oedigital.com/news/544461-saipem-subsea7-target-early-2027-merger-completion) |
| Fincantieri and Saipem MoU (19 Mar 2024) on autonomous subsea vehicles and their integration with surface and underwater units, signed at the Italian Navy headquarters | [Saipem press release, 19 Mar 2024](https://www.saipem.com/en/media/press-releases/2024-03-19/fincantieri-and-saipem-collaboration-subsea-domain); [Naval News](https://www.navalnews.com/naval-news/2024/03/fincantieri-and-saipem-collaboration-in-the-subsea-domain/) |
| Saipem Hydrone programme (Sonsub, Saipem's centre for underwater technologies and robotics, Marghera and Trieste): Hydrone-R resident intervention drone, ten-year contract with Equinor for the Njord field (Oct 2019, with five 2-year options), extended through 2034 (Nov 2026), about 800 cumulative days on the seabed | [Equinor, Oct 2019](https://www.equinor.com/news/archive/2019-10-wireless-subsea-drone); [World Oil, 25 Nov 2026](https://worldoil.com/news/2026/11/25/saipem-wins-equinor-extension-for-njord-subsea-drone-services-through-2034/) |
| Saipem is already in the defence market: Hydrone-D, a hybrid AUV-ROV for mine countermeasures and inspection of critical underwater infrastructure, presented at Seafuture 2025, selected by the Italian Navy for its new-generation minehunters (NGM/C) | [EDR Magazine](https://www.edrmagazine.eu/seafuture-2025-saipems-sonsub-unveils-hydrone-d-mcm-for-italian-navy) |
| Fincantieri: majority stakes in Next Geosolutions, WSense, Graal Tech and Defcomm (Jul 2026, about EUR 600m), after WASS (2025) and Remazel (2024); Underwater segment revenue EUR 667m in 2025 | Fincantieri press release; Naval News; Marine Link |
| Fincantieri revenue EUR 9.2bn (2025); about EUR 500m capital increase (accelerated bookbuild, 18 Feb 2026) | [Fincantieri, 2025 results, 25 Mar 2026](https://www.fincantieri.com/en/newsroom/press-releases/2026/2025-financial-results-approved) |
| Theory for the form of the deal: VRIO (Barney, 1991, *Journal of Management* 17(1)); overlap and integration (Sears & Hoetker, 2014, *Strategic Management Journal* 35(1)); absorptive capacity (Cohen & Levinthal, 1990, *Administrative Science Quarterly* 35(1)); co-development arrangements (Bhaskaran & Krishnan, 2009, *Management Science* 55(7)); profiting from innovation (Teece, 1986, *Research Policy* 15(6)) | course slides *Innovation Management – Strategy* (Part 2) and lecture *Step 6 · Matching the client's needs* (7 Dec 2026) |
| Kongsberg Maritime demerged from Kongsberg Gruppen and listed on Oslo Børs on 23 Apr 2026, Norwegian state ownership unchanged (about 50%); the AUVs (HUGIN, Kongsberg Discovery) stay with KONGSBERG | Kongsberg press release on the demerger; MarketScreener (listing, 23 Apr 2026) |
| Equinor: Norwegian state oil company (state about 67%); operator of the Njord field, where Saipem's Hydrone-R works | Equinor annual report 2025; [Equinor, Oct 2019](https://www.equinor.com/news/archive/2019-10-wireless-subsea-drone) |
| French FDI screening: the acquisition of control of a French company in a sensitive sector by a foreign investor (EU investors included) needs authorisation; for non-EU/EEA investors in listed companies the trigger is 10% of voting rights, extended by Decree 2026-718 (30 Jul 2026) to French companies listed on some non-EU markets. Exail is a defence supplier listed in Paris: a bid by Fincantieri would need authorisation | [Skadden, Aug 2026](https://www.skadden.com/insights/publications/2026/08/france-tightens-fdi-control) |

## D. Limitations

- Saipem's present score rests on 5 families in 2010–2018 (the gate of this variant) and is just below the cut: its quadrant is stable (88%), but its vertical position should not be read to the decimal. With the gate at 10 it has no present score and is a Visionary below the gate: the same reading. After the merger the client will deal with Saipem7, whose portfolio also includes Subsea 7's (a Challenger of the quadrant).
- RTA, centrality and fit are measured inside the sector of Step 0 (and, for the client, in all of PATSTAT): a firm's competences outside underwater drones are not seen.
- Kongsberg Maritime's families are filed under names that do not tell whether they went to Kongsberg Maritime or to KONGSBERG at the demerger of April 2026: its future score may include AUV families that now belong to KONGSBERG.
- Deal status changes fast: the facts in C are as of 9 Dec 2026 (Kongsberg and Equinor: 14 Dec 2026).
- VRIO: the thresholds ("a few" = 5 firms; the last 5 complete years) are ours; O is qualitative. The map uses maturity, not appropriability, on the x axis (A). The overlap compares the candidates' sector families with the client's whole portfolio, restricted to the groups that appear in the sector.
- Freedom to operate: a screen of families that could still be in force at EP or US (priority in the 20 years before the deal, from 2007; no check of legal status or claims; the term runs from the filing date, close to the priority date), not a legal opinion.

## E. Use of generative AI

The code was written with an AI assistant and reviewed by the team; the web sources in C were collected with the assistant and checked by the team; the pick (Saipem, ally) and the strategic stance (5) are team decisions.
