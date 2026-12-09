# Technical appendix · Step 6 · Strategic analysis and recommendation (working notes)

Team 39 · Underwater drones · client: Fincantieri. Notebook `notebooks/06_step6_recommendation.ipynb`; code `src/recommend.py`, `src/quadrant.py`; parameters `config/step6.yaml`. No new PATSTAT query: the step reads the tables of Steps 1–5 and the cached extracts of Steps 2 and 4.

## A. Design choices

| Choice | Value | Kick-off / theory | Why |
|---|---|---|---|
| Candidates | feasible for the client, future score above the median of Step 5, ≥ 3 newest families | "justify the pick from its position on the quadrant, not from its fame" | firms building the technologies of tomorrow, on a future score that does not rest on one or two families |
| Deal status | `deal_status` in the config, checked on 9 Dec 2026 (sources in C) | – | PATSTAT shows who filed, not who owns the firm today: a firm being bought by someone else is no longer a target |
| Pick | **Saipem7** (Saipem + Subsea 7, merging), as a **partner** | "a Leader or Challenger may be a partner: argue your case" | team decision (9 Dec 2026), after Exail, the only solid acquisition target of Step 5, signed with Thales (6 Jul 2026) |
| Saipem7 future score | Step 4 recipe on the union of the newest families of the two, `top3`, same average firm as Step 4 | – | the merged firm on the same scale as the others; the notebook first checks that the family scores reproduce Step 4 |
| Saipem7 present score | Step 3 indicators on the union of the two portfolios, RRF ranking redone with Saipem7 in place of Saipem and Subsea 7 (notebook 03, Section 8.4); cut = median of that ranking; a **pro forma** score, added after the pick and reported as it is | "justify the pick from its position on the quadrant" | the merged firm scored with the same rules as every other firm; Saipem alone is below the gate of Step 3, and an RRF score depends on all the firms ranked, so the whole ranking is recomputed |
| Access to many markets | CPC subclasses and main groups; offices per family and share at 2+ offices | breadth of CPC classes and application domains | breadth of technologies and of the markets where the firm protects them (globalization of notebook 40 §7.1) |
| Hard to imitate | RTA by CPC subclass inside the sector; share of highly cited families (target of Step 4); other sector firms citing the portfolio; persistence (share of the years since entry with a family) | RTA (Patel & Pavitt, 1997), citation centrality, persistence over time | each measure named in the kick-off, in its simplest form |
| Customer value | main CPC groups of the pick, linked by the team to products (`product_features`, filled after the PROD run) | "link patented technologies to product features and segments" | the link is a judgement: written in the config, with sources |
| Fit | cosine similarity of CPC subclass profiles with the client's portfolio; share of the candidate's technologies new to the client | Teece (1986): fit and complementary assets | close enough to integrate, new enough to add |
| Client portfolio | families, in all of PATSTAT, of Fincantieri (with WASS) and of the four firms it agreed to buy in July 2026 (Step 2, 5.2b) | – | the client as it will be after its 2026 acquisitions |

## B. Results

PROD runs of 9 December 2026, 16:16, 16:21 and 16:25 (same numbers; the later ones with the corrected answer to question 1, the product links and the segment check in risk 2).

**Candidates (2).** Feasible, future score above the median (66), at least 3 newest families: Saudi Aramco (148), Saipem (148), Kawasaki HI (146), BAE Systems (142), TKMS (133), Exail (133, being bought by Thales), Oceaneering (113), Equinor (90).

**Saipem7 (2).** The Step 4 future score is reproduced exactly from the family scores. Union of the newest families: 7; future score 148; present (Subsea 7) 80.2; cuts 72.0 / 65.9: **Leader**, next to Saudi Aramco, Kawasaki HI and TKMS.

**Core competences (3.1).**

| | families | newest | CPC subclasses | main groups | offices per family | at 2+ offices (%) | highly cited (%) | sector firms citing it |
|---|---|---|---|---|---|---|---|---|
| Saipem7 | 29 | 7 | 29 | 61 | **4.93** (1st) | 93 | 14 | **88** (1st) |
| Saudi Aramco | 17 | 3 | 26 | 50 | 4.57 | 71 | 24 | 34 |
| Kawasaki HI | 23 | 6 | 11 | 25 | 3.43 | 78 | 4 | 40 |
| BAE Systems | 31 | 18 | 23 | 36 | 1.62 | 23 | 0 | 19 |
| TKMS | 85 | 11 | 35 | 73 | 3.19 | 68 | 5 | 80 |
| Exail | 21 | 7 | 9 | 19 | 3.76 | 100 | 0 | 25 |
| Oceaneering | 48 | 6 | 32 | 61 | 2.07 | 50 | 10 | 80 |
| Equinor | 14 | 8 | 13 | 29 | 2.43 | 21 | 7 | 3 |
| sector | | | | | 1.31 | 11 | 17 | |

Saipem7's families are the most international of the candidates and the most cited by other firms of the sector; its persistence is 0.88 (2nd: it filed in 88% of the years since entry); the share of highly cited families (14%) is close to, but not above, the sector's 17%: the value is in breadth and use by others more than in a few famous patents.

**RTA (3.2).** Saipem7 is specialised in F16L (pipes: 7.1), H04B (transmission: 4.7), E21B (wells: 3.9), B63G (2.6), B63C (2.0), B63B (2.0): the underwater vehicle subclasses of the sector plus the offshore energy ones that the other defence candidates lack.

**Main CPC groups (3.3).** B63G8 (24 families), B63C11 (13), B63B27 (5), F16L1 (3), B63B23, B63C7, B66C13, E21B33, B63B21, H02J7 (2 each); product links in `product_features`.

**Fit (4).** Client portfolio (Fincantieri, WASS and the July 2026 acquisitions): 117 families, mainly B63B (49), B63H (16), F42B (15), B63G (13), H01M (10). Saipem7: closeness 0.46, 26% of its technologies new to the client; Exail and Equinor are closer (0.70, 0.74) but add less (12%, 22%); Saudi Aramco adds the most (51%) but is the farthest (0.35).

**Recommendation (5).** Partner with Saipem7 (joint programme on resident underwater drones and critical underwater infrastructure). Arguments: position (Leader once merged), competences (international, cited by 88 firms, specialised in subsea energy technologies), fit (26% new, close enough to integrate; MoU 2024). Risks: dependency and governance; thin, young patent base and a merger in progress. The second risk also checks where Saipem7's main CPC groups stand among the segments of Step 2: B63B27 (launch and recovery, 5 families) and B63B21 (towing and mooring, 2) are among the groups losing share, while among the groups gaining most share (G05D1 autonomous control, G06N3 neural networks, B63B3, G06F30, G06T7) it is present only in G05D1, with fewer than 3 families (no RTA shown in 3.2). Mitigation: the autonomy comes from the client's side (WASS, Graal Tech).

**The client's three questions (6).**

1. *How is the sector doing overall?* Growing: 122 families in 2010, 1,244 in 2022, +21% a year against +6% for all patents (Step 1); concentration: unconcentrated and fragmented (HHI 88 out of 10,000, CR4 15.9%); consolidating since about 2000 by the course rule, stable in the last decade (Step 2).
2. *Which segments are growing, and which are fading?* Gaining share: G05D1, G06N3, B63B3, G06F30, G06T7; losing: B63B59, B25J11, B25J9, B63B27, B63B21 (CPC main groups, Step 2, Section 6).
3. *Who are the emerging players to buy or partner with?* Partner with Saipem7 (a Leader once merged). Exail, the only acquisition target with a solid future score, is being bought by Thales. Other partners worth watching: Saudi Aramco, Kawasaki HI, BAE Systems, TKMS, Oceaneering, Equinor.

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

- Saipem7's position combines two portfolios with simple rules (union of the newest families; present of Subsea 7): it is an estimate, stated as such.
- RTA, centrality and fit are measured inside the sector of Step 0 (and, for the client, in all of PATSTAT): a firm's competences outside underwater drones are not seen.
- Deal status changes fast: the facts in C are as of 9 Dec 2026.

## E. Use of generative AI

The code was written with an AI assistant and reviewed by the team; the web sources in C were collected with the assistant and checked by the team; the pick (Saipem7, partner) is a team decision.
