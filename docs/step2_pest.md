# Step 2 · PEST analysis · Underwater drones · client: Fincantieri

Team 39 · Innovation Management 2026/27 · sources checked on 8 December 2026

Notebook 11 §5.4: *patent data tell you who invents, what and where; they do not tell you why.* This table gives the "why": the political, economic, social and technological forces outside PATSTAT. Each factor is:

- linked to the **patent evidence** of `notebooks/02_step2_competitive_landscape.ipynb` (section in brackets) where there is one;
- rated as an **opportunity (O)** or a **threat (T)** **for Fincantieri**, an Italian state-controlled shipbuilder and defence group that is building an underwater division by acquisition (WASS 2025; Next Geosolutions, WSense, Graal Tech, Defcomm agreed in July 2026).

Numbers from market reports are estimates of private research firms: they differ a lot from one firm to another and are given as orders of magnitude.

---

## Summary table (for the deck)

| | Factor | Patent evidence (notebook) | O / T for Fincantieri |
|---|---|---|---|
| **P** | NATO 5% of GDP by 2035 (3.5% core defence + 1.5% incl. critical infrastructure); EU SAFE loans up to €150 bn | US Navy, defence groups and navies among the top applicants (5.1, 5.2) | **O**: more defence budgets, European preference in SAFE procurement |
| **P** | Protection of critical undersea infrastructure (cables, pipelines) after the Baltic incidents: NATO *Baltic Sentry* (Jan 2025) | State Grid, China Three Gorges, CNOOC, Saudi Aramco, Equinor among the applicants (5.1, 5.5): infrastructure owners invest in underwater drones | **O**: new civil-military demand for seabed surveillance, where WSense and Next Geosolutions operate |
| **P** | Italy: National Underwater Hub (PNS, La Spezia, Dec 2023) and Law 9/2026 on underwater security (agency ASAS, certification of underwater vehicles) | Italian applicants almost absent: Fincantieri 1 family in the sector, Saipem 22 (5.2, 5.2b) | **O**: home market and national-champion role; **T** (minor): new certification rules |
| **P** | China: state-led development (CAS, Harbin Engineering University, CSSC) and military-civil fusion | 84% of 2020–2022 families have a Chinese applicant; 15 of the top 20 are Chinese, 13 of them universities (5.1, 5.4) | **T**: China sets the pace of invention, and its players cannot be bought or partnered (5.5: *deal feasible: no*) |
| **P** | Export controls and investment screening: EU dual-use list (cat. 8A001: unmanned submersibles with autonomous navigation or acoustic links); Italian *Golden Power* | – | **T**: licences for exports outside allied markets; screening of foreign targets (and of Fincantieri's own deals) |
| **E** | Growing market: AUV ≈ $2.4 bn (2024) → $5.9 bn (2030); ROVs still the larger share of unmanned underwater vehicles in 2024, AUVs growing faster | Families grow about ×2.3 from 2013–17 to 2018–22; *unmanned* gains +7.5 pp among vehicle types (6.1) | **O**: demand grows; the AUV segment where Graal Tech is |
| **E** | Offshore wind: 83 GW installed (end 2024), annual additions 8 GW (2024) → 34 GW (2030) forecast, but the 2025–29 outlook was cut from 157 to 119 GW | Offshore wind and power companies are new applicants (Shengdong Rudong Offshore Wind, Three Gorges, State Grid; 5.5) | **O** with **T**: large civil market for survey and inspection (Next Geosolutions), but volatile |
| **E** | Fincantieri's capacity: €500 m capital increase (Feb 2026); ≈€600 m for the four deals; underwater revenue €667 m (2025) → >€1.1 bn pro forma (2026) | Client patents 114 families, only 1 in the sector (5.2b) | **O**: money and a platform for further deals; **T**: integration risk, high valuations (Next Geosolutions valued €780 m) |
| **E** | Fragmented supply | HHI 92, CR4 16%; on average 33% of each year's families have an applicant new to the sector (4.1, 5.3) | **O**: many small, specialised targets; **T**: no dominant partner, crowded field |
| **S** | Shortage of subsea skills (ROV pilots, subsea engineers; ageing workforce, competition with offshore wind and defence) | Autonomy groups gain share: G05D1 +3.4 pp, G06N3 6 → 144 families (6.2) | **T** for hiring; **O** for autonomy and remote operations, which need fewer pilots and divers |
| **S** | Public awareness of seabed security; safety of divers and underwater work (Law 9/2026) | – | **O**: social licence for spending on underwater surveillance and on drones that replace divers |
| **T** | Autonomy, AI and perception | Gaining share: G05D1 control of course, G06N3 neural networks, G06T7 image analysis (6.2) | **O**: the capability Fincantieri lacks and must buy; **T**: Chinese volume of filings |
| **T** | Communications and energy are the bottlenecks: acoustic links of a few kbps, AUV endurance of 1–2 days, recharging out of the water | H04B13 transmission through water +274% growth; wireless power H02J50; docking stations lose share among coded families (−5.8 pp) (6.1, 6.2) | **O**: WSense (underwater networks) is in this niche; docking and underwater charging are under-patented: a gap to fill |
| **T** | From tethered ROVs to untethered unmanned vehicles | *Unmanned* +7.5 pp, *remotely controlled* −7.3 pp, *tethered* −4.3 pp among coded families (6.1); manipulators and launch-and-recovery lose share (6.2) | **O**: shift towards AUVs; **T**: Fincantieri's patents are in torpedoes and submarines, not in this shift (5.2b) |

**Reading for Fincantieri.** The political and economic forces are favourable (defence budgets, seabed security, Italian policy, a growing civil market) and the client has the money to act. The threats are on the technology side: invention is driven by China, and Fincantieri's own patents (torpedoes, submarines, hulls) are outside the technologies that are gaining share (autonomy, perception, communication through water). This supports the question for Step 6: which non-Chinese players with patents in autonomy, communications and energy/docking to acquire or partner with, starting from the shortlist of 5.5.

---

## P · Political

**P1. Defence budgets.** At the NATO summit in The Hague (25 June 2025) the Allies committed to 5% of GDP by 2035: at least 3.5% on core defence and up to 1.5% on defence- and security-related spending, which explicitly includes the protection of critical infrastructure [1][2]. In the EU, the SAFE instrument (Regulation (EU) 2025/1106, in force since 29 May 2025) provides up to €150 bn of loans for common defence procurement, the first pillar of ReArm Europe / Readiness 2030 [3][4]; between February and April 2026 the Council approved SAFE funding for 18 member states [4].
*Patent evidence*: navies and defence groups are among the applicants (US Navy 143 families, thyssenkrupp/Atlas 107, Hanwha 88, BAE Systems 46; 5.1–5.2).
*For Fincantieri*: **opportunity**. More budgets, and joint European procurement favours an EU supplier.

**P2. Critical undersea infrastructure.** After the damage to cables and a power line between Finland and Estonia in December 2024, NATO launched *Baltic Sentry* (14 January 2025) to protect undersea infrastructure, with ships, aircraft and naval drones; NATO also stated it is investing in uncrewed underwater vehicles, sonar and AI for this mission [5][6].
*Patent evidence*: owners of energy and grid infrastructure have become applicants in the sector (State Grid 77 families, China Three Gorges 56, CNOOC 95, Saudi Aramco 20, Equinor 14; 5.1, 5.5).
*For Fincantieri*: **opportunity**. A civil-military market for seabed monitoring, where WSense (underwater IoT) and Next Geosolutions (marine survey) already work.

**P3. Italian policy.** The National Underwater Hub (*Polo Nazionale della dimensione Subacquea*, PNS) was inaugurated in La Spezia on 12 December 2023 under the Navy, with the ministries of Defence, University and Research, and Enterprise [7][8]; it has funded calls for industry and research (a €50 m call in 2025, up to 50% co-funding) [8]. Law no. 9 of 26 January 2026 (in force 11 February 2026) regulates underwater activities, creates the Agency for the security of underwater activities (ASAS) and sets technical safety requirements and certification for underwater vehicles [9][10].
*Patent evidence*: Italian applicants are almost absent from the sector (Fincantieri 1 family, Saipem 22; 5.2, 5.2b).
*For Fincantieri*: **opportunity** (home market, role of national champion of the "underwater dimension"); minor **threat**: new certification procedures.

**P4. China's state-led development.** China's undersea vehicle industry grew from state programmes (the 863 Plan) around three state research institutions; military-civil fusion now also supports private AUV companies [11]. US congressional testimony in 2026 describes China's expansion of undersea capabilities, including uncrewed vehicles and seabed sensors, and the use of military-civil fusion programmes [12].
*Patent evidence*: share of families with a Chinese applicant from 1% (1990s) to 84% (2020–2022); 15 of the top 20 applicants are Chinese, 13 of them universities; the largest are Harbin Engineering University, CAS and CSSC (5.1, 5.4).
*For Fincantieri*: **threat**. China sets the pace and the volume of invention, and its players are not realistic acquisition or partnership targets for an Italian state-controlled defence group (5.5: *deal feasible for the client: no*).

**P5. Export controls and investment screening.** The EU dual-use list (Regulation (EU) 2021/821, Annex I, category 8A001) controls unmanned submersible vehicles that decide their course without real-time human assistance or use an acoustic data or command link [13][14]. In Italy, the Graal Tech deal was subject to *Golden Power* clearance [15].
*For Fincantieri*: **threat**. Export licences for markets outside allied countries; screening applies to its foreign targets as well as to its own deals.

## E · Economic

**E1. Market growth.** BCC Research estimates the AUV market at $2.4 bn in 2024 and $5.9 bn in 2030 (CAGR 16.7%) [16]. Mordor Intelligence estimates the whole unmanned underwater vehicle market at about $4.0 bn in 2025 and $5.6 bn in 2030, with ROVs at about 57% of it in 2024 and AUVs growing faster [17]. Estimates differ between firms; the direction (AUVs growing faster than ROVs) is the same.
*Patent evidence*: sector families grow from 2,276 (2013–17) to 5,337 (2018–22); among vehicle types, *unmanned* gains 7.5 pp and *remotely controlled* loses 7.3 pp (6.1).
*For Fincantieri*: **opportunity**, especially in AUVs (Graal Tech).

**E2. Offshore energy.** Global offshore wind capacity reached 83 GW at the end of 2024; GWEC forecasts annual installations rising from 8 GW (2024) to 34 GW (2030), but cut its 2025–2029 outlook from 157 GW to 119 GW [18][19]. Installations reached 92.5 GW at the end of 2025 [20].
*Patent evidence*: offshore wind and power companies appear as applicants (Shengdong Rudong Offshore Wind, China Three Gorges, State Grid; Equinor; 5.5).
*For Fincantieri*: **opportunity** (survey, inspection and maintenance with drones: Next Geosolutions' business) with a **threat** of volatile project pipelines.

**E3. The client's financial capacity.** Fincantieri agreed in July 2026 to acquire majority stakes in Next Geosolutions, WSense, Graal Tech and Defcomm for an initial ≈€600 m, funded by the €500 m capital increase of February 2026 [21]. Its underwater segment had €667 m of revenue in 2025 (6.7% of the group) and is expected above €1.1 bn pro forma in 2026, reaching four years early the 2030 targets of the 2026–2030 plan [22][23]. The deal values 100% of Next Geosolutions at €780 m [24].
*Patent evidence*: Fincantieri (with WASS) has 114 families in PATSTAT but 1 in the sector; Next Geosolutions 1 and WSense 2, none in the sector (5.2b).
*For Fincantieri*: **opportunity** (capacity for more deals); **threat**: integration risk, high prices, and targets with little IP.

**E4. Market structure.** *Patent evidence*: HHI 92 and CR4 16.3% over 1990–2022; stable concentration in the last decade while applicants grow from 521 to 1,311 per window; on average 33% of each year's families have a new applicant (4.1–4.2, 5.3).
*For Fincantieri*: **opportunity** (many small specialised targets, no dominant incumbent to face) and **threat** (crowded field, no obvious single partner).

## S · Social

**S1. Skills.** The subsea industry reports a shortage of ROV pilots and subsea engineers, with an ageing workforce and competition for the same people from offshore wind and defence [25][26]; companies respond with training academies and remote operations centres (e.g. Boskalis' Aberdeen centre, 2025) [27].
*Patent evidence*: autonomy and AI groups gain share (G05D1 +3.4 pp; G06N3 from 6 to 144 families; 6.2).
*For Fincantieri*: **threat** for hiring; **opportunity** for autonomous and remotely operated systems that need fewer pilots and divers.

**S2. Security and safety in society.** The Baltic incidents made the vulnerability of cables and pipelines visible to the public [5][6]; Law 9/2026 also covers the safety of divers and underwater work [9][10].
*For Fincantieri*: **opportunity**. Public support for spending on seabed surveillance and for drones that replace divers.

## T · Technological

**T1. Autonomy, AI and perception.** *Patent evidence*: the CPC main groups gaining most share are G05D1 control of position or course (+3.4 pp), G06N3 neural networks (+2.4 pp), B63B3 hull construction, G06F30 computer-aided design and G06T7 image analysis (6.2).
*For Fincantieri*: **opportunity** (the capability to acquire; Graal Tech builds autonomous underwater vehicles) and **threat** (Chinese applicants file most of these patents).

**T2. Communications and energy.** Acoustic links carry typically 1–10 kbps [28], and optical links are short-range; most propeller-driven AUVs work 1–2 days on a battery and must leave the water to recharge, so underwater recharging is a key advance [29].
*Patent evidence*: H04B13 transmission through water grows +274% (23 → 86 families); wireless power transfer (H02J50) and battery charging (H02J7) are present; docking stations lose share among the families with a vehicle-type code (−5.8 pp; 6.1, 6.2).
*For Fincantieri*: **opportunity**. WSense works on underwater networks; docking and underwater charging are relatively under-patented, a niche to fill through partners.

**T3. From ROVs to untethered vehicles.** *Patent evidence*: among the families with a vehicle-type code, *unmanned* gains share (+7.5 pp) and *remotely controlled* (−7.3 pp) and *tethered* (−4.3 pp) lose it; manipulators (B25J9, B25J11) and launch-and-recovery equipment (B63B27) lose share (6.1–6.2). The market is still mostly ROVs in value [17].
*For Fincantieri*: **opportunity** to enter where the technology is moving; **threat**: its own patents are in torpedoes (F42B19), submarines (B63G8) and hulls (5.2b), outside this shift.

---

## Sources

1. NATO, *The Hague Summit Declaration*, 25 June 2025. https://www.nato.int/en/about-us/official-texts-and-resources/official-texts/2025/06/25/the-hague-summit-declaration
2. Janes, *NATO leaders agree to invest 5% of GDP on defence and security by 2035*, 27 June 2025. https://www.janes.com/defence-intelligence-insights/defence-and-national-security-analysis/nato-leaders-agree-to-invest-5-of-gdp-on-defence-and-security-by-2035
3. European Commission, DG DEFIS, *SAFE – Security Action for Europe*. https://defence-industry-space.ec.europa.eu/eu-defence-industry/safe-security-action-europe_en
4. Council of the EU, *SAFE*. https://www.consilium.europa.eu/en/policies/safe/
5. SHAPE, *Baltic Sentry to enhance NATO's presence in the Baltic Sea*, 14 January 2025. https://shape.nato.int/news-releases/baltic-sentry-to-enhance-natos-presence-in-the-baltic-sea
6. Naval News, *NATO moves to enhance CUI surveillance activity in Baltic Sea*, January 2025. https://www.navalnews.com/naval-news/2025/01/nato-moves-to-enhance-cui-surveillance-activity-in-baltic-sea/
7. Unioncamere, press release on the National Underwater Observatory, 9 September 2025. https://www.unioncamere.gov.it/sites/default/files/articoli/2025-09/Comunicato%20Stampa%20Accordo%20Collaborazione%20tra%20PNS%20-%20%20Assonautica%20-%20Unioncamere.docx
8. Assolombarda, *Polo Nazionale della dimensione Subacquea: nuovo bando da 50 milioni*. https://www.assolombarda.it/servizi/industria-innovazione-e-qualita/informazioni/pns-2013-polo-nazionale-della-dimensione-subacquea-nuove-opportunita-per-le-imprese-high-tech
9. Normattiva, *Legge 26 gennaio 2026, n. 9 – Disposizioni in materia di sicurezza delle attività subacquee*. https://www.normattiva.it/eli/id/2026/01/27/26G00024/CONSOLIDATED
10. Altalex, *Italia: disciplina della dimensione subacquea*, 7 February 2026. https://www.altalex.com/documents/news/2026/02/07/italia-disciplina-dimensione-subacquea
11. CSET (Georgetown), *Leviathan Wakes: China's Growing Fleet of Autonomous Undersea Vehicles*. https://cset.georgetown.edu/article/leviathan-wakes-chinas-growing-fleet-of-autonomous-undersea-vehicles/
12. US-China Economic and Security Review Commission, statement of A. Erickson, March 2026. https://www.uscc.gov/sites/default/files/2026-03/Andrew_Erickson_Statement_for_the_Record.pdf
13. Commission Delegated Regulation (EU) 2020/1749, Annex I, category 8 (marine). https://legislation.gov.uk/eur/2020/1749/annex/I/division/10/data.pdf
14. Regulation (EU) 2021/821 (dual-use), consolidated text. https://eur-lex.europa.eu/eli/reg/2021/821/2025-11-15/eng
15. PortNews, *Fincantieri to spend €600m on four underwater acquisitions*, 6 July 2026. https://en.portnews.ru/news/393775/
16. BCC Research, *Autonomous Underwater Vehicles: Global Markets to 2030*, June 2025. https://www.bccresearch.com/market-research/instrumentation-and-sensors/autonomous-underwater-vehicles-report.html
17. Mordor Intelligence, *Unmanned Underwater Vehicle Market*. https://www.mordorintelligence.com/industry-reports/unmanned-underwater-vehicle-market
18. GWEC, *Offshore wind installed capacity reaches 83 GW…* (Global Offshore Wind Report 2025). https://gwec.net/news/offshore-wind-installed-capacity-reaches-83-gw-as-new-report-finds-2024-a-record-year-for-construction-and-auctions
19. Offshorewind.biz, *Global offshore wind capacity reaches 83 GW…*, 1 August 2025. https://www.offshorewind.biz/2025/08/01/global-offshore-wind-capacity-reaches-83-gw-100-gw-more-to-be-awarded-in-2025-2026-new-report-says
20. Offshore Magazine, *Offshore wind's next growth phase shifts toward emerging markets*. https://www.offshore-mag.com/renewable-energy/article/55405003/offshore-winds-next-growth-phase-shifts-toward-emerging-markets-despite-industry-headwinds
21. Naval News, *Fincantieri Acquires Four Companies to Expand Underwater Drone Business*, July 2026. https://www.navalnews.com/naval-news/2026/07/fincantieri-acquires-four-companies-to-expand-underwater-drone-business/
22. Teleborsa / Borsa Italiana, *Fincantieri punta sulla subacquea*, 6 July 2026. https://www.borsaitaliana.it/borsa/notizie/teleborsa/finanza/fincantieri-punta-sulla-subacquea-nasce-un-nuovo-campione-globale-17_2026-07-06_TLB.html
23. Il Sole 24 Ore, *Fincantieri establishes an underwater division comprising eight companies*. https://en.ilsole24ore.com/art/fincantieri-crea-polo-subacquea-8-aziende-11-mld-ricavi-e-200-mln-ebitda-AJcAmK
24. Il Sole 24 Ore, *Fincantieri: four acquisitions totalling 600 million…*. https://en.ilsole24ore.com/art/fincantieri-4-acquisitions-600-million-takes-a-526-per-cent-stake-in-nextgeo-followed-by-a-takeover-bid-AJWaTF
25. Orion Group, *The Deepwater Dilemma: Navigating Offshore Recruitment*. https://www.orionjobs.com/resources/blog/the-deepwater-dilemma--navigating-offshore-recruitment/
26. Hart Energy, *ROV demand rests on rising talent*. https://hartenergy.com/ep/exclusives/rov-demand-rests-rising-talent-174876
27. Offshore Energy, *Boskalis Subsea Services launches large-scale recruitment drive for new ROV department*, January 2026. https://www.offshore-energy.biz/?p=790052
28. arXiv 2609.29467, *Hierarchical Edge Computing in SAGSIN* (section on underwater sensor networks). https://arxiv.org/pdf/2609.29467
29. JPT/SPE, *Advances Needed to Untether AUVs From Support Vessels*. https://jpt.spe.org/advances-needed-untether-auvs-support-vessels

Patent evidence: `outputs/tables/step2_key_results.csv` and the tables of `notebooks/02_step2_competitive_landscape.ipynb` (PROD run of 8 December 2026).
