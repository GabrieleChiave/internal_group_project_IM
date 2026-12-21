"""
Unit tests of the indicators
The counts of Step 1 are SQL queries run on TIP; its growth measures are tested here.
Each test builds a tiny table whose result can be computed by hand and checks that the function of src/ returns it.
"""

import numpy as np
import pandas as pd
import pytest

from src import clean
from src import future as F
from src import landscape_step1 as S1
from src import landscape_step2 as L
from src import quadrant as Q
from src import recommend as R
from src import score as S



# Step 0 · families and truncation (src/clean.py)
CFG = {"years": [1990, 2025], "truncated_years": {"earliest_filing_year": 3}, "family_time_column": "earliest_filing_year",
       "ipr_type": "PI"}


# the last complete year = last year of the window minus the truncated years
def test_last_complete_year():
    # LAST_COMPLETE_YEAR = YEAR_MAX - TRUNCATED_YEARS = 2025 - 3
    assert clean.last_complete_year(CFG) == 2022


# applications -> families: only patents of invention in the window, dated by the earliest priority year
def test_families_from_applications():
    apps = pd.DataFrame({
        "appln_id": [1, 2, 3, 4],
        "docdb_family_id": [10, 10, 20, 30],
        "ipr_type": ["PI", "PI", "UM", "PI"],         # family 20 is a utility model: dropped
        "earliest_filing_year": [2015, 2013, 2016, 1985],       # family 30 is before the window: dropped
        "appln_auth": ["US", "EP", "CN", "JP"],
        "appln_title": ["a", "b", "c", "d"],
        "by_keywords": [True, False, True, False], "by_context_keywords": [False] * 4,
        "by_ipc": [False] * 4, "by_cpc": [False, True, False, True],
    })
    fam = clean.families_from_applications(apps, CFG)
    assert fam["docdb_family_id"].tolist() == [10]
    row = fam.iloc[0]
    assert row["year"] == 2013                # family year = earliest priority year
    assert row["n_applications"] == 2
    assert row["offices"] == "EP US"
    assert row["source"] == "classes and keywords"    # one application by keywords, one by CPC



# Step 1 · growth (src/landscape_step1.py)

# CAGR = (last / first)^(1 / years) - 1, in %
def test_cagr():
    assert S1.cagr(100, 200, 10) == pytest.approx((2 ** 0.1 - 1) * 100)    # doubling in 10 years: +7.18% a year
    assert S1.cagr(100, 100, 5) == pytest.approx(0.0)
    assert np.isnan(S1.cagr(0, 50, 10))                                       # no start count: not defined


# growth table: total growth and CAGR between a start year and the end year, for each level and scope
def test_growth_table():
    totals = pd.DataFrame({("family", "sector"): [100, 400], ("family", "all patents"): [1000, 1100]}, index=[2010, 2020])
    table = S1.growth_table(totals, starts=[2010], end=2020, levels=("family",)).set_index("scope")
    assert table.loc["sector", "growth (%)"] == pytest.approx(300.0)
    assert table.loc["sector", "CAGR (%)"] == pytest.approx((4 ** 0.1 - 1) * 100)
    assert table.loc["all patents", "growth (%)"] == pytest.approx(10.0)
    assert table.loc["sector", "period"] == "2010-2020"


# Step 2 · applicant names (src/landscape_step2.py, section 1)
GENERIC = {"HARBIN", "TIANJIN", "UNIVERSITY", "OF", "INSTITUTE", "QINGDAO", "CHINA"}

OWNERS = [
    {"phrase": "FINCANTIERI", "match": "word", "unless": "", "owner": "FINCANTIERI (WITH WASS)"},
    {"phrase": "WASS", "match": "start", "unless": "", "owner": "FINCANTIERI (WITH WASS)"},
    {"phrase": "CSIC", "match": "word", "unless": "UNIVERSITY", "owner": "CSSC"},
]


# name cleaning: full-width letters and legal forms give the same cleaned name
def test_clean_name_full_width():
    assert L.clean_name("株式会社ＦＵＬＬＤＥＰＴＨ") == L.clean_name("FULLDEPTH CO LTD") == "FULLDEPTH"


# brand key: the first word, plus the following words while they are generic
def test_brand_key():
    assert L.brand_key("SONY PICTURES ENTERTAINMENT", GENERIC) == "SONY"
    assert L.brand_key("HARBIN ENGINEERING UNIVERSITY", GENERIC) == "HARBIN ENGINEERING"
    assert L.brand_key("HARBIN INSTITUTE OF TECHNOLOGY", GENERIC) == "HARBIN INSTITUTE OF TECHNOLOGY"
    assert L.brand_key("HARBIN INSTITUTE OF TECHNOLOGY", GENERIC, max_words=3) == "HARBIN INSTITUTE OF"
    assert L.brand_key("CHINA", GENERIC) == "CHINA"


# ownership facts: a phrase matches whole words, only at the start if asked, and not with an "unless" word
def test_owner_of():
    assert L.owner_of("WASS SUBMARINE SYSTEMS", OWNERS) == "FINCANTIERI (WITH WASS)"
    assert L.owner_of("SWASS SYSTEMS", OWNERS) is None                       # whole words only
    assert L.owner_of("NO 710 RESEARCH INSTITUTE OF CSIC", OWNERS) == "CSSC"
    assert L.owner_of("HARBIN ENGINEERING UNIVERSITY CSIC LAB", OWNERS) is None   # "unless"
    assert L.owner_of("ACME WASS", OWNERS) is None          # "start": only at the start


# containment: a name that contains another sector name joins it, unless followed by OF
def test_contained_name():
    others = {"HARBIN ENGINEERING UNIVERSITY", "TIANJIN UNIVERSITY"}
    assert L.contained_name("QINGDAO CENTER OF HARBIN ENGINEERING UNIVERSITY", others) == "HARBIN ENGINEERING UNIVERSITY"
    assert L.contained_name("TIANJIN UNIVERSITY OF TECHNOLOGY", others) is None    # followed by OF
    assert L.contained_name("TIANJIN UNIVERSITY", others) is None                  # not the name itself


# generic words: frequent first words, frequent inner words, places and function words
def test_generic_words():
    first = pd.Series({"SHANGHAI": 5000, "SONY": 900})
    inner = pd.Series({"OCEAN": 12, "SONY": 1})
    g = L.generic_words(first, 3000, inner, 5, places={"GUILIN"}, language={"OF"})
    assert g == {"SHANGHAI", "OCEAN", "GUILIN", "OF"}
    assert L.inner_word_counts(["A OCEAN B", "C OCEAN", "OCEAN D"])["OCEAN"] == 2      # not as first word


# harmonisation of a small set of names, scored against a gold standard with F1 = 1
def test_harmonise():
    names = ["SONY CORP", "SONY EUROPE GMBH", "HARBIN ENGINEERING UNIVERSITY", "HARBIN INSTITUTE OF TECHNOLOGY",
             "QINGDAO CENTER OF HARBIN ENGINEERING UNIVERSITY", "TIANJIN UNIVERSITY", "TIANJIN UNIVERSITY OF TECHNOLOGY",
             "WASS SUBMARINE SYSTEMS SRL", "FINCANTIERI SPA"]
    t = L.harmonise(names, GENERIC, OWNERS, weights={"SONY CORP": 5, "SONY EUROPE GMBH": 1}).set_index("psn_name")["applicant"]
    assert t["SONY CORP"] == t["SONY EUROPE GMBH"] == "SONY"                 # the name with most families
    assert t["HARBIN ENGINEERING UNIVERSITY"] != t["HARBIN INSTITUTE OF TECHNOLOGY"]
    assert t["QINGDAO CENTER OF HARBIN ENGINEERING UNIVERSITY"] == "HARBIN ENGINEERING UNIVERSITY"
    assert t["TIANJIN UNIVERSITY"] != t["TIANJIN UNIVERSITY OF TECHNOLOGY"]
    assert t["WASS SUBMARINE SYSTEMS SRL"] == t["FINCANTIERI SPA"] == "FINCANTIERI (WITH WASS)"
    # the gold standard of the course is scored with the same function
    gold = pd.Series([1, 1, 2, 3, 2, 4, 5, 6, 6])
    assert L.precision_recall_f1(gold, t.reindex(names).to_numpy())["F1"] == 1.0


# persons keep their own name: a shared surname does not merge them
def test_harmonise_individuals():
    t = L.harmonise(["WANG WEI", "WANG LEI", "WANGSU TECH"], set(), individuals={"WANG WEI", "WANG LEI"})
    assert t["applicant"].nunique() == 3     # a surname is not a brand


# containment is followed to the end of the chain (A in B, B in C: A goes to C)
def test_harmonise_containment_followed_to_the_end():
    # A contains B, B contains C: A ends with C (not with B); a group named after a moved name follows it
    generic = {"SYSTEMS", "INFORMATION", "AND", "ELECTRONIC", "INTEGRATION"} | GENERIC
    names = ["BAE SYSTEMS", "BAE SYSTEMS INFORMATION AND ELECTRONIC", "BAE SYSTEMS INFORMATION AND ELECTRONIC SYSTEMS"]
    t = L.harmonise(names, generic | {"BAE"}).set_index("psn_name")["applicant"]
    assert set(t) == {"BAE SYSTEMS"}


# pairwise precision, recall and F1 of a grouping against a gold standard
def test_precision_recall_f1():
    # gold: {a, b} {c}; prediction puts all three together: 1 true pair of 3 predicted pairs
    out = L.precision_recall_f1(["g1", "g1", "g2"], ["p", "p", "p"])
    assert out["precision"] == pytest.approx(1 / 3)
    assert out["recall"] == pytest.approx(1.0)


# precision of the merges: pairs to label, precision and its 95% Wilson interval
def test_merged_pairs_and_precision():
    t = pd.DataFrame({"cleaned": ["SONY", "SONY EUROPE", "SONY PICTURES", "WASS", "FINCANTIERI"],
                      "owner": [None, None, None, "F", "F"], "applicant": ["SONY"] * 3 + ["F", "F"]})
    pairs = L.merged_pairs(t)
    assert len(pairs) == 3                                                 # owned names left out
    labels = pd.DataFrame({"name_a": ["SONY", "SONY"], "name_b": ["SONY EUROPE", "SONY PICTURES"], "label": [1, 0]})
    res, _ = L.precision_from_labels(pairs, labels)
    assert res["labelled"] == 2 and res["to label"] == 1 and res["precision"] == 0.5
    assert 0 < res["95% low"] < 0.5 < res["95% high"] < 1


# the sample of pairs to label does not change when pairs outside it are removed
def test_sample_pairs_is_stable():
    pairs = pd.DataFrame({"applicant": "X", "name_a": [f"A{i}" for i in range(50)], "name_b": [f"B{i}" for i in range(50)]})
    s1 = L.sample_pairs(pairs, 10)
    s2 = L.sample_pairs(pairs.drop(index=[i for i in range(50) if f"A{i}" not in set(s1["name_a"])][:5]), 10)
    assert list(s1["name_a"]) == list(s2["name_a"])          # removing pairs outside the sample changes nothing


# ownership candidates: pairs of applicants that file many families together, persons excluded
def test_cofiling_candidates():
    links = pd.DataFrame({"unit_id": [1, 1, 2, 2, 3, 3, 4], "applicant": ["P", "S", "P", "S", "P", "S", "P"]})
    c = L.cofiling_candidates(links, min_shared=3)
    assert c.loc[0, "first"] == "P" and c.loc[0, "second"] == "S"
    assert c.loc[0, "shared families"] == 3 and c.loc[0, "share of the smaller"] == 1.0
    typed = links.assign(type=["firm", "individual"] * 3 + ["firm"])
    assert L.cofiling_candidates(typed, min_shared=3).empty                  # inventors are not owners


# country of an applicant: from the ownership fact when there is one, else from PATSTAT
def test_prepare_applicants_country_from_ownership_fact(tmp_path):
    raw = pd.DataFrame({"unit_id": [1, 2, 3], "year": 2020, "psn_id": [1, 2, 3],
                        "psn_name": ["CRRC TIMES ELECTRIC", "CRRC TIMES ELECTRIC", "SOIL MACHINE DYNAMICS"],
                        "psn_sector": "COMPANY", "ctry": ["", "", "GB"], "appln_auth": ["CN", "CN", "GB"]})
    table = {n: "CRRC (WITH SMD)" for n in raw["psn_name"]}
    no_fact = L.prepare_applicants(raw, "cleanco", table)
    assert set(no_fact["ctry"]) == {"GB"}                     # the only known country in PATSTAT is the subsidiary's
    f = tmp_path / "owners.csv"
    f.write_text("phrase,match,unless,owner,country,relation,source\nCRRC,word,,CRRC (WITH SMD),CN,group,x\n"
                 "HUANENG,word,,CHINA HUANENG GROUP,,group,x\n")
    assert L.owner_countries(f) == {"CRRC (WITH SMD)": "CN"}
    links = L.prepare_applicants(raw, "cleanco", table, countries=L.owner_countries(f))
    assert set(links["ctry"]) == {"CN"} and set(links["ctry_source"]) == {"ownership fact"}



# Step 2 · concentration (src/landscape_step2.py)

# Herfindahl index HH = sum of squared shares
def test_herfindahl():
    assert L.herfindahl([50, 50]) == pytest.approx(0.5)
    assert L.herfindahl([1, 1, 1, 1]) == pytest.approx(0.25)
    assert L.herfindahl([7]) == pytest.approx(1.0)        # monopoly


# CR4 = share of the four largest applicants
def test_concentration_ratio():
    # sorted 5, 5, 4, 3, 2, 1: the four largest hold 17 of 20
    assert L.concentration_ratio([5, 4, 3, 2, 1, 5], 4) == pytest.approx(85.0)


# Gini coefficient from the Lorenz curve
def test_gini():
    assert L.gini([3, 3, 3, 3]) == pytest.approx(0.0)           # perfect equality
    # Lorenz curve 0, 0, 0, 0, 1: area below it 0.125, Gini = (0.5 - 0.125) / 0.5
    assert L.gini([0, 0, 0, 10]) == pytest.approx(0.75)


# coefficient of variation = standard deviation (n - 1) / mean
def test_coefficient_of_variation():
    assert L.coefficient_of_variation([1, 2, 3]) == pytest.approx(0.5)      # sd 1, mean 2
    assert L.coefficient_of_variation([4, 4, 4]) == pytest.approx(0.0)


# Lorenz curve: cumulative share of applicants (smallest first) against their cumulative share of families
def test_lorenz_curve():
    firms, families = L.lorenz_curve([2, 1, 1])
    assert firms == pytest.approx([0, 1 / 3, 2 / 3, 1])
    assert families == pytest.approx([0, 0.25, 0.5, 1])


# Lotka: slope of log(applicants with n families) on log(n)
def test_lotka():
    # 8 applicants with 1 family, 4 with 2, 2 with 4: each doubling of n halves the applicants, slope -1
    slope, _ = L.lotka([1] * 8 + [2] * 4 + [4] * 2)
    assert slope == pytest.approx(-1.0)
    assert np.isnan(L.lotka([1, 1, 2])[0])                                   # fewer than 3 values of n: not defined


# the six measures of the course in one row
def test_six_measures():
    row = L.six_measures([1, 1, 2])
    assert row["firms"] == 3 and row["patents (sum over firms)"] == 4
    assert row["HH"] == pytest.approx(0.25 ** 2 + 0.25 ** 2 + 0.5 ** 2)     # 0.375
    assert row["1/HH"] == pytest.approx(1 / 0.375)
    assert row["CR4 (%)"] == pytest.approx(100.0)                            # fewer than 4 applicants hold everything
    assert row["Gini"] == pytest.approx(L.gini([1, 1, 2]))


# trend of concentration over windows: small first windows skipped, course rule on HH and CR4
def test_concentration_trend():
    over_time = pd.DataFrame({"families": [50, 200, 400], "HH": [0.30, 0.01, 0.02], "CR4 (%)": [60, 10, 20]},
                             index=["w1", "w2", "w3"])
    start, _, _, trend = L.concentration_trend(over_time, min_families=100)
    assert start == "w2"       # the small first window is skipped
    assert trend == "consolidating"
    over_time.loc["w3", "CR4 (%)"] = 5
    assert L.concentration_trend(over_time, 100)[3].startswith("mixed")



# Step 2 · subfields and Innovation Maturity Matrix (src/landscape_step2.py)

# Y tagging codes and 2000-series indexing codes are recognised and left out
def test_is_tagging_or_indexing():
    assert L.is_tagging_or_indexing("Y02A90/30")
    assert L.is_tagging_or_indexing("B63G2008/002")
    assert not L.is_tagging_or_indexing("B63G8/001")


# recency of a subfield: weighted mean position of its families in the window
def test_recency():
    # 3 years; all filings in year 3: R = 3 / 3 = 1; all in year 1: 1/3; spread evenly: (1+2+3) / (3*3) = 2/3
    assert L.recency({2020: 5}, (2018, 2020)) == pytest.approx(1.0)
    assert L.recency({2018: 5}, (2018, 2020)) == pytest.approx(1 / 3)
    assert L.recency({2018: 1, 2019: 1, 2020: 1}, (2018, 2020)) == pytest.approx(2 / 3)
    assert np.isnan(L.recency({2010: 4}, (2018, 2020)))      # nothing in the window


# Innovation Maturity Matrix: relative recency, intensity and the four quadrants
def test_maturity_matrix():
    # group A: 4 families, all old; group B: 4 families, all recent; group C: 1 family (below min_families)
    family_year = pd.Series({1: 2018, 2: 2018, 3: 2018, 4: 2018, 5: 2020, 6: 2020, 7: 2020, 8: 2020, 9: 2019})
    family_cpc = pd.DataFrame({"unit_id": [1, 2, 3, 4, 5, 6, 7, 8, 9, 5],
                               "cpc": ["A01B1/00"] * 4 + ["B63G8/00"] * 4 + ["G01S15/00", "Y02A90/30"]})
    table, r_sector = L.maturity_matrix(family_cpc, family_year, (2018, 2020), min_families=2)
    assert r_sector == pytest.approx((4 * 1 + 1 * 2 + 4 * 3) / (3 * 9))
    assert list(table.index) == ["B63G8", "A01B1"]           # G01S15 left out, Y tagging code ignored
    assert table.loc["B63G8", "relative recency"] > 1 > table.loc["A01B1", "relative recency"]
    # equal sizes: neither is above the median, so the recent one is "emerging", the old one "modest development"
    assert table.loc["B63G8", "quadrant"] == "emerging interest"
    assert table.loc["A01B1", "quadrant"] == "modest development"



# growth of the subfields: families of each CPC main group in two periods, share of the period and its change
def test_subfield_growth():
    family_cpc = pd.DataFrame({"unit_id": [1, 2, 3, 4, 5, 3],
                               "cpc": ["B63G8/001", "G05D1/02", "B63G8/00", "G05D1/10", "G05D1/20", "B63G2008/002"]})
    family_year = pd.Series({1: 2010, 2: 2010, 3: 2020, 4: 2020, 5: 2020})
    out = L.subfield_growth(family_cpc, family_year, past=(2010, 2010), recent=(2020, 2020))
    assert list(out.index) == ["G05D1", "B63G8"]                             # 2000-series indexing code left out
    assert out.loc["G05D1", "growth (%)"] == pytest.approx(100.0)            # 1 -> 2 families
    assert out.loc["G05D1", "change of share (pp)"] == pytest.approx(200 / 3 - 50)   # 1 of 2 -> 2 of 3 families
    assert out.loc["B63G8", "change of share (pp)"] == pytest.approx(100 / 3 - 50)


# Step 3 · present score (src/score.py)

# influence normalised by the mean of the cohort, with missing values and zero means handled
def test_normalise_by_cohort():
    values = pd.Series([1.0, 3.0, 2.0, 2.0, np.nan, 0.0, 0.0])
    cohort = pd.Series(["a", "a", "b", "b", "b", "c", "c"])
    out = S.normalise_by_cohort(values, cohort)
    assert out.iloc[:4].tolist() == pytest.approx([0.5, 1.5, 1.0, 1.0])
    assert np.isnan(out.iloc[4])        # missing stays missing
    assert out.iloc[5:].tolist() == [0.0, 0.0]     # cohort with mean 0: 0, not a division by zero


# a cohort too small falls back to the priority year alone
def test_cohort_keys_fall_back_to_year():
    families = pd.DataFrame({"cpc4": ["B63G"] * 3 + ["G01S"], "priority_year": [2015] * 4})
    keys = S.cohort_keys(families, min_cohort=3)
    assert keys.tolist() == ["B63G 2015"] * 3 + ["all 2015"]


# forward citations counted within w years, missing if the window is not complete
def test_forward_citations_window():
    families = pd.DataFrame({"docdb_family_id": [1, 2], "first_publn_year": [2015, 2023]})
    fcit = pd.DataFrame({"cited_family": [1, 1, 1], "citing_family": [7, 8, 9], "lag": [1, 5, 6]})
    fwd = S.forward_citations(fcit, families, w=5, last_year=2025)
    assert fwd.iloc[0] == 2        # the citation 6 years later is outside the window
    assert np.isnan(fwd.iloc[1])   # 2023 + 5 > 2025: window not complete


# national applications, grant rate and number of offices per family
def test_success_and_globalization():
    members = pd.DataFrame({"docdb_family_id": [1, 1, 1, 1], "appln_auth": ["US", "EP", "WO", "DE"],
                            "appln_kind": ["A", "A", "W", "T"], "granted": ["Y", "N", "N", "Y"]})
    national = S.national_applications(members)                 # WO and kind T removed
    assert sorted(national.appln_auth) == ["EP", "US"]
    assert S.family_success(national).loc[1] == pytest.approx(0.5)
    assert S.offices_per_family(national).loc[1] == 2


# change of share: second half of the window minus the first half, in percentage points
def test_change_of_share():
    share = pd.DataFrame({"X": [0.10, 0.10, 0.20, 0.20]}, index=[2010, 2011, 2012, 2013])
    # mean 2012-2013 minus mean 2010-2011, in percentage points
    assert S.change_of_share(share, (2010, 2013), 2011)["X"] == pytest.approx(10.0)


# aggregation of the indicators (reciprocal rank fusion and mean) and the final ranking
def test_combine_and_rank():
    table = pd.DataFrame({"a": [3.0, 2.0, 1.0], "b": [30.0, 20.0, 10.0]}, index=["X", "Y", "Z"])
    w = {"a": 1, "b": 1}
    rrf = S.combine(table, w, "rrf", rrf_c=60)
    assert rrf["X"] == pytest.approx(100.0)                     # first on every indicator = 100
    assert S.final_rank(rrf).tolist() == [1, 2, 3]
    mean = S.combine(pd.DataFrame({"a": [1.0, 1.0], "b": [2.0, 2.0]}), w, "mean", rrf_c=60)
    assert mean.tolist() == pytest.approx([100.0, 100.0])       # every firm at the mean = 100
    with pytest.raises(ValueError):
        S.combine(table, w, "median", rrf_c=60)



# yearly share of the sector's families held by each firm
def test_yearly_shares():
    fam_firm = pd.DataFrame({"docdb_family_id": [1, 3, 4], "firm": ["A", "A", "B"]})
    families = pd.DataFrame({"docdb_family_id": [1, 2, 3, 4], "priority_year": [2010, 2010, 2011, 2011]})
    shares = S.yearly_shares(fam_firm, families, top=["A", "B"])
    assert shares.loc[2010, "A"] == pytest.approx(0.5) and shares.loc[2010, "B"] == pytest.approx(0.0)
    assert shares.loc[2011, "A"] == pytest.approx(0.5) and shares.loc[2011, "B"] == pytest.approx(0.5)


# blocking family: cited as X or I by a number of families in the top share of its cohort, and at least once
def test_blocking_families():
    families = pd.DataFrame({"docdb_family_id": [1, 2, 3, 4]})
    xi, blocking = S.blocking_families(families, {1: 5, 2: 1, 3: 0}, cohort=["c"] * 4, top_share=0.25)
    # counts 5, 1, 0, 0: the 75th percentile is 2, so only family 1 is blocking
    assert list(xi) == [5, 1, 0, 0]
    assert list(blocking) == [1, 0, 0, 0]


# quadrilateral family: filed at all of CN, EP, JP and US
def test_quadrilateral():
    national = pd.DataFrame({"docdb_family_id": [1, 1, 1, 1, 2, 2],
                             "appln_auth": ["CN", "EP", "JP", "US", "EP", "US"]})
    quad = S.quadrilateral(national, ["CN", "EP", "JP", "US"])
    assert bool(quad.loc[1]) is True and bool(quad.loc[2]) is False


# Step 4 · future score (src/future.py)

# originality = 1 - sum of squared shares of the subclasses of the cited patents
def test_originality():
    bw_pat = pd.DataFrame({"docdb_family_id": [1, 1, 2, 2, 3], "cited_pat_publn_id": [11, 12, 11, 13, 11]})
    cited_cpc = pd.DataFrame({"cited_pat_publn_id": [11, 12, 13], "cpc": ["B63G8/00", "B63G9/00", "G01S15/00"]})
    o = F.originality(bw_pat, cited_cpc)
    assert o.loc[1] == pytest.approx(0.0)    # both cited patents in B63G
    assert o.loc[2] == pytest.approx(0.5)    # 1 - (0.5^2 + 0.5^2)
    assert np.isnan(o.loc[3])     # fewer than 2 cited patents


# new CPC pairs: first time two main groups are combined, and across sections
def test_recombination():
    tech = pd.DataFrame({"docdb_family_id": [1, 1, 2, 2, 3, 3],
                         "group": ["B63G8", "G01S15", "B63G8", "G01S15", "B63G8", "B63C11"],
                         "section": ["B", "G", "B", "G", "B", "B"]})
    year = pd.Series({1: 2010, 2: 2012, 3: 2012})
    _, new_pair, new_far = F.recombination(tech, year)
    assert new_pair.to_dict() == {1: 1, 2: 0, 3: 1}     # family 2 repeats a pair first seen in 2010
    assert new_far.to_dict() == {1: 1, 2: 0, 3: 0}      # family 3's new pair is inside section B


# target: highly cited = top share of its priority year within h years, unknown if the window is not complete
def test_target():
    year = pd.Series({1: 2015, 2: 2015, 3: 2015, 4: 2015, 5: 2024})
    fcit = pd.DataFrame({"cited_family": [1, 1, 1, 2], "citing_family": [7, 8, 9, 7], "citing_year": [2016, 2017, 2017, 2016]})
    fwd, y, _ = F.target(fcit, year, h=3, last_year=2025, top_share=0.25)
    assert fwd.loc[1] == 3 and fwd.loc[3] == 0
    assert y.loc[1] == 1 and y.loc[2] == 0 and y.loc[3] == 0
    assert np.isnan(y.loc[5])      # 2024 + 3 > 2025: target unknown


# family score: each ingredient divided by its mean, weighted, 100 = average family
def test_ratio_to_mean():
    t = pd.DataFrame({"a": [1.0, 3.0], "b": [2.0, 2.0]})
    assert F.ratio_to_mean(t, {"a": 1, "b": 1}).tolist() == pytest.approx([75.0, 125.0])



# backward citations at publication: patents and non-patent documents cited, examination and opposition left out
def test_backward_citations():
    cit = pd.DataFrame({"pat_publn_id": [11, 11, 11, 11, 22],
                        "citn_origin": ["APP", "SEA", "EXA", "SEA", "SEA"],
                        "cited_pat_publn_id": [100, 101, 102, 100, 0],
                        "cited_npl_publn_id": ["0", "0", "0", "0", "900"]})
    pubs = pd.DataFrame({"pat_publn_id": [11, 22], "docdb_family_id": [1, 2]})
    _, counts = F.backward_citations(cit, pubs)
    assert counts.loc[1, "backward_pat"] == 2                                # 100 and 101; 102 (EXA) dropped, 100 counted once
    assert counts.loc[2, "backward_npl"] == 1


# precision@k: share of highly cited families among the k ranked first
def test_precision_at_k():
    y = pd.Series([1, 0, 1, 0])
    p = F.precision_at_k(y, [0.9, 0.8, 0.7, 0.1], ks=(1, 2, 3))
    assert p["precision@1"] == pytest.approx(1.0)
    assert p["precision@2"] == pytest.approx(0.5)
    assert p["precision@3"] == pytest.approx(2 / 3)


# ranking quality: average precision, ROC AUC and lift (AP / base rate); a random ranking has lift 1
def test_ranking_quality():
    y = pd.Series([1, 1, 0, 0])
    table = F.ranking_quality(y, {"perfect": [4, 3, 2, 1]})
    assert table.loc["perfect", "average precision"] == pytest.approx(1.0)
    assert table.loc["perfect", "ROC AUC"] == pytest.approx(1.0)
    assert table.loc["perfect", "lift (AP / base rate)"] == pytest.approx(2.0)   # base rate 0.5
    assert table.loc["random ranking", "lift (AP / base rate)"] == pytest.approx(1.0)


# family score of the recipe: each ingredient divided by its mean over the reference families, weighted mean x 100
def test_family_rule_score():
    feat = pd.DataFrame({"a": [1.0, 3.0], "b": [2.0, 2.0]})
    score = F.family_rule_score(feat, {"a": 1, "b": 1}, reference=feat.index)
    assert score.tolist() == pytest.approx([75.0, 125.0])                  # 100 x (0.5 x 1/2 + 0.5 x 1), 100 x (0.5 x 3/2 + 0.5 x 1)


# firm aggregates of the family scores: count, mean, sum, top decile, max, mean of the best three
def test_firm_aggregates():
    score = pd.Series({1: 10.0, 2: 20.0, 3: 30.0, 4: 40.0})
    fam_firm = pd.DataFrame({"docdb_family_id": [1, 2, 3, 4], "firm": ["A", "A", "A", "B"]})
    agg = F.firm_aggregates(score, fam_firm, top=["A", "B", "C"], top_decile_of=score)
    assert agg.loc["A", "families"] == 3 and agg.loc["A", "sum"] == pytest.approx(60.0)
    assert agg.loc["A", "top3"] == pytest.approx(20.0) and agg.loc["A", "max"] == pytest.approx(30.0)
    assert agg.loc["B", "top_decile"] == pytest.approx(1.0)                  # 40 is above the 90th percentile (37)
    assert agg.loc["C"].sum() == 0                                           # a firm without families gets 0


# Step 5 · quadrant (src/quadrant.py)

# quadrant of a firm from its position against the two medians
@pytest.mark.parametrize("x, y, expected", [(2, 2, "Leaders"), (0, 2, "Challengers"),
                                            (2, 0, "Visionaries"), (0, 0, "Niche players"),
                                            (1, 1, "Niche players")])   # on the median = not above it
def test_quadrant(x, y, expected):
    assert Q.quadrant(x, y, xm=1, ym=1) == expected


# reading of a quadrant: acquisition target, partner or not feasible
def test_reading():
    assert Q.reading("Visionaries", large=False, feasible="yes") == "acquisition target?"
    assert Q.reading("Visionaries", large=True, feasible="yes") == "partner?"
    assert Q.reading("Challengers", large=False, feasible="yes") == "partner?"
    assert Q.reading("Leaders", large=False, feasible="no") == "not feasible for the client"



# Step 6 · core competences and fit (src/recommend.py)

# revealed technological advantage: share of the firm in a code divided by the share of the sector
def test_rta():
    firm = pd.Series({"B63G": 5, "G01S": 5})
    sector = pd.Series({"B63G": 10, "G01S": 50})
    out = R.rta(firm, 10, sector, 100)
    assert out["B63G"] == pytest.approx(5.0)      # 50% of the firm vs 10% of the sector
    assert out["G01S"] == pytest.approx(1.0)


# cosine similarity of two portfolios: 1 = same profile, 0 = no code in common
def test_cosine():
    a = pd.Series({"B63G": 2, "G01S": 1})
    assert R.cosine(a, a * 3) == pytest.approx(1.0)
    assert R.cosine(pd.Series({"B63G": 1}), pd.Series({"H04B": 1})) == pytest.approx(0.0)


# share of the firm's families in codes that are new to the client
def test_new_to_client():
    firm = pd.Series({"B63G": 3, "H04B": 1})
    client = pd.Series({"B63G": 10, "H04B": 1})         # H04B below min_client_families: new to the client
    assert R.new_to_client(firm, client, min_client_families=2) == pytest.approx(0.25)


# persistence: share of the years since entry with at least one family
def test_persistence():
    assert R.persistence([2010, 2012, 2012], last_year=2012) == pytest.approx(2 / 3)
    assert np.isnan(R.persistence([2024], last_year=2022))


# a toy sector shared by the next tests: five families of three firms in four codes
def _step6_toy():
    codes = pd.DataFrame({"unit_id": [1, 1, 2, 3, 4, 5], "code": ["B63G", "F16L", "B63G", "F16L", "B63G", "H04B"]})
    fam_firm = pd.DataFrame({"docdb_family_id": [1, 2, 3, 4, 5], "firm": ["PICK", "A", "A", "B", "PICK"]})
    family_year = pd.Series({1: 2015, 2: 2021, 3: 2022, 4: 2021, 5: 2021})
    return codes, fam_firm, family_year


# firms active in a set of codes in a period (imitability in VRIO)
def test_firms_active_in():
    codes, fam_firm, family_year = _step6_toy()
    # in 2020-2022: B63G by A (2) and B (4); F16L by A (3): the combination only by A; the pick excluded
    assert R.firms_active_in(codes, fam_firm, family_year, ["B63G"], (2020, 2022), exclude=["PICK"]) == ["A", "B"]
    assert R.firms_active_in(codes, fam_firm, family_year, ["B63G", "F16L"], (2020, 2022), exclude=["PICK"]) == ["A"]
    assert R.firms_active_in(codes, fam_firm, family_year, ["F16L"], (2010, 2016), exclude=["PICK"]) == []


# exploration: share of recent families with at least one code new to the portfolio
def test_exploration_share():
    codes, _, family_year = _step6_toy()
    # the pick: family 1 (2015: B63G, F16L) before the window, family 5 (2021: H04B, new) in it -> 1.0
    assert R.exploration_share(codes, [1, 5], family_year, (2020, 2022)) == pytest.approx(1.0)
    # firm A: families 2 (B63G) and 3 (F16L), both in the window, nothing before: all new -> 1.0
    assert R.exploration_share(codes, [2, 3], family_year, (2020, 2022)) == pytest.approx(1.0)
    # a family in the window that only repeats a known code -> 0
    codes2 = pd.concat([codes, pd.DataFrame({"unit_id": [6], "code": ["B63G"]})])
    fy2 = pd.concat([family_year, pd.Series({6: 2021})])
    assert R.exploration_share(codes2, [1, 6], fy2, (2020, 2022)) == pytest.approx(0.0)
    assert np.isnan(R.exploration_share(codes, [1], family_year, (2020, 2022)))


# technological overlap between target and acquirer, in both directions
def test_overlap():
    target, acquirer = {"B63G8", "F16L1", "B63C11", "B63B27"}, {"B63G8", "F42B19"}
    assert R.overlap(target, acquirer) == pytest.approx(0.25)   # the acquirer files in 1 of the target's 4 groups
    assert R.overlap(acquirer, target) == pytest.approx(0.5)    # the target files in 1 of the acquirer's 2 groups
    assert np.isnan(R.overlap(set(), acquirer))
    assert len(R.OVERLAP_READING) == 4


# freedom to operate: families of other firms in the pick's groups, recent and filed at EP or US
def test_fto_holders():
    groups = pd.DataFrame({"unit_id": [1, 2, 3, 4, 5], "code": ["B63G8", "B63G8", "B63G8", "F16L1", "B63G8"]})
    members = pd.DataFrame({"docdb_family_id": [1, 2, 3, 4, 5], "appln_auth": ["EP", "CN", "US", "EP", "EP"]})
    fam_firm = pd.DataFrame({"docdb_family_id": [1, 2, 3, 4, 5], "firm": ["PICK", "A", "B", "C", "B"]})
    family_year = pd.Series({1: 2020, 2: 2020, 3: 2020, 4: 2020, 5: 1990})
    n, holders = R.fto_holders(groups, members, fam_firm, family_year, ["B63G8"], ["PICK"], ["EP", "US"], 2003)
    # family 1 is the pick's, 2 is CN only, 4 is another group, 5 is too old: only family 3 (firm B)
    assert n == 1 and holders.to_dict() == {"B": 1}
