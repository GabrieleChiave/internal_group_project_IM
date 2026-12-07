"""
Team 39 · Underwater drones · Step 2 · competitive landscape (pandas only, no PATSTAT access).

Kick-off, Step 2: "Who is competing, how concentrated the field is, where the action is, and which players
deserve to be scored":
    - concentration: Herfindahl-Hirschman index (HHI) and the other measures of Liston-Heyes & Pilkington (2004);
    - entry: new applicants per year (never patented before), their share of families, rate of disappearance;
    - subfields: growth of CPC groups.

Most functions come from notebook 11 (tutorial_1/11_competitive_landscape.ipynb). In the notebook they read
global constants (NAME_METHOD, SPLIT_YEAR, ...); here the constants are parameters, read from
config/step2.yaml by the Step 2 notebook. The PATSTAT queries of Step 2 are in src/extract_step2.py.

How to read the comments: [COURSE nb §x] identical, [COURSE nb §x, adapted] changed as explained, [OURS] ours.
"""
import re
from math import comb

import numpy as np
import pandas as pd
from scipy import stats


# =====================================================================================================
# 1. Applicant names (notebook 11 §2)
# =====================================================================================================
# [COURSE 11 §2.2] identical set of legal forms, [OURS] extended with the legal forms of the countries that
# file most in our sector (CN, KR, NO, FR, IT): checked on the top applicants of the sector
LEGAL_FORMS = {
    "INC", "INCORPORATED", "CORP", "CORPORATION", "CO", "COMPANY", "LTD", "LIMITED", "LLC", "LP", "PLC",
    "GMBH", "AG", "KG", "MBH", "SE", "SA", "SAS", "SPA", "SRL", "BV", "NV", "AB", "AS", "ASA", "OY", "OYJ",
    "KK", "KABUSHIKI", "KAISHA", "LTDA", "PTY", "THE", "AKTIENGESELLSCHAFT", "GESELLSCHAFT",
    # [OURS]
    "SARL", "SASU", "SCARL", "SRLS", "GROUP", "HOLDING", "HOLDINGS",
}


def clean_with_dictionary(name):
    """[COURSE 11 §2.2] identical. Upper-case, keep letters and digits only, and drop legal-form words at the
    start and at the end."""
    words = re.sub(r"[^A-Z0-9 ]", " ", str(name).upper()).split()
    while words and words[-1] in LEGAL_FORMS:
        words.pop()
    while words and words[0] in LEGAL_FORMS:
        words.pop(0)
    return " ".join(words)


def clean_with_cleanco(name):
    """[COURSE 11 §2.2] identical. Remove legal forms with cleanco, then apply the cleaning of method A."""
    from cleanco import basename           # imported here: the package is installed by the notebook (%pip)
    return clean_with_dictionary(basename(str(name)))


def applicant_type(psn_sector):
    """[COURSE 11 §2.3] identical. Translate the PATSTAT psn_sector into the types used in the deck."""
    s = str(psn_sector).upper()
    if "UNIVERSITY" in s:
        return "university"
    if "COMPANY" in s:
        return "firm"
    if "GOV" in s:
        return "government / non-profit"
    if "HOSPITAL" in s:
        return "hospital"
    if "INDIVIDUAL" in s:
        return "individual"
    return "unknown"


def load_aliases(path):
    """[OURS] manual merges decided by the team after reading the top of the list (notebook 11 §2.2: "look at
    the top of your list by hand: in the end, you decide what one applicant is").
    CSV with the columns `name` (a consolidated name) and `applicant` (the name it is merged into)."""
    try:
        aliases = pd.read_csv(path, comment="#")
    except FileNotFoundError:
        return {}
    aliases = aliases.dropna(subset=["name", "applicant"])
    return dict(zip(aliases["name"].str.strip(), aliases["applicant"].str.strip()))


def apply_name_rules(name, rules, level="group"):
    """[OURS] regular-expression rules of config/step2.yaml (`name_rules`), applied to a cleaned name in order.
    Each rule has `pattern`, `name` (may use \\1 for the groups of the pattern) and `level`:
        - "entity": spellings of the SAME organisation (e.g. NO 710 RESEARCH INSTITUTE = 710TH RESEARCH INSTITUTE);
        - "group":  the organisation that controls it (e.g. the CSSC institutes -> CSSC), used if level == "group".
    Entity rules are applied before group rules, so a group rule can match the canonical entity name."""
    for wanted in ("entity", "group"):
        if wanted == "group" and level != "group":
            break
        for rule in rules or []:
            if rule.get("level", "entity") != wanted:
                continue
            m = re.search(rule["pattern"], name)
            if m:
                name = m.expand(rule["name"])
                break                                       # one rule per level: the first that matches
    return name


def consolidated_names(psn_names, method="cleanco", aliases=None, rules=None, level="group"):
    """[COURSE 11 §2.3, adapted: the method is a parameter instead of the global NAME_METHOD;
    [OURS] then the regular-expression rules (entity, then group level) and the manual aliases].
    Dictionary {PATSTAT name: consolidated name}."""
    names = sorted(set(psn_names))
    if method == "dictionary":
        out = {n: clean_with_dictionary(n) for n in names}
    elif method == "cleanco":
        out = {n: clean_with_cleanco(n) for n in names}
    else:                                                   # "psn": PATSTAT standardised names as they are
        out = {n: n for n in names}
    aliases = aliases or {}
    return {n: aliases.get(apply_name_rules(c, rules, level), apply_name_rules(c, rules, level))
            for n, c in out.items()}


# [OURS] types from the name, for the applicants whose psn_sector is UNKNOWN (e.g. most institutes of the Chinese
# shipbuilding group: "NO 719 RESEARCH INSTITUTE ..."). Checked on the top 100 applicants.
NAME_TYPES = [
    (r"UNIVERSITY|COLLEGE|\bSCHOOL\b|\bUNIV\b", "university"),
    (r"INSTITUTE|ACADEMY|RESEARCH CENT|LABORATORY|PROVING GROUND|\bNAVY\b|MINISTRY|ADMINISTRATION", "government / non-profit"),
]


def type_from_name(name):
    """[OURS] type of an applicant from its name, used only when PATSTAT says "unknown"."""
    for pattern, kind in NAME_TYPES:
        if re.search(pattern, name):
            return kind
    return "unknown"


NON_NATIONAL_OFFICES = {"WO", "EP", "EA", "AP", "OA", "GC"}   # regional and PCT offices: not a country


def country_from_offices(offices):
    """[OURS] the applicant's country when PATSTAT has none: the filing office, if the family (as found in Step 0)
    was filed at ONE national office only. 67% of the applicant rows have no person_ctry_code, almost all of them
    in families filed only in China: without this, the Chinese share is under-estimated. Families filed at several
    national offices stay without a country (the office does not say where the owner is)."""
    national = set(str(offices).split()) - NON_NATIONAL_OFFICES
    return national.pop() if len(national) == 1 else np.nan


def prepare_applicants(raw, method="cleanco", aliases=None, rules=None, level="group", family_offices=None):
    """[COURSE 11 §2.3, adapted: method and aliases are parameters; [OURS] name rules and level, type from the name,
    country from the filing office (see the two functions above)]
    From (unit_id, year, person) rows to one row per (unit_id, applicant) with type and country.
    `family_offices`: Series unit_id -> offices of the family (column `offices` of Step 0), or None."""
    df = raw.copy()
    df["applicant"] = df["psn_name"].map(consolidated_names(df["psn_name"], method, aliases, rules, level))
    df = df[df["applicant"].str.len() > 0]                  # [OURS] names made only of legal forms
    df["type"] = df["psn_sector"].map(applicant_type)
    # [OURS] one type per applicant: the most frequent known one (the course keeps the first row's type
    # in the top table; a firm with one row "unknown" would otherwise depend on the row order); else from the name
    known_type = df[df["type"] != "unknown"].groupby("applicant")["type"].agg(lambda t: t.value_counts().index[0])
    df["type"] = df["applicant"].map(known_type)
    df["type"] = df["type"].fillna(df["applicant"].map(type_from_name))
    # [COURSE 11 §2.3] one country per applicant: the most frequent known one;
    # [OURS] if PATSTAT has none for any of its rows, the most frequent single filing office
    df["ctry"] = df["ctry"].replace("", np.nan)
    known = df.dropna(subset=["ctry"]).drop_duplicates(["unit_id", "applicant", "ctry"])
    main_country = known.groupby("applicant")["ctry"].agg(lambda c: c.value_counts().index[0])
    df["ctry_source"] = np.where(df["applicant"].isin(main_country.index), "PATSTAT", None)
    if family_offices is not None:
        df["office_ctry"] = df["unit_id"].map(family_offices).map(country_from_offices)
        guess = (df[~df["applicant"].isin(main_country.index)].dropna(subset=["office_ctry"])
                 .drop_duplicates(["unit_id", "applicant"])
                 .groupby("applicant")["office_ctry"].agg(lambda c: c.value_counts().index[0]))
        df.loc[df["applicant"].isin(guess.index), "ctry_source"] = "filing office"
        main_country = pd.concat([main_country, guess])
    df["ctry"] = df["applicant"].map(main_country)
    return df[["unit_id", "year", "applicant", "type", "ctry", "ctry_source"]].drop_duplicates(["unit_id", "applicant"])


def alias_candidates(names, threshold=0.85):
    """[OURS] help for the manual merges: pairs of names (e.g. the top 100 applicants) that start with the same
    word or are very similar (difflib ratio >= threshold). The team reads them and copies the real merges into
    config/applicant_aliases.csv; nothing is merged automatically (HARBIN ENGINEERING UNIVERSITY and HARBIN
    INSTITUTE OF TECHNOLOGY share the first word but are two universities)."""
    from difflib import SequenceMatcher
    names = list(dict.fromkeys(names))
    rows = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            same_first = a.split()[:1] == b.split()[:1]
            ratio = SequenceMatcher(None, a, b).ratio()
            if same_first or ratio >= threshold:
                rows.append({"name": b, "applicant": a, "same first word": same_first, "similarity": round(ratio, 2)})
    return pd.DataFrame(rows, columns=["name", "applicant", "same first word", "similarity"])


def pairs_inside(group_sizes):
    """[COURSE 11 §2.4] identical."""
    return sum(comb(int(n), 2) for n in group_sizes)


def precision_recall_f1(gold_groups, predicted_groups):
    """[COURSE 11 §2.4] identical. Pairwise precision, recall and F1 of a grouping against the gold groups."""
    df = pd.DataFrame({"gold": list(gold_groups), "pred": list(predicted_groups)})
    tp = pairs_inside(df.groupby(["gold", "pred"]).size())
    tp_fp = pairs_inside(df.groupby("pred").size())
    tp_fn = pairs_inside(df.groupby("gold").size())
    precision = tp / tp_fp if tp_fp else 1.0
    recall = tp / tp_fn
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"groups found": df["pred"].nunique(), "precision": precision, "recall": recall, "F1": f1}


# =====================================================================================================
# 2. Concentration measures (notebook 11 §3), identical
# =====================================================================================================
def concentration_ratio(patents_per_firm, k):
    """[COURSE 11 §3] identical. Share (%) of all patents held by the k largest firms."""
    largest_first = np.sort(patents_per_firm)[::-1]
    return largest_first[:k].sum() / largest_first.sum() * 100


def herfindahl(patents_per_firm):
    """[COURSE 11 §3] identical. Sum of the squared shares of the firms (0-1; x 10,000 for the HHI scale)."""
    shares = np.asarray(patents_per_firm) / np.sum(patents_per_firm)
    return np.sum(shares ** 2)


def coefficient_of_variation(patents_per_firm):
    """[COURSE 11 §3] identical."""
    x = np.asarray(patents_per_firm, dtype=float)
    return x.std(ddof=1) / x.mean()


def lorenz_curve(patents_per_firm):
    """[COURSE 11 §3] identical."""
    x = np.sort(patents_per_firm)
    share_of_firms = np.arange(0, len(x) + 1) / len(x)
    share_of_patents = np.concatenate([[0], np.cumsum(x) / x.sum()])
    return share_of_firms, share_of_patents


def gini(patents_per_firm):
    """[COURSE 11 §3] identical."""
    share_of_firms, share_of_patents = lorenz_curve(patents_per_firm)
    widths = np.diff(share_of_firms)
    heights = (share_of_patents[1:] + share_of_patents[:-1]) / 2
    return (0.5 - np.sum(widths * heights)) / 0.5


def lotka(patents_per_firm):
    """[COURSE 11 §3] identical. Slope (and p-value) of log(number of firms with n patents) on log(n)."""
    f = pd.Series(patents_per_firm).value_counts().sort_index()
    if len(f) < 3:
        return np.nan, np.nan
    fit = stats.linregress(np.log(f.index), np.log(f.values))
    return fit.slope, fit.pvalue


def six_measures(patents_per_firm):
    """[COURSE 11 §3] identical. All the measures for one group of applicants, as one row of a table."""
    lotka_slope, lotka_pvalue = lotka(patents_per_firm)
    return {
        "applicants": len(patents_per_firm),
        "families (sum over applicants)": int(np.sum(patents_per_firm)),
        "CV": coefficient_of_variation(patents_per_firm),
        "CR4 (%)": concentration_ratio(patents_per_firm, 4),
        "CR8 (%)": concentration_ratio(patents_per_firm, 8),
        "HH": herfindahl(patents_per_firm),
        "1/HH": 1 / herfindahl(patents_per_firm),
        "Lotka L": lotka_slope,
        "Lotka p-value": lotka_pvalue,
        "Gini": gini(patents_per_firm),
    }


def concentration_over_time(links, year_min, last_complete_year, window=3):
    """[OURS, written from the text of COURSE 11 §5.1, which describes it without code]: HH, 1/HH, CR4 and CR8
    on windows of `window` consecutive years (the last window ends at the last complete year).
    Rising HH and CR4 with falling 1/HH mean consolidation."""
    rows = []
    end = last_complete_year
    while end - window + 1 >= year_min:
        start = end - window + 1
        per_applicant = links[links["year"].between(start, end)].groupby("applicant")["unit_id"].nunique()
        if len(per_applicant):
            rows.append({
                "window": f"{start}-{end}", "end year": end, "applicants": len(per_applicant),
                "families": links.loc[links["year"].between(start, end), "unit_id"].nunique(),
                "HH": herfindahl(per_applicant), "HHI (x10,000)": herfindahl(per_applicant) * 10_000,
                "1/HH": 1 / herfindahl(per_applicant),
                "CR4 (%)": concentration_ratio(per_applicant, 4), "CR8 (%)": concentration_ratio(per_applicant, 8),
            })
        end -= window
    return pd.DataFrame(rows).sort_values("end year").set_index("window")


# =====================================================================================================
# 3. Incumbents and entrants (notebook 11 §5.2)
# =====================================================================================================
def first_patent_ever(raw, first_patents, method="cleanco", aliases=None, rules=None, level="group"):
    """[COURSE 11 §5.0 cell 4 + §5.2, adapted: written as a function] first patent ever (any field) of each
    consolidated applicant: the earliest among the PATSTAT names it groups."""
    psn = raw[["psn_id", "psn_name"]].drop_duplicates().merge(first_patents, on="psn_id")
    psn["applicant"] = psn["psn_name"].map(consolidated_names(psn["psn_name"], method, aliases, rules, level))
    return psn.groupby("applicant")["first_patent_year"].min()


def top_applicants_table(links, first_ever, split_year, young_firm_year):
    """[COURSE 11 §5.2, adapted: parameters instead of globals; [OURS] the type "young firm (start-up proxy)":
    a firm whose first patent ever, in any field, is from `young_firm_year` on. The kick-off asks for the type
    firm / start-up / university; PATSTAT has no start-up flag, so we use the age of the patent portfolio.]"""
    by_applicant = links.groupby("applicant")
    table = pd.DataFrame({
        "type": by_applicant["type"].first(),
        "country": by_applicant["ctry"].first(),
        "families": by_applicant["unit_id"].nunique(),
        f"families since {split_year}": links[links["year"] >= split_year].groupby("applicant")["unit_id"].nunique(),
        "first year in the sector": by_applicant["year"].min(),
        "last year in the sector": by_applicant["year"].max(),
        "first patent ever": first_ever,
    }).dropna(subset=["families"]).fillna({f"families since {split_year}": 0})
    table["status"] = np.where(table["first year in the sector"] < split_year, "incumbent", "entrant")
    young = (table["type"] == "firm") & (table["first patent ever"] >= young_firm_year)
    table.loc[young, "type"] = "young firm (start-up proxy)"
    table["share of sector families (%)"] = table["families"] / links["unit_id"].nunique() * 100
    return table.sort_values("families", ascending=False)


def screen_players(top_applicants, links, family_offices, split_year, types, exclude_countries=(), min_families=5,
                   min_families_since_split=2):
    """[OURS] kick-off, Step 2: "screen the players worth scoring" (Step 3). Keeps the applicants of the given types
    and countries with enough families, still active after split_year, and adds two quick signals for Step 3:
        - families in the last 5 years of the window, as a share of the applicant's families (momentum);
        - share of its families filed at more than one office (international reach, a first look at globalization).
    The criteria are in config/step2.yaml (`screen`), each with its reason."""
    since = f"families since {split_year}"
    keep = (top_applicants["type"].isin(types)
            & ~top_applicants["country"].isin(exclude_countries)
            & (top_applicants["families"] >= min_families)
            & (top_applicants[since] >= min_families_since_split))
    out = top_applicants.loc[keep].copy()
    sub = links[links["applicant"].isin(out.index)].copy()
    sub["multi-office"] = sub["unit_id"].map(family_offices).fillna("").str.split().str.len() > 1
    out["families filed at 2+ offices (%)"] = sub.groupby("applicant")["multi-office"].mean() * 100
    out[f"share of families since {split_year} (%)"] = out[since] / out["families"] * 100
    return out


def entry_exit_table(links, first_ever, last_complete_year):
    """[COURSE 11 §5.2] identical, written as a function. Active applicants, new to the sector, new to patenting,
    entrants' share of families and rate of disappearance, year by year."""
    by_applicant = links.groupby("applicant")
    first_year = by_applicant["year"].min()
    last_year = by_applicant["year"].max()

    active = links[["applicant", "year"]].drop_duplicates()
    active["new to the sector"] = active["year"] == active["applicant"].map(first_year)
    active["new to patenting"] = active["year"] == active["applicant"].map(first_ever)
    active["last family"] = active["year"] == active["applicant"].map(last_year)

    table = active.groupby("year").agg(
        active_applicants=("applicant", "count"),
        new_to_the_sector=("new to the sector", "sum"),
        new_to_patenting=("new to patenting", "sum"),
        leaving=("last family", "sum"),
    )
    table["rate of disappearance (%)"] = table["leaving"] / table["active_applicants"] * 100
    table.loc[table.index > last_complete_year - 3, "rate of disappearance (%)"] = np.nan
    links_new = links.assign(new=links["year"] == links["applicant"].map(first_year))
    table["entrants' share of families (%)"] = (
        links_new.groupby(["year", "unit_id"])["new"].any().groupby("year").mean() * 100)
    return table


def country_shares(links, years, top=8):
    """[OURS] share of the families of each period with at least one applicant of the country (a family with
    applicants of two countries counts for both). Shows where the inventive activity moves, which Step 1
    describes by filing office and Step 2 by owner."""
    rows = {}
    for label, (start, end) in years.items():
        sub = links[links["year"].between(start, end)]
        n = sub["unit_id"].nunique()
        rows[label] = sub.dropna(subset=["ctry"]).groupby("ctry")["unit_id"].nunique() / n * 100
    table = pd.DataFrame(rows).fillna(0)
    return table.loc[table.iloc[:, -1].sort_values(ascending=False).index[:top]]


# =====================================================================================================
# 4. Subfields (notebook 11 §5.3)
# =====================================================================================================
def subfield(cpc):
    """[COURSE 11 §5.3] identical. CPC group with the first two digits after the slash: H01M8/1004 -> H01M8/10."""
    main_group, subgroup = cpc.split("/")
    return f"{main_group}/{subgroup[:2]}"


def main_group(cpc):
    """[OURS] CPC main group: B63G8/001 -> B63G8, G01S15/89 -> G01S15. Used because the codes of our query are few
    and narrow (most families are found by keywords, Step 0): the subfields must come from ALL the CPC codes of
    the families, and at that breadth the main group is the readable level."""
    return cpc.split("/")[0]


def is_tagging_or_indexing(cpc):
    """[OURS] True for codes that are not technologies of the invention: the Y section (cross-sectional tagging,
    e.g. Y02A "climate change adaptation") and the 2000-series indexing codes (e.g. B63B2035, G06T2207).
    They are left out of the main-group view of the subfields; the vehicle-type view uses the B63G2008 indexing
    codes on purpose."""
    group = main_group(cpc)
    digits = re.sub(r"^[A-HY]\d\d[A-Z]", "", group)
    return cpc.startswith("Y") or (digits.isdigit() and int(digits) >= 2000)


def subfield_growth(family_cpc, past, recent, level="main group", prefixes=None, min_recent=0):
    """[COURSE 11 §5.3, adapted]: families of each subfield in two periods and their growth.
    `level`: "main group" ([OURS], see main_group), "course" (subfield() of the course) or "full" (the whole symbol,
    for indexing codes such as B63G2008/002-008). `prefixes`: keep only the CPC codes starting with them
    (the course keeps the sector's codes). [OURS] also the share of the sector's families of each period, and
    its change: in a sector that grows fast every subfield grows, the change of share says which grow MORE."""
    df = family_cpc
    if prefixes:
        df = df[df["cpc"].str.startswith(tuple(prefixes))]
    if level == "main group":
        df = df[~df["cpc"].map(is_tagging_or_indexing)]     # [OURS] see is_tagging_or_indexing
    key = {"main group": main_group, "course": subfield, "full": lambda c: c}[level]
    df = df.assign(subfield=df["cpc"].map(key)).drop_duplicates(["unit_id", "subfield"])

    n_past = family_cpc.loc[family_cpc["year"].between(*past), "unit_id"].nunique()
    n_recent = family_cpc.loc[family_cpc["year"].between(*recent), "unit_id"].nunique()
    p = df[df["year"].between(*past)].groupby("subfield")["unit_id"].nunique()
    r = df[df["year"].between(*recent)].groupby("subfield")["unit_id"].nunique()
    past_col, recent_col = f"families {past[0]}-{past[1]}", f"families {recent[0]}-{recent[1]}"
    table = pd.DataFrame({past_col: p, recent_col: r}).fillna(0)
    table["growth (%)"] = np.where(table[past_col] > 0, (table[recent_col] / table[past_col] - 1) * 100, np.nan)
    table["share past (%)"] = table[past_col] / n_past * 100
    table["share recent (%)"] = table[recent_col] / n_recent * 100
    table["change of share (pp)"] = table["share recent (%)"] - table["share past (%)"]
    table = table[table[recent_col] >= min_recent]
    return table.sort_values(recent_col, ascending=False)
