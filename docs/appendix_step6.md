# Technical appendix · Step 6 · Strategic analysis and recommendation (working notes)

Team 39 · Underwater drones · client: Fincantieri. Notebook `notebooks/06_step6_recommendation.ipynb`; code `src/recommend.py`, `src/quadrant.py`; parameters `config/step6.yaml`. No new PATSTAT query: the step reads the tables of Steps 1–5 and the cached extracts of Steps 2 and 4.

## A. Design choices

| Choice | Value | Kick-off / theory | Why |
|---|---|---|---|
| Candidates | feasible for the client, future score above the median of Step 5, ≥ 3 newest families | "justify the pick from its position on the quadrant, not from its fame" | firms building the technologies of tomorrow, on a future score that does not rest on one or two families |
| Deal status | `deal_status` in the config, checked on 9 Dec 2026 (sources in C) | – | PATSTAT shows who filed, not who owns the firm today: a firm being bought by someone else is no longer a target |
| Pick | **Saipem**, a Visionary of the quadrant, as a **partner** | "a Visionary may be an acquisition target; a Leader or Challenger may be a partner: argue your case" | team decision (9 Dec 2026), after Exail, the only solid acquisition target of Step 5, signed with Thales (6 Jul 2026); Saipem is a large group, so the course reading for a large Visionary is *partner?* |
| Position of the pick | exactly as in Step 5: future score of Step 4, no present score (5 families in 2010–2018, below the gate of 10 of Step 3) | "justify the pick from its position on the quadrant, not from its fame" | the pick scored with the same rules as every other firm; the merger with Subsea 7 (Saipem7, closing targeted 2027) is context and risk of the deal, not part of the scores, because the firms of Steps 2–5 are the organisations that control the patents today (Step 2). A pro forma score of Saipem7 was considered and dropped for this reason |
| Access to many markets | CPC subclasses and main groups; offices per family and share at 2+ offices | breadth of CPC classes and application domains | breadth of technologies and of the markets where the firm protects them (globalization of notebook 40 §7.1) |
| Hard to imitate | RTA by CPC subclass inside the sector; share of highly cited families (target of Step 4); other sector firms citing the portfolio; persistence (share of the years since entry with a family) | RTA (Patel & Pavitt, 1997), citation centrality, persistence over time | each measure named in the kick-off, in its simplest form |
| Customer value | main CPC groups of the pick, linked by the team to products (`product_features`, filled after the PROD run) | "link patented technologies to product features and segments" | the link is a judgement: written in the config, with sources |
| Fit | cosine similarity of CPC subclass profiles with the client's portfolio; share of the candidate's technologies new to the client | Teece (1986): fit and complementary assets | close enough to integrate, new enough to add |
| Client portfolio | families, in all of PATSTAT, of Fincantieri (with WASS) and of the four firms it agreed to buy in July 2026 (Step 2, 5.2b) | – | the client as it will be after its 2026 acquisitions |

## B. Results

PROD runs of 9 December 2026, 16:16, 16:21 and 16:25 (same numbers; the later ones with the corrected answer to question 1, the product links and the segment check in risk 2).

**Candidates (2).** Feasible, future score above the median (66), at least 3 newest families: Saudi Aramco (148), Saipem (148), Kawasaki HI (146), BAE Systems (142), TKMS (133), Exail (133, being bought by Thales), Oceaneering (113), Equinor (90).

**Saipem (2).** The Step 4 future score is reproduced exactly from the family scores. Saipem: 6 newest families, future score 148 (6th of the 40 firms; cut 66), no present score (below the gate of Step 3): **Visionary**, reading *partner?* (large group), with BAE Systems, Oceaneering and Equinor; unlike them, Italian and linked to the client by the 2024 memorandum.

**Core competences (3.1).**

| | families | newest | CPC subclasses | main groups | offices per family | at 2+ offices (%) | highly cited (%) | sector firms citing it |
|---|---|---|---|---|---|---|---|---|
| **Saipem** | 12 | 6 | 9 | 21 | 3.45 (3rd) | 92 | 0 | 15 (7th) |
| Saudi Aramco | 17 | 3 | 26 | 50 | 4.57 | 71 | 24 | 34 |
| Kawasaki HI | 23 | 6 | 11 | 25 | 3.43 | 78 | 4 | 40 |
| BAE Systems | 31 | 18 | 23 | 36 | 1.62 | 23 | 0 | 19 |
| TKMS | 85 | 11 | 35 | 73 | 3.19 | 68 | 5 | 80 |
| Exail | 21 | 7 | 9 | 19 | 3.76 | 100 | 0 | 25 |
| Oceaneering | 48 | 6 | 32 | 61 | 2.07 | 50 | 10 | 80 |
| Equinor | 14 | 8 | 13 | 29 | 2.43 | 21 | 7 | 3 |
| sector | | | | | 1.31 | 11 | 17 | |

Saipem's families are among the most international of the candidates (3.45 offices per family, 3rd; 92% filed at two or more offices), but its past impact is still small: none of its labelled families became highly cited (sector 17%), 15 other firms of the sector cite it (7th of 8) and its persistence is 0.60 (5th). This is the profile of a Visionary: the value is in the newest filings (6 newest families, future score 148), not yet in citations.

**RTA (3.2).** Saipem is specialised in F16L (pipes, laying and repair under water: 17.1), B63B (vessels and their equipment: 3.0), B63G (underwater vessels: 2.8) and B63C (underwater work: 1.4): the underwater vehicle subclasses of the sector plus subsea construction, which the defence candidates lack.

**Main CPC groups (3.3).** B63G8 (11 families), F16L1 (3), B63C11 (3), B63B27 (3), B63B21 (2), then B63B23, B63B22, B60L53, B60L50, B63B79 (1 each); product links in `product_features`.

**Fit (4).** Client portfolio (Fincantieri, WASS and the July 2026 acquisitions): 117 families, mainly B63B (49), B63H (16), F42B (15), B63G (13), H01M (10). Saipem: closeness 0.51, 29% of its technologies new to the client; Exail and Equinor are closer (0.70, 0.74) but add less (12%, 22%); Saudi Aramco adds the most (51%) but is the farthest (0.35).

**Recommendation (5).** Partner with Saipem (Saipem7 after the merger; joint programme on resident underwater drones and critical underwater infrastructure). Arguments: position (a Visionary: future score 148, 6th of 40; too few families in 2010–2018 for a present score; reading *partner?* as a large group; Italian, MoU 2024), competences (international filing, specialised in subsea construction and underwater vehicles; past impact still small, as expected for a Visionary), fit (29% new to the client, closeness 0.51). Risks: dependency and governance; a thin and young patent base and the merger with Subsea 7 in progress. The second risk also checks where Saipem's main CPC groups stand among the segments of Step 2: B63B27 (3 families) and B63B21 (2) are among the groups losing share, and none of its families is in the groups gaining most share.

**The client's three questions (6).**

1. *How is the sector doing overall?* Growing: 122 families in 2010, 1,244 in 2022, +21% a year against +6% for all patents (Step 1); concentration: unconcentrated and fragmented (HHI 88 out of 10,000, CR4 15.9%); consolidating since about 2000 by the course rule, stable in the last decade (Step 2).
2. *Which segments are growing, and which are fading?* Gaining share: G05D1, G06N3, B63B3, G06F30, G06T7; losing: B63B59, B25J11, B25J9, B63B27, B63B21 (CPC main groups, Step 2, Section 6).
3. *Who are the emerging players to buy or partner with?* Partner with Saipem (a Visionary on the quadrant, merging with Subsea 7 into Saipem7). Exail, the only acquisition target with a solid future score, is being bought by Thales. Other partners worth watching: Saudi Aramco, Kawasaki HI, BAE Systems, TKMS, Oceaneering, Equinor.

## C. Sources for the deal status and the recommendation (checked 9 Dec 2026)

| Fact | Source |
|---|---|
| Thales signed a binding agreement on 6 Jul 2026 for the Gorgé family's 35.51% of Exail, to be followed by a tender offer for 100%; EV EUR 3.9bn; closing of the stake by Q3 2027, of the offer by early 2028 | Thales press release (6 Jul 2026); Janes; Inside Unmanned Systems |
| Safran had entered exclusive talks for the same stake on 26 Jun 2026 (EUR 128.5 per share), ended without agreement | Exail press release (26 Jun 2026); DroneXL |
| Exail: revenue EUR 503m (2025); products: A9-M and A18-M AUVs, DriX USVs, stand-off mine countermeasure systems, inertial navigation (Phins, Octans) | Exail annual results (18 Mar 2026); exail.com |
| Saipem and Subsea 7 merger into Saipem7: binding agreement Jul 2025, about EUR 21bn revenue; 13 of 16 antitrust approvals obtained, completion targeted early 2027 | Saipem/Subsea7 press releases; Offshore Technology; OE Digital (19 Nov 2026) |
| Fincantieri and Saipem MoU (19 Mar 2024) on autonomous subsea vehicles and their integration with surface and underwater units, signed at the Italian Navy headquarters | Saipem and Fincantieri press releases; Naval News |
| Saipem Hydrone programme (Sonsub, Marghera and Trieste): Hydrone-R resident underwater intervention drone, ten-year contract with Equinor (2019), over 500 days of subsea residency | saipem.com |
| Fincantieri: majority stakes in Next Geosolutions, WSense, Graal Tech and Defcomm (Jul 2026, about EUR 600m), after WASS (2025) and Remazel (2024); Underwater segment revenue EUR 667m in 2025 | Fincantieri press release; Naval News; Marine Link |
| Fincantieri revenue EUR 9.2bn (2025); EUR 500m capital increase (Feb 2026) | Fincantieri 2025 results (25 Mar 2026) |
| France lowered to 10% the threshold for screening non-EU investors in listed sensitive companies (Decree 2026-718, 30 Jul 2026) | info.gouv.fr; Skadden |

## D. Limitations

- Saipem has no present score (too few families in 2010–2018): its position rests on the future score alone, as for every firm below the gate of Step 3. After the merger the client will deal with Saipem7, whose portfolio also includes Subsea 7's (a Challenger of the quadrant).
- RTA, centrality and fit are measured inside the sector of Step 0 (and, for the client, in all of PATSTAT): a firm's competences outside underwater drones are not seen.
- Deal status changes fast: the facts in C are as of 9 Dec 2026.

## E. Use of generative AI

The code was written with an AI assistant and reviewed by the team; the web sources in C were collected with the assistant and checked by the team; the pick (Saipem, partner) is a team decision.
