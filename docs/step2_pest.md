# Step 2 · PEST analysis of the underwater-drone sector (draft)

**Team 39 · client: Fincantieri** · draft of 7 December 2026, to be reviewed by the team before it goes in the deck.

Patent data tell who invents, what and where; the PEST analysis adds **why** (notebook 11 §5.4). We follow the five
stages of the course: identify the factors, analyse their effect, classify them as **opportunity (O)** or
**threat (T)** for Fincantieri, prioritise them, and suggest an action. The column *patent evidence* links each
factor to a result of `notebooks/02_step2_competitive_landscape.ipynb` (section in brackets) that the team checks
once the notebook has run on PROD: a factor with no check in the data stays a hypothesis.

Priority: **H** high (affects the recommendation of Step 6), **M** medium, **L** low.

## PEST table (deck)

| | Factor | Effect on the sector | O/T for Fincantieri | Priority | Patent evidence to check | Sources |
|---|---|---|---|---|---|---|
| **P** | Protection of critical undersea infrastructure after the cable and pipeline incidents in the Baltic: NATO *Baltic Sentry* (Jan 2025) and the EU Action Plan on Cable Security (Feb 2025), which calls for dual-use underwater and surface drones and a network of underwater sensors | New public demand for surveillance and inspection drones, sensors and communication | **O** | H | growth of sonar (G01S15), communication through water (H04B13/H04B11), docking (B63G2008/008) [6] | [1] [2] |
| **P** | Rearmament and naval programmes for uncrewed underwater systems, e.g. Australia's A$1.7 bn Ghost Shark XL-AUV contract with Anduril (Sep 2025) | Defence is the largest market for AUVs; new, software-first entrants win programmes against traditional primes | **O** (demand) / **T** (new competitors) | H | entrants among the top applicants; position of Anduril and of the US primes [5.1, 5.2] | [3] [4] |
| **P** | Italian industrial policy for the underwater domain: *Polo Nazionale della dimensione Subacquea* (PNS), led by the Italian Navy with three ministries, €50 m call in 2025 with up to 50% co-funding; Law 9/2026 on the safety of underwater activities, with a new national agency and rules on underwater vehicles and infrastructure | Public funding of R&D in Italy and a national rulebook; a home market where Fincantieri is the reference player | **O** | H | Italian applicants and their trend [5.4]; Fincantieri and WASS in the watch list [5.2] | [5] [6] |
| **P** | Export controls on dual-use and military items (EU Regulation 2021/821, national arms-export rules) and the US–China technology rivalry | Limits sales and acquisitions across blocs; Chinese targets are in practice out of reach for an Italian defence group | **T** | M | share of Chinese applicants and concentration by country [4.3, 5.4] | EU Reg. 2021/821 |
| **E** | Market growth: estimates around USD 4 bn for AUVs in 2025, growing at about 15–17% a year to 2030–2033 (estimates of market-research firms, to be used as an order of magnitude) | Room for several players; the patent boom should mirror it | **O** | M | families per year and entry [Step 0, 5.3] | [7] [8] |
| **E** | Consolidation by acquisition: Fincantieri bought Leonardo's underwater business (WASS, Jan 2025, EV up to €415 m) and announced about €600 m for NextGeo, WSense, Graal Tech and Defcomm (Jul 2026) | The client is already a buyer in the sector; the next targets must fill the gaps of this portfolio | **O** | H | do the targets patent, and in which subfields? [5.2, 6] | [9] [10] |
| **E** | Offshore energy and subsea services: resident drones that live on the seabed and reduce support vessels (Saipem Hydrone-R, Equinor with Eelume); offshore wind, decommissioning and CCS as next markets | A civil market for the same vehicles (dual use) that reduces dependence on defence budgets | **O** | M | growth of docking and charging (B63G2008/008, H02J7, H02J50) and manipulators (B25J) [6] | [11] |
| **E** | Deep-sea minerals: the US executive order of April 2025 to permit seabed mining, while the ISA mining code is not agreed | Possible demand for survey and work-class vehicles, with high regulatory and reputational uncertainty | **O** (uncertain) | L | survey and seabed groups (G01C13, G01V1) [6] | [12] |
| **S** | Environmental and ocean-science missions: monitoring, mapping of the seabed, aquaculture; public acceptance of drones that replace divers in dangerous work | Civil demand and talent attracted by the "blue economy"; safety rules favour uncrewed operation | **O** | L | aquaculture (A01K61) and hull cleaning (B63B59) groups [6] | [5] [11] |
| **S** | Concerns on seabed mining and on the militarisation of the oceans | Reputational risk for dual-use players | **T** | L | – | [12] |
| **T** | Autonomy and AI: navigation without GPS, target recognition, swarms; still limited by underwater communication and by batteries (most AUVs need recharging within about a day) | The value moves from the hull to software, sensors, communication and energy | **O** if acquired, **T** if not | H | growth of G06N3, G06V, G05D1, H04B13, H02J7 [6]; young firms among the applicants [5.1] | [13] |
| **T** | China's state-driven push (universities and institutes such as Harbin Engineering University and the Shenyang Institute of Automation) | A large and fast-growing share of the world's patents, mostly by universities and public institutes, mostly filed in China only | **T** (technology race) | M | share of CN applicants, CN universities in the top table, concentration in CN [4.3, 5.1, 5.4] | [13] |

## Notes for the deck

- **Mandatory**: the kick-off asks for the PEST table in the deck. The table above is the long version; the deck
  can keep the **H** rows and refer to this file in the technical appendix.
- **Before using a row**: open the source, check the figure, and replace *patent evidence to check* with the
  number found in the notebook (or delete the column if the link is weak).
- **Link to Step 6**: the H factors point to targets in surveillance and inspection (sonar, underwater
  communication), docking and charging, and autonomy software; Step 3 should score the applicants active in these
  subfields.

## Sources

1. NATO Allied Maritime Command, *NATO Baltic Sentry steps up patrols in the Baltic Sea to safeguard critical undersea infrastructure*, 2025. https://mc.nato.int/media-centre/news/2025/nato-baltic-sentry-steps-up-patrols-in-the-baltic-sea-to-safeguard-critical-undersea-infrastructure.aspx
2. European Commission, *EU Action Plan on Cable Security* (JOIN(2025) 9), 21 February 2025. https://digital-strategy.ec.europa.eu/en/library/eu-action-plan-cable-security-joint-communication ; summary: https://www.eunews.it/en/2025/02/21/drones-spare-parts-and-sanctions-eu-unveils-action-plan-for-submarine-cable-security/
3. Australian Minister for Defence, *Equipping the Royal Australian Navy with next generation autonomous undersea vehicles*, 10 September 2025. https://www.minister.defence.gov.au/media-releases/2025-09-10/equipping-royal-australian-navy-next-generation-autonomous-undersea-vehicles
4. SNS Insider via GlobeNewswire, *AUV market size to hit USD 14.51 billion by 2033*, 11 December 2025 (defence holds the largest share in 2025). https://www.globenewswire.com/news-release/2025/12/11/3203843/0/en/Autonomous-Underwater-Vehicle-AUV-Market-Size-to-Hit-USD-14-51-Billion-by-2033-Research-by-SNS-Insider.html
5. Assolombarda, *PNS – Polo Nazionale della dimensione Subacquea: nuovo bando da 50 milioni di euro*, 2025. https://www.assolombarda.it/servizi/industria-innovazione-e-qualita/informazioni/pns-2013-polo-nazionale-della-dimensione-subacquea-nuove-opportunita-per-le-imprese-high-tech
6. Legge 26 gennaio 2026, n. 9, *Disposizioni in materia di sicurezza delle attività subacquee*, GU n. 21 of 27 January 2026. https://www.normattiva.it/eli/id/2026/01/27/26G00024/CONSOLIDATED
7. Same as [4]: USD 4.23 bn in 2025, CAGR 16.6% 2026–2033.
8. BCC Research, *Autonomous underwater vehicles: global markets to 2030* (CAGR 16.7%). https://www.bccresearch.com/pressroom/ias/bcc-research-forecasts-167-cagr
9. Fincantieri, *Fincantieri completes the acquisition of Leonardo's UAS underwater business*, 14 January 2025 (€287 m at closing, enterprise value up to €415 m). https://www.fincantieri.com/en/media/press-releases/2025/fincantieri-completes-the-acquisition-of-leonardos-uas-underwater-business
10. MarineLink, *Fincantieri strikes four deals*, 6 July 2026 (NextGeo, WSense, Graal Tech, Defcomm; about €600 m). https://www.marinelink.com/news/fincantieri-strikes-four-deals-m-540937 ; Il Sole 24 Ore: https://en.ilsole24ore.com/art/fincantieri-4-acquisitions-600-million-takes-a-526-per-cent-stake-in-nextgeo-followed-by-a-takeover-bid-AJWaTF
11. Offshore Technology, *Resident AUVs are reshaping vessel demand*, 2 November 2026. https://www.offshore-technology.com/features/resident-auvs-are-reshaping-vessel-demand/
12. The White House, *Fact sheet: Unleashing America's offshore critical minerals and resources*, April 2025. https://www.whitehouse.gov/fact-sheets/2025/04/fact-sheet-president-donald-j-trump-unleashes-americas-offshore-critical-minerals-and-resources/ ; Harvard EELP, *Deep-sea mining regulatory tracker*: https://eelp.law.harvard.edu/tracker/deep-sea-mining
13. R. Fedasiuk, *Leviathan wakes: China's growing fleet of autonomous undersea vehicles*, CSET / CIMSEC, August 2021. https://cset.georgetown.edu/article/leviathan-wakes-chinas-growing-fleet-of-autonomous-undersea-vehicles/

*Drafted with a generative-AI assistant (see the README); every source must be opened and checked by the team.*
