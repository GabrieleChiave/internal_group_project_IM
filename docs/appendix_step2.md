# Technical appendix · Step 2 · Competitive landscape (working notes)

Team 39 · Underwater drones · client: Fincantieri.
Source of every number: `notebooks/02_step2_competitive_landscape.ipynb`, run on PATSTAT **PROD** (section in brackets).
Parameters: `config/step2.yaml`; the sector, the years and the truncation come from `config/sector.yaml` (Step 0).

---

## A. Design choices

**Unit of analysis.** The 13,513 DOCDB families of Step 0 (patents of invention, earliest priority 1990–2025); complete years up to 2022. Applicants are the persons with `applt_seq_nr > 0` on any application of the family (notebook 11 §5.0); a family with two applicants counts once for each of them (as in notebook 11).

| Choice | Value | Course reference | Why |
|---|---|---|---|
| Name harmonisation | cleanco (method B) + brand key with generic words measured on PATSTAT + containment + ownership facts with sources | 11 §2.2–2.4 | tested on the gold standard and on our sector; the only facts written by hand are ownership links, which no name shows |
| Level of the names | **group** (who controls the patents today) | 11 §2.4 gold standard groups subsidiaries with the parent | concentration and acquisitions are about control |
| Country of an applicant | the owner's country where an ownership fact gives it (CRRC); otherwise the most frequent known country over all its families; if none, its single national filing office | 11 §2.3; 10 §7.2 | CN and JP records often lack the country |
| Incumbent / entrant | first family in the sector before / from 2015 | 11 §5.2 | |
| Start-up proxy | firm whose first patent ever is from 2012 on | ours | PATSTAT has no start-up flag (kick-off asks for *firm, start-up, university*) |
| Concentration over time | HH, 1/HH, CR4, CR8 on 3-year windows; trend read from the first window with ≥100 families | 11 §5.1 (described there; code ours) | the windows of the 1990s are too small |
| Subfields | vehicle types (B63G 2008/00x, share among the families with such a code) and CPC main groups (change of share) | 11 §5.3, adapted | the query uses few, narrow codes (Step 0) |
| Shortlist for Step 3 | firms and young firms with ≥5 families, active after 2015; CN and RU firms kept but marked *deal feasible: no* | ours (kick-off: *screen the players worth scoring*) | the quadrant must show the whole competitive field; feasibility of a deal is judged in Step 6 |

## A2. Data extraction (Section 2)

`src/extract_step2.py`: the queries of notebook 11 §5.0, taking the list of the 13,513 family ids of Step 0 (in chunks of 5,000) instead of rebuilding the sector inside the query.

| Query | Tables | Course reference | Change |
|---|---|---|---|
| applicants of every family: one row per family and person, `applt_seq_nr > 0`, on all the applications of the family | TLS201, TLS207, TLS206 | 11 §5.0 cell 2 | family ids as a list; `han_name` and `appln_auth` added (comparison with OECD HAN; country fallback) |
| CPC codes of every family | TLS201, TLS224 | 11 §5.0 cell 3 | family ids as a list |
| first patent ever (any field) of each PATSTAT name, earliest priority 1900–2025 | TLS206, TLS207, TLS201 | 11 §5.0 cell 4 | identical |

The year of each family is the earliest priority year computed in Step 0. Extracts are saved in `data/step2/` (not committed) and re-read on the next run.

## A3. Code and tests

`src/landscape.py` holds the functions of notebook 11 (moved out of the notebook, global constants turned into parameters) and ours:

| From the course, identical | From the course, adapted | Ours |
|---|---|---|
| `clean_with_dictionary`, `clean_with_cleanco`, `applicant_type` (§2.2–2.3); `precision_recall_f1` (§2.4); `concentration_ratio`, `herfindahl`, `coefficient_of_variation`, `lorenz_curve`, `gini`, `lotka`, `six_measures` (§3); `subfield` (§5.3) | `consolidated_names`, `prepare_applicants`, `first_patent_ever` (naming as parameters; rules, aliases, country fallback); `top_applicants_table`, `entry_exit_table` (§5.2, parameters); `subfield_growth` (§5.3: level, share of families) | `apply_name_rules`, `rule_check`, `alias_candidates`; `concentration_over_time` (described in §5.1, no code in the course), `concentration_trend`; `country_shares`, `watch_list_table`, `screen_players`; `main_group`, `is_tagging_or_indexing` |

**Test against the course code.** The course cells were executed on the same random data and compared with our functions (`pandas.testing.assert_frame_equal`): name cleaning, the six measures, `precision_recall_f1` on the course gold standard, `prepare_applicants` (with method A, no rules, no fallback), `top_applicants`, `entry_exit` and the subfield table give **identical** results.

## B. Applicant names (Section 3)

**Goal.** One applicant per organisation, with as few rules written by hand as possible, tested as asked in 11 §2.4: on the gold standard of the course *and* on our sector.

**Method** (`harmonise` in `src/landscape_step2.py`, notebook 02 cell 3.2). Every PATSTAT name is cleaned with cleanco (method B of 11 §2.2, after Unicode NFKC so that full-width letters are kept), then:

1. **Ownership facts** (`config/step2_owners.csv`): 51 links between a company and its owner (e.g. WASS → Fincantieri, Atlas Elektronik → thyssenkrupp, DSME → Hanwha), each with its public source, plus rows that only give the group its name. These are facts about who owns whom, which no algorithm can read from a name.
2. **Brand key**: the first word of the name, plus the next words while the word is *generic*. A word is generic when (a) it starts at least 3,000 PATSTAT names (all of PATSTAT, persons that are not individuals: surnames, cities, *CHINA*, *NATIONAL*), (b) it is inside at least 3 names of the sector (descriptive words: *OCEAN*, *UNDERWATER*, *TECHNOLOGY*), (c) it is a Chinese city of GeoNames (more than 15,000 inhabitants), or (d) it is a function word or a word such as *UNIVERSITY*/*INSTITUTE* in another language. *SONY EUROPE* → *SONY*; *HARBIN ENGINEERING UNIVERSITY* and *HARBIN INSTITUTE OF TECHNOLOGY* stay apart.
3. **Containment**: a name that contains another name of the sector (at least 2 words, not followed by *OF*/*AND*/*FOR*) goes to that name's applicant, followed to the end of the chain (*QINGDAO CENTER OF HARBIN ENGINEERING UNIVERSITY* → *HARBIN ENGINEERING UNIVERSITY*).
4. **Persons** (`psn_sector` INDIVIDUAL) keep their own name: a surname is not a brand.
5. The group is named after its name with the most families.

The two thresholds (3,000 and 3) are not chosen by hand: they are the pair of a grid (1,000–10,000 × 3–20) with the highest mean F1 on the two references below (cell 3.1b).

**Evaluation** (PROD run, 12 Dec 2026; `outputs/tables/step2_name_methods.csv`):

| Method | Gold standard F1 (11 §2.4) | Sector: share of the merges made by hand that are found (recall) |
|---|---|---|
| A · dictionary (11 §2.2) | 0.004 | 0.61 |
| B · cleanco (11 §2.2) | 0.005 | 0.63 |
| First word after B | 0.942 | 0.82 (but precision 0.008: it merges by city) |
| OECD HAN names (10 §7.1) | – | 0.41 |
| **Ours** | **0.937** | **0.97** |

The sector reference is the hand check of the previous version (253 names of the largest applicants, `config/step2_names_checked_by_hand.csv`), scored on the names that no ownership fact covers. It measures recall well and precision badly, because it does not cover the small groups: a correct merge of two subsidiaries of a Chinese state group counts as an error. **Precision is therefore measured on a random sample of 100 merged pairs labelled by hand** (`config/step2_name_pair_labels.csv`, each 0 label with a note): **0.87, 95% interval 0.79–0.92** (Wilson). The sample is drawn with a fixed hash of the two names, so it does not change when the data change a little. The 13 wrong pairs are different organisations that share a place and a type (two universities of Busan, Florence and Palermo), a former parent (*Siemens* and *Siemens Energy*), or a surname.

**Candidate ownership links** (cell 3.3c, `outputs/tables/step2_cofiling_candidates.csv`): pairs of organisations (persons left out) that file most of their families together. They showed links that no name can show and that were added to the ownership facts with a source: TKMS → thyssenkrupp, *Kawasaki Jukogyo* = Kawasaki Heavy Industries, the Chinese names of Saudi Aramco and Boeing, *Services Pétroliers Schlumberger*. The remaining candidates have 3–5 families each and were not added (e.g. *Xi'an Thermal Power Research Institute* and *Shengdong Rudong Offshore Wind*, 18 families filed together, both linked to China Huaneng Group but kept separate for lack of a confirming source).

**Corrections made after the checks:** names written only in Chinese/Japanese/Korean characters were cleaned to an empty string and formed one applicant (an empty cleaned name keeps the PATSTAT name); persons were grouped by surname (persons excluded from the brand key); containment followed only one step, which split BAE Systems in three (followed to the end); full-width letters were deleted by the cleaning (NFKC); China Huaneng Group was named after one of its branches (ownership fact); CRRC was given the UK country of its subsidiary SMD, because the Chinese records lack the country (country of the owner in the ownership fact); an applicant with names of different `psn_sector` takes the most frequent known type.

**Kept separate on purpose:** different universities with similar names (*Hunan* / *Hainan University*, *Beijing* / *Nanjing Institute of Technology*, *Shandong University* / *Shandong University of Science and Technology*), *China Three Gorges University* and the corporation, *First* and *Second Institute of Oceanography*, *Guangdong Power Grid* (China Southern Power Grid, not State Grid).


## C. Concentration (Section 4)

**Method.** The six measures of notebook 11 §3 (CR4, CR8, HH/HHI, CV, Lotka, Gini), identical code, with DOCDB families in place of patents and consolidated applicants (group level) in place of firms; a family with two applicants counts once for each, as in the course. Only complete years (1990–2022). Computed (4.1) on all applicants and on firms only; (4.2) on 3-year windows aligned to the last complete year: the course describes this computation in 11 §5.1 without code, so `concentration_over_time` is ours; the trend is read from the first window with at least 100 families, because in the 1990s one applicant moves the HHI by hundreds of points; (4.3) on the applicants of the 8 countries with most families. HHI thresholds of the US merger guidelines (1,000 / 1,800) used as a reference only: they are for market shares.

**Results** (PROD run, 12 Dec 2026; 1990–2022, 11,250 families):

| | all applicants | firms only |
|---|---|---|
| applicants | 3,787 | 1,280 |
| HHI (×10,000) | 92 | 105 |
| CR4 / CR8 (%) | 16.3 / 21.2 | 14.7 / 20.2 |
| 1/HH (equivalent equal-sized applicants) | 108 | 95 |
| Gini | 0.61 | 0.58 |
| Lotka L | −1.15 | −1.29 |

- **Unconcentrated**: the HHI is about one tenth of the 1,000 threshold; it would take 108 equal-sized applicants to give the same HH.
- **Over time** (3-year windows, from 1999–2001, the first with ≥100 families): HHI 79 → 123, CR4 8.9% → 19.6%, applicants 183 → 1,311: *consolidating* by the course rule. The rise happens around 2011–2016 (HHI 54 in 2008–2010, peak 146 in 2014–2016), when the large Chinese applicants enter (Harbin Engineering University, CAS, CSSC); from 2011–2013 to 2020–2022 the HHI falls slightly (130 → 123) while CR4 rises slightly (18.5% → 19.6%): *mixed*, i.e. stable. So: more concentrated at the top than around 2000, but no further consolidation in the last decade while the number of applicants keeps growing.
- **By country**: China has the most applicants (1,523) and a CR4 of 27.3%; Germany is the most concentrated (CR4 52%, 1/HH = 7: thyssenkrupp/Atlas); the US is the least (CR4 16%, 1/HH = 87).
- Tables `step2_concentration_sector.csv`, `step2_concentration_over_time.csv`, `step2_concentration_by_country.csv`; figures `step2_lorenz.png`, `step2_concentration_over_time.png`.

## D. Incumbents and entrants, the client and its peers, the shortlist (Section 5)

**Method.** Top applicants and entry/exit as in 11 §5.2 (identical code; split year 2015 = incumbents before, entrants from). Additions: (i) *young firm (start-up proxy)*: a firm whose first patent ever, in any field, is from 2012 on (PATSTAT has no start-up flag; the young firms shown in the deck are checked by hand); (ii) a watch list of the client, its July 2026 targets and its peers (regex on the consolidated names, `config/step2.yaml`); (iii) shares of families by country of the applicant over five periods; (iv) a shortlist for Step 3: firms with at least 5 families, at least one since 2015, with momentum (share of families since 2015) and international reach (share of families filed at 2+ offices). The client is left out; the companies it agreed to buy in 2026 are kept and marked; firms of CN and RU are kept (they are the competitive field) and marked *deal feasible for the client: no*, a team judgement discussed in Step 6.

**Results** (PROD run, 12 Dec 2026):

- **Top 20**: 15 Chinese applicants, 13 universities, 5 firms, 2 public bodies; all incumbents (the first entrant, State Grid, first family 2015, is 21st). Largest: Harbin Engineering University (998 families), CAS (777), CSSC (639), Northwestern Polytechnical University (437). The only non-Chinese in the top 20: US Navy (143), thyssenkrupp/Atlas (107), Hanwha (88), KIOST (84), Samsung Heavy Industries (80).
- **Country of the applicant** (share of families): China 1% (1990s) → 25% (2000s) → 84% (2020–2022); the US 37% → 4%; Japan 27% → 1%. Step 1 shows the same shift by filing office.
- **Client and peers**: Fincantieri (with WASS) has 1 family in the sector, the 2026 targets none; Leonardo 1. Among the peers: thyssenkrupp/Atlas 107, Hanwha 88, Oceaneering 53, BAE Systems 46, Thales + Naval Group 41, the US primes together 93, Exail 22, Saipem 22, Saab 13, Kongsberg 14. **In all of PATSTAT (5.2b)** Fincantieri (with WASS) has **114 families** (1994–2024), only 1 in the sector: its most frequent CPC main groups are F42B19 torpedoes (14), B63B3 hull construction (13), B63B35 vessels for specific purposes (12) and B63G8 underwater vessels (11, manned submarines: B63G8 alone is not in the sector definition, Step 0). Of the 2026 targets, Next Geosolutions has 1 family (2022, G01N25; a first run also matched NEXTGEOFENCE, a geofencing company, removed from the pattern) and WSense 2 (underwater networks, H04B13), none in the sector; Graal Tech and Defcomm none. So the client patents, but in torpedoes, submarines and shipbuilding, not in underwater drones: the patent data confirm a capability gap that the 2026 acquisitions start to close (with companies that hardly patent), and support the question of Step 6: whom else to buy or partner with.
- **Entry**: in 2018–2022, on average 32.8% of each year's families have at least one applicant new to the sector, and 533 applicants filed their first patent ever in the sector: a field with continuous entry, mostly of Chinese universities and young firms.
- **Shortlist for Step 3** (variant of 14 Dec 2026, branch `variant/course-gate`): 158 firms pass the screen; the first 40 **by families 2015–2022** are saved (`rank_by_recent` in the config; the 40th has 9 such families), so that the list follows the recent activity of the sector rather than the stock of patents since 1990, in line with the question of the client (emerging players). 19 of the 40 are *deal feasible for the client* (not CN/RU): Hanwha, thyssenkrupp/Atlas, Oceaneering, Artificial Intelligence Robot, Raytheon, BAE Systems, Kawasaki, Saudi Aramco, LIG Nex1, Equinor, Boeing, Exail, Saipem, Seabed Geosolutions, Subsea 7, Naval Group, CGG, Magseis FF, Kongsberg Maritime. Compared with the first 40 by all families (main branch), Lockheed Martin, Thales, Mitsubishi HI, Mitsui E&S, Samsung HI, IHI, Schlumberger and two Chinese firms leave the list; Kongsberg Maritime, Equinor, Magseis FF, Rubin (RU) and five Chinese firms enter it. CRRC (with SMD) is Chinese and not feasible. Young firms (start-up proxy) are all Chinese except *Artificial Intelligence Robot* (KR).
- Tables `step2_top_applicants.csv`, `step2_watch_list.csv`, `step2_client_check.csv`, `step2_entry_exit.csv`, `step2_country_shares.csv`, `step2_shortlist_for_step3.csv`; figures `step2_entry_exit.png`, `step2_country_shares.png`.

## E. Subfields (Section 6)

**Method.** Two periods of 5 complete years (2013–2017 vs 2018–2022), as in 11 §5.3. (i) Vehicle types: indexing codes B63G 2008/00x, shares computed among the families that carry at least one of them (the codes are rarely given to Chinese filings, so a share on all families would be an artefact of the growth of Chinese filings). (ii) Technologies: CPC main groups of all the codes of the families, without Y tagging and 2000-series indexing codes; groups with at least 30 recent families. Next to the growth of the course we report the change of share of sector families (pp), because the whole sector grows several times over and almost every group grows. The answer keeps the groups at least as large as the median one (course rule), ranked by change of share, without B63G8 and B63C11, which define the sector.

**Results** (PROD run, 8 Dec 2026; 2,276 families in 2013–2017, 5,337 in 2018–2022):

- **Vehicle types** (656 → 1,384 families with a B63G2008 code): *unmanned* gains share (34.5% → 41.9%, +7.5 pp); *remotely controlled* (−7.3 pp), *docking stations* (−5.8 pp) and *tethered* (−4.3 pp) lose it; *autonomous* is stable (−0.5 pp). The shift is from tethered and remotely operated vehicles (ROV) to untethered unmanned ones.
- **Technologies** (CPC main groups, without B63G8 and B63C11, which define the sector; B63C11 itself gains +8.6 pp): gaining share: G05D1 control of position or course (+3.4 pp, +206%), G06N3 neural networks (+2.4 pp, 6 → 144 families), B63B3 hull construction (+1.2 pp), G06F30 computer-aided design (+1.2 pp), G06T7 image analysis (+1.1 pp). Losing share: B63B59 hull protection and cleaning (−2.2 pp, the only group that shrinks), manipulators B25J11 (−2.0 pp) and B25J9 (−1.1 pp), launch and recovery equipment B63B27 (−1.1 pp), towing and anchoring B63B21 (−0.8 pp).
- Reading: growth is in autonomy and perception (control, neural networks, image analysis), less in the mechanical side (manipulators, launch and recovery, hull cleaning).
- Tables `step2_subfields_vehicle_type.csv`, `step2_subfields_cpc_main_groups.csv`; figure `step2_subfield_growth_map.png`.

**Trajectories: Innovation Maturity Matrix (6.3).** *Method* (lecture *Patent intelligence and landscaping*; WIPO, 2024, *Mapping Innovations: Patents and the Sustainable Development Goals*, Appendix A.4): for each CPC main group (no tagging or indexing codes, as in 6.2), recency $R=\sum_i w_i\,i/(n\sum_i w_i)$ over the last 20 complete years ($i=1$ for the first year, $w_i$ = families of year $i$), divided by the $R$ of all the sector's families; innovation intensity = families in the window. Quadrants: current hot topics (above the median intensity, relative recency > 1), emerging interest (below the median, > 1), mature (above, < 1), modest development (below, < 1). Groups with fewer than 50 families in the window are not shown (`maturity_min_families`). The same $R$ of the sector, divided by the $R$ of all patents (Step 1 table of families per year), says whether the sector is younger than patenting in general. *Why*: the growth map of 6.2 compares two 5-year periods; the matrix reads the whole trajectory of a subfield over 20 years, with a method presented in the course. *How we read it* (lecture *Fundamentals*, Dynamics of innovation): families measure the effort spent on a subfield (the x axis of the S-curves of Dosi and Freeman), not its performance; because S-curves are nested and old technologies keep improving under threat (sailing ship effect, Harley 1971), *mature* means fewer recent families, not a subfield that is ending; the link of the quadrants to the fluid, transitional and specific phases of Abernathy and Utterback (1978) is an interpretation, not a measure. *Results* (2003–2022, 66 main groups with at least 50 families; `step2_key_results.csv`, section 6.3): (1) the sector is **younger than patenting in general** (relative recency 1.26). (2) The core groups of the sector are current hot topics but close to 1, as expected for groups that make up most of the sector: B63G8 underwater vessels (2,738 families, 1.02), B63C11 underwater equipment (1,964, 1.05), G05D1 vehicle control (1,084, 1.06). (3) The **youngest** groups are autonomy and perception (G06N3 neural networks 1.18, G06T5 1.16, G06V10 1.14, G06F18 1.14, G06V20 1.13, G06T7 1.12), energy (B60L53 charging 1.13, H02J50 wireless power 1.08, H02J7 battery charging 1.06) and communication (H04W4 1.12, H04B13 transmission through water 1.09). (4) **Mature** groups are those of intervention work and its equipment, much of it linked to offshore oil and gas: manipulators (B25J9, B25J11, B25J19), launch and recovery (B63B27), salvage (B63C7), hull cleaning (B63B59), subsea wells (E21B41 0.87) and seismic prospecting (G01V1 0.84). (5) Torpedoes (F42B19, 0.78) are among the oldest groups, in *modest development*: F42B19 is also the most frequent group of the client's own patents (14 of 114 families in all of PATSTAT, 5.2b). Reading: the effort of the sector is moving from ROV intervention towards autonomy, perception, energy and underwater communication, the same direction as the growth map of 6.2 (G05D1, G06N3, B63B3, G06F30, G06T7 gaining share), now measured over 20 years instead of two 5-year periods. Table `step2_maturity_matrix.csv`; figure `step2_maturity_matrix.png`.

## F. PEST (Section 7)

In `docs/step2_pest.md` (sources checked on 8 Dec 2026): 14 factors, each with its sources outside PATSTAT, the patent evidence of Sections 4–6 where there is one, and a rating as opportunity or threat for Fincantieri. Market-size figures come from private research firms and differ between them: they are used as orders of magnitude. Main reading: political and economic forces favourable (NATO and EU budgets, protection of undersea infrastructure, Italian Law 9/2026 and the National Underwater Hub, offshore wind, the client's capital increase); threats on the technology side (Chinese lead in filings; the client's patents in torpedoes and submarines, outside the technologies gaining share).

## G. Limitations

- Families and applicants, not firms and markets: concentration measures inventive activity, not market power; universities and public institutes are a large part of the applicants (hence the "firms only" view).
- Name harmonisation: precision 0.87 (0.79–0.92) on a labelled sample of 100 merged pairs, so about one merged pair in eight joins different organisations (mostly small ones that share a city and a type); ownership facts cover the large groups only, so small subsidiaries may stay separate.
- The country of the applicant is missing for part of the PATSTAT names: the single national filing office is used as a fallback (share reported in 3.2).
- *Young firm* is a proxy (first patent ever from 2012), not a founding year.
- Inherited from Step 0: English keywords (≈2% of families lost), torpedoes out of scope (a large part of WASS), Italian-only filings possibly missed: the client and Italian players are under-represented.
- The last 3 years are truncated (publication delay): all measures stop at 2022.
