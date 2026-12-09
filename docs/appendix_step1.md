# Technical appendix · Step 1 · General description of the sector

Team 39 · Underwater drones · client: Fincantieri

All numbers in this appendix come from `notebooks/01_step1_general_description.ipynb`, run on the PATSTAT **PROD** database on TIP. The notebook also saves the key numbers in `outputs/tables/step1_key_results.csv`. Section numbers (§) refer to the notebook.

---

## A. What Step 1 answers

| Question | How we measure it | Notebook | Presentation |
|---|---|---|---|
| How big is the field, and is it growing? | number of families and applications per year; growth compared with all patents and with three related fields | §3 | Figure 1 |
| Which technologies make up the field, and is the mix changing? | share of each CPC subclass and WIPO technology sector, over time | §4 | Table 1, Figure 2 |
| Where is it happening? | patent offices where applications are filed; countries of the applicants and inventors | §5 | Figure 3 |
| Do firms rely on patents or on secrecy? | PCT share, share of families filed at more than one office, family size and grant rate, compared with all patents and related fields | §6 | Table 2 + paragraph |

The notebook has 10 figures. Figures 1, 2 and 3 are for the presentation; Figures S1 to S7 support and check them. Every figure has a short caption below it in the notebook.

## B. Data and counting rules

| Rule | What we do |
|---|---|
| Sector | the same families as in Step 0 (definition in `config/step0.yaml`). A family is in the sector if at least one of its applications is found by our query. When we count applications, we count all the applications of these families, so the application counts are a bit higher than in Step 0, while the family counts are the same (13,513 families, 1990-2025). |
| Family vs application | an **application** is one filing at one patent office. A **family** groups all the applications that protect the same invention in different countries. Families count inventions; applications count filings. Our main unit is the family. |
| Year | families are dated by their earliest priority year (the first filing anywhere in the world); applications by their own filing year. |
| Window and patent type | 1990-2025, patents of invention only (no utility models or designs). |
| Incomplete years | patents are published about 18 months after filing, so 2023-2025 are not complete. They are shaded in the figures and left out of every growth number. The last complete year is 2022. |
| PCT | an international application under the Patent Cooperation Treaty. It keeps open the option to protect the invention in many countries, so it signals that the applicant sees value abroad. |
| Fractional counting | when a family has several CPC subclasses (or applicants from several countries), it is split equally among them, so every family counts once in total and shares add up to 100%. |
| Missing countries | families without a known applicant (inventor) country are left out of the country shares; we report how many have one (§5.2). |
| Comparison fields | selected with CPC codes only (`benchmarks` in `config/step1.yaml`): **flying drones** (B64U, B64C 2201), **surface drones** (B63B 2035/006-008) and **ships and marine technology** (all of B63, the industry of our client). |

All settings are in `config/step0.yaml` (sector, years, truncation, patent type: the same as Step 0) and `config/step1.yaml` (settings of Step 1), so no number is written by hand in the code. The counting functions are in `src/landscape_step1.py`.

## C. Volume and growth (§3, Figure 1, Figures S1-S3)

- **Size.** 8,961 families with a priority year between 1990 and 2022.
- **Growth.** 122 families in 2010 and 1,244 in 2022: about ten times more in 12 years, an average growth of **21% per year**. Before 2010 the field was small, with about 100 families a year or fewer.
- **Compared with others (2010-2022, families per year):**

| Field | 2010 | 2022 | Growth | Per year (CAGR) |
|---|---|---|---|---|
| Underwater drones | 122 | 1,244 | +920% | +21.3% |
| All patents | 1,155,701 | 2,389,326 | +107% | +6.2% |
| Ships and marine technology | 3,355 | 9,973 | +197% | +9.5% |
| Flying drones | 162 | 2,531 | +1,462% | +25.7% |
| Surface drones | 12 | 278 | +2,217% | +29.9% |

  Underwater drones grow more than three times faster than patenting as a whole and twice as fast as the marine industry. They are part of a general boom of drone technologies (flying and surface drones grow even faster; surface drones start from a very small base).
- **Why from 2010.** In 1990 the sector had only 16 families, so growth measured from 1990 (+7,675%) says little. The notebook also reports growth from 1990 and 2000 (`step1_growth.csv`).
- **Choice of date (Figure S2).** Dating the patents by filing year, priority year or publication year moves the curve by a year or two but does not change the trend.
- **PCT (Figure S1).** While total filings grow very fast, the filings through the PCT stay almost flat (under 100 families a year). Most of the growth comes from patents filed in one country only.

## D. Technology mix (§4, Table 1, Figure 2, Figures S4-S5)

**Table 1 · largest CPC subclasses (share of families, fractional counts, 1990-2022)**

| Subclass | What it covers | Share | 2008-2012 | 2018-2022 |
|---|---|---|---|---|
| B63G | submarines, naval equipment (incl. unmanned underwater vessels) | 18.5% | 21.1% | 17.0% |
| B63C | equipment for working under water; searching for underwater objects | 12.3% | 11.6% | 13.0% |
| G05D | control of the position or course of vehicles (autonomy) | 8.9% | 4.6% | 10.4% |
| B63B | ships and other vessels | 6.9% | 8.4% | 6.2% |
| B63H | marine propulsion and steering | 4.4% | 3.5% | 4.1% |
| G01S | sonar, radio navigation, locating objects | 3.7% | 2.5% | 3.6% |
| B25J | manipulators (robot arms) | 3.0% | 4.7% | 2.6% |
| G01C | navigation, gyroscopes, surveying | 3.0% | 1.1% | 2.9% |
| Other | all other subclasses | 39.5% | 42.4% | 40.2% |

- **Main message.** The field is moving from the vehicle itself towards autonomous control: G05D more than doubles its share, while the classic marine classes (B63G, B63B) lose weight. Their patents keep growing, but more slowly than the rest.
- **A broad field.** About 40% of the mix is outside the eight largest subclasses: the sector draws on many neighbouring technologies (sensors, communication, energy, image processing).
- **WIPO sectors (Figure S5).** 55% of the families are in mechanical engineering, 27% in instruments (measurement, control, navigation), 13% in electrical engineering, 3% in other fields and 2% in chemistry.
- **Note on E21B (drilling, oil and gas wells).** It has 3.6% of the applications but almost no families: a few inventions, probably offshore oil and gas equipment, filed in many countries (Figure S4).

## E. Geography (§5, Figure 3, Figures S6-S7)

- **Patent offices (Figure S6).** Of the sector's applications (1990-2022), 73% are filed at the five largest offices (IP5). China (CN) receives 47%, the United States 13%, the PCT route (WO) 8%, Korea 5%, Europe (EP) 5% and Japan 3%. The Chinese office drives the recent growth: from 32 applications in 2010 to 1,075 in 2022, while the US office went from 39 to 117.
- **Applicant countries (Figure 3).** Among the families with a known applicant country, the United States (28%) and Korea (22%) lead, followed by China (9%), Russia (6%), Germany (6%), the United Kingdom (6%), France (5%) and Norway (4%). Korea grows strongly after 2010, China after 2015.
- **Important limitation.** Only 33% of the families (2,970 of 8,961) have an applicant country in PATSTAT, and 30% an inventor country. China is clearly underrepresented: it receives 47% of the applications but has only 9% of the families with a known applicant country. Figure 3 therefore shows mainly where the activity outside China takes place. The fix is applied in Step 2 (notebook 02, Sections 3.2 and 5.4): each applicant takes its most frequent country across all its records (course notebook 11), and an applicant still without a country takes the country of the single national office where its families are filed. With this rule 84% of the 2020-2022 families have a Chinese applicant. The two figures answer different questions: Figure 3 describes the applicants with a country in PATSTAT; Step 2 describes all the applicants. **In the deck** the country figure is the one of Step 2 (`step2_country_shares.png`); Figure 3 stays in this appendix, with its coverage.

## F. Patents or secrecy? (§6, Table 2)

Patent data cannot see secrecy directly. What they show is how much effort firms put into protecting an invention once they decide to patent it.

**Table 2 · families 1990-2022**

| | Families | Via PCT | More than one application | Mean family size | Granted* |
|---|---|---|---|---|---|
| All patents | 41,529,242 | 11.5% | 19.6% | 1.7 | 48.3% |
| **Underwater drones** | 8,961 | 11.9% | 15.8% | 1.5 | 67.5% |
| Flying drones | 31,271 | 26.7% | 37.2% | 2.1 | 63.8% |
| Surface drones | 1,625 | 16.6% | 22.5% | 1.7 | 62.8% |
| Ships and marine technology | 127,455 | 17.7% | 25.8% | 1.9 | 65.2% |
| Underwater drones, families filed outside China | 3,114 | 34.2% | 43.9% | 2.5 | 76.9% |

\* share of families granted, only in the years old enough to have a decision.

**How we read it.**
1. **Low protection effort per invention.** Underwater drone families are smaller and less international than those of every comparison field: only 16% are filed at more than one office, against 23-37% for the related fields. Most inventions are protected in one country only, mostly China. Chinese filing subsidies have raised patent counts and lowered average quality (Dang & Motohashi, 2015), so we read the Chinese volume as a sign of activity rather than of value. In this sector, though, the weakness of Chinese families is mainly their narrow protection, not their technical impact: in Step 3 the families filed only in China receive as many citations as the others, relative to their field and year. The grant rate is high (68%, against 48% for all patents), so the inventions that are patented are usually granted, but protected in few countries.
2. **Outside China the picture changes.** Families filed outside China use the PCT three times as often (34%), are filed at more than one office in 44% of the cases and are granted more often (77%). For the firms that compete internationally, patents are an important tool.
3. **Secrecy.** Surveys of firms show that, in most manufacturing industries, secrecy and being first to market matter more than patents for protecting inventions (Levin et al., 1987; Cohen, Nelson & Walsh, 2000). Underwater drones are partly naval and defence technology, where secrecy orders and export controls keep part of the know-how out of the patent system.
4. **The lecture's practical check** (*Step 6 · Matching the client's needs*, 7 Dec 2026: list the important players from market reports and news, check how much they patent, compare). Several of the best-known makers of underwater drones file few families in the sector (Step 2, 5.2): Kongsberg (HUGIN AUVs) 14, Saab (Sabertooth, Seaeye ROVs) 13, Leonardo 1, and the client, Fincantieri with WASS, 1 (114 families in all of PATSTAT, mostly torpedoes, submarines and hulls). Big players with few patents: the field is **partly secrecy-heavy**, as expected for military and dual-use products, and the patent data show only part of it: a part dominated by Chinese applicants and universities (Step 2, 5.1). We say so in the deck: the client must know what patent data cannot see.
5. **Consequence for the next steps.** Internationally protected families (PCT, more than one office, granted) say more about the important players than raw patent counts.

## G. Limitations

- **Incomplete years.** 2023-2025 are incomplete and are not used for growth.
- **Missing countries.** Applicant countries are known for only a third of the families, and Chinese applicants are underrepresented (Section E).
- **Comparison fields.** They are selected with CPC codes only, without keywords, so they are less precise than our sector definition.
- **Fractional shares.** They show the weight of each technology in the sector, not how many patents are about that technology alone.
