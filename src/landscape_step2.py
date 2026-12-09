"""
Team 39 · Underwater drones · Step 2 · competitive landscape (src/landscape_step2.py): applicant names,
concentration, incumbents and entrants, subfields, shortlist for Step 3; the names are also used by Steps 3-4.
The "03_landscape.py" of the kick-off structure covers Steps 1-2: Step 1 is in src/landscape_step1.py.

Most functions are those of notebook 11, moved here so that the notebook stays short and the code is tested once.

How to read the comments
    [COURSE nb §x]           code taken from the course notebook nb, section x (identical unless stated)
    [COURSE nb §x, adapted]  course code with a change, explained in the comment
    [OURS]                   code written by us: the comment says why

One change applies to all the course functions that used global constants (NAME_METHOD, SPLIT_YEAR...): in a module
they are parameters, read by the notebook from config/step2.yaml.
"""
import re
from math import comb

import numpy as np
import pandas as pd
from scipy import stats


# =====================================================================================================
# 1. Applicant names                                                              [COURSE 11 §2.2-2.3]
# =====================================================================================================
# [COURSE 11 §2.2] identical
LEGAL_FORMS = {
    "INC", "INCORPORATED", "CORP", "CORPORATION", "CO", "COMPANY", "LTD", "LIMITED", "LLC", "LP", "PLC",
    "GMBH", "AG", "KG", "MBH", "SE", "SA", "SAS", "SPA", "SRL", "BV", "NV", "AB", "AS", "ASA", "OY", "OYJ",
    "KK", "KABUSHIKI", "KAISHA", "LTDA", "PTY", "THE", "AKTIENGESELLSCHAFT", "GESELLSCHAFT",
}


def clean_with_dictionary(name):
    "[COURSE 11 §2.2] identical. Upper-case, keep letters and digits only, and drop legal-form words at the start and at the end."
    words = re.sub(r"[^A-Z0-9 ]", " ", str(name).upper()).split()
    while words and words[-1] in LEGAL_FORMS:
        words.pop()
    while words and words[0] in LEGAL_FORMS:
        words.pop(0)
    return " ".join(words)


def clean_with_cleanco(name):
    "[COURSE 11 §2.2] identical. Remove legal forms with cleanco, then apply the same upper-case cleaning as method A."
    from cleanco import basename          # [OURS] imported here: the package is installed by the notebook (%pip)
    return clean_with_dictionary(basename(str(name)))


def applicant_type(psn_sector):
    "[COURSE 11 §2.3] identical. Translate the PATSTAT psn_sector into the types used in the deck."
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


def apply_name_rules(name, rules, level="group"):
    """[OURS] 11 §2: "look at the top of your list by hand: in the end, you decide what one applicant is".
    Rules (config/step2.yaml) are regular expressions on the cleaned name: first the "entity" rules (spellings of the
    same organisation), then, if level == "group", the "group" rules (who controls the patents). Within a level, the
    first rule that matches wins; "\\1" in the new name copies a group of the pattern."""
    for current in ("entity", "group"):
        if current == "group" and level != "group":
            break
        for rule in rules:
            if rule["level"] != current:
                continue
            match = re.search(rule["pattern"], name)
            if match:
                name = match.expand(rule["name"])
                break
    return name


def consolidated_names(psn_names, method, rules=(), level="group", aliases=None):
    """[COURSE 11 §2.3, adapted: the method is a parameter instead of the global NAME_METHOD]
    Dictionary {PATSTAT name: consolidated name}. [OURS] then the rules and the manual aliases."""
    names = sorted(set(psn_names))
    if method == "dictionary":
        out = {n: clean_with_dictionary(n) for n in names}
    elif method == "cleanco":
        out = {n: clean_with_cleanco(n) for n in names}
    else:
        out = {n: n for n in names}                     # "psn": PATSTAT standardised names as they are
    # [OURS] a name written only in Chinese, Japanese or Korean characters, or only of legal-form words, is cleaned to
    # "": without this line all those names would become ONE applicant (in our sector: 46 families)
    out = {n: c if c else str(n).strip().upper() for n, c in out.items()}
    out = {n: apply_name_rules(c, rules, level) for n, c in out.items()}           # [OURS]
    aliases = aliases or {}
    return {n: aliases.get(c, c) for n, c in out.items()}                           # [OURS]


def load_aliases(path):
    "[OURS] manual aliases (config/applicant_aliases.csv): {name after the rules: applicant}."
    try:
        df = pd.read_csv(path)
    except FileNotFoundError:
        return {}
    return dict(zip(df["name"], df["applicant"])) if len(df) else {}


NON_NATIONAL_OFFICES = {"WO", "EP", "EA", "AP", "OA", "GC"}      # PCT and regional offices: no country of the owner


def prepare_applicants(raw, method, rules=(), level="group", aliases=None, country_fallback=True):
    """[COURSE 11 §2.3 prepare_applicants, adapted: naming as parameters; one type per applicant]
    From (unit_id, year, person) rows to one row per (unit_id, applicant) with type and country.
    [OURS] country_fallback: an applicant that has no country on any of its families (frequent at CN, JP, KR: 10 §7.2)
    gets the national office where it filed, if it filed at one national office only; `ctry_source` says which."""
    df = raw.copy()

    # 1. the consolidated name of each applicant
    df["applicant"] = df["psn_name"].map(consolidated_names(df["psn_name"], method, rules, level, aliases))

    # 2. the type of applicant
    df["type"] = df["psn_sector"].map(applicant_type)
    # [OURS] one type per applicant: the most frequent known type among its PATSTAT names. With the rules, one applicant
    # groups several names, and some of them (often Chinese institutes) have an empty psn_sector ("unknown")
    known_type = df[df["type"] != "unknown"].drop_duplicates(["unit_id", "applicant", "type"])
    main_type = known_type.groupby("applicant")["type"].agg(lambda t: t.value_counts().index[0])
    df["type"] = df["applicant"].map(main_type).fillna("unknown")

    # 3. one country per applicant: the most frequent known one
    df["ctry"] = df["ctry"].replace("", np.nan)
    known = df.dropna(subset=["ctry"]).drop_duplicates(["unit_id", "applicant", "ctry"])
    main_country = known.groupby("applicant")["ctry"].agg(lambda c: c.value_counts().index[0])
    df["ctry_source"] = np.where(df["applicant"].isin(main_country.index), "PATSTAT", None)   # [OURS]
    df["ctry"] = df["applicant"].map(main_country)

    # 3b. [OURS] fallback: the single national filing office of the applicants without any country
    if country_fallback and "appln_auth" in df:
        offices = (df.loc[df["ctry"].isna() & ~df["appln_auth"].isin(NON_NATIONAL_OFFICES)]
                     .groupby("applicant")["appln_auth"].agg(lambda s: set(s)))
        single = offices[offices.map(len) == 1].map(lambda s: next(iter(s)))
        fill = df["ctry"].isna() & df["applicant"].isin(single.index)
        df.loc[fill, "ctry"] = df.loc[fill, "applicant"].map(single)
        df.loc[fill, "ctry_source"] = "filing office"

    # 4. one row per (patent, applicant)
    return df[["unit_id", "year", "applicant", "type", "ctry", "ctry_source"]].drop_duplicates(["unit_id", "applicant"])


def first_patent_ever(raw, first_patents, method, rules=(), level="group", aliases=None):
    """[COURSE 11 §5.0 cell after the queries, adapted: naming as parameters]
    First patent ever of each consolidated applicant: the earliest among the PATSTAT names it groups."""
    psn = raw[["psn_id", "psn_name"]].drop_duplicates().merge(first_patents, on="psn_id")
    psn["applicant"] = psn["psn_name"].map(consolidated_names(psn["psn_name"], method, rules, level, aliases))
    return psn.groupby("applicant")["first_patent_year"].min()


def rule_check(raw, method, rules):
    """[OURS] for every rule, the PATSTAT names it catches (on the cleaned names) and their families: a name that does
    not belong to the organisation means that the pattern is too broad."""
    clean = {n: consolidated_names([n], method)[n] for n in raw["psn_name"].dropna().unique()}
    names = pd.DataFrame({"psn_name": list(clean), "clean": list(clean.values())})
    names["entity"] = names["clean"].map(lambda n: apply_name_rules(n, rules, level="entity"))   # group rules act on these
    fams = raw.groupby("psn_name")["unit_id"].nunique()
    rows = []
    for rule in rules:
        col = "clean" if rule["level"] == "entity" else "entity"
        hit = names[names[col].map(lambda n: bool(re.search(rule["pattern"], n)))]
        rows.append({"level": rule["level"], "merged into": rule["name"], "PATSTAT names": len(hit),
                     "families": int(raw.loc[raw["psn_name"].isin(hit["psn_name"]), "unit_id"].nunique()),
                     "names caught": "; ".join(hit["clean"].drop_duplicates().head(6)), "reason": rule.get("note", "")})
    return pd.DataFrame(rows), fams


def name_mapping(raw, method, rules, aliases=None):
    """[OURS] every PATSTAT name whose applicant is changed by a rule or an alias: cleaned name, entity, group and
    families. Saved by the notebook as a table, to read all the merges (3.4 shows only examples)."""
    names = pd.Series(raw["psn_name"].dropna().unique())
    out = pd.DataFrame({"psn_name": names, "cleaned": names.map(lambda n: consolidated_names([n], method)[n])})
    out["entity"] = names.map(lambda n: consolidated_names([n], method, rules, "entity", aliases)[n])
    out["group"] = names.map(lambda n: consolidated_names([n], method, rules, "group", aliases)[n])
    out["families"] = out["psn_name"].map(raw.groupby("psn_name")["unit_id"].nunique())
    changed = (out["entity"] != out["cleaned"]) | (out["group"] != out["cleaned"])
    return out[changed].sort_values(["group", "families"], ascending=[True, False]).reset_index(drop=True)


def alias_candidates(names, min_similarity=0.8):
    """[OURS] pairs of names among the largest applicants that start with the same word, or are very similar
    (difflib ratio): candidates to read by hand for config/applicant_aliases.csv or a new rule."""
    from difflib import SequenceMatcher
    names = [n for n in names if n]                 # [OURS] an empty name is contained in every name
    rows = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            ratio = SequenceMatcher(None, a, b).ratio()
            contains = a in b or b in a          # e.g. "METI OF JIANGSU UNIVERSITY..." contains "JIANGSU UNIVERSITY..."
            if contains or ratio >= min_similarity or a.split()[:1] == b.split()[:1]:
                rows.append({"name": a, "applicant": b, "one contains the other": contains, "similarity": round(ratio, 3)})
    out = pd.DataFrame(rows, columns=["name", "applicant", "one contains the other", "similarity"])
    return out.sort_values(["one contains the other", "similarity"], ascending=False)


# [COURSE 11 §2.4] identical
def pairs_inside(group_sizes):
    "Number of pairs of names inside groups of the given sizes: n(n-1)/2 for each group."
    return sum(comb(int(n), 2) for n in group_sizes)


def precision_recall_f1(gold_groups, predicted_groups):
    "[COURSE 11 §2.4] identical. Pairwise precision, recall and F1 of a predicted grouping against the gold groups."
    df = pd.DataFrame({"gold": list(gold_groups), "pred": list(predicted_groups)})
    tp = pairs_inside(df.groupby(["gold", "pred"]).size())
    tp_fp = pairs_inside(df.groupby("pred").size())
    tp_fn = pairs_inside(df.groupby("gold").size())
    precision = tp / tp_fp if tp_fp else 1.0
    recall = tp / tp_fn
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"groups found": df["pred"].nunique(), "precision": precision, "recall": recall, "F1": f1}


# =====================================================================================================
# 2. Concentration                                                                 [COURSE 11 §3, §5.1]
#    In the course "firms" and "patents"; here applicants and families.
# =====================================================================================================
def concentration_ratio(patents_per_firm, k):
    "[COURSE 11 §3] identical. Share (%) of all patents held by the k largest firms."
    largest_first = np.sort(patents_per_firm)[::-1]
    return largest_first[:k].sum() / largest_first.sum() * 100


def herfindahl(patents_per_firm):
    "[COURSE 11 §3] identical. Sum of the squared shares of the firms."
    shares = np.asarray(patents_per_firm) / np.sum(patents_per_firm)
    return np.sum(shares ** 2)


def coefficient_of_variation(patents_per_firm):
    "[COURSE 11 §3] identical. Standard deviation of patents per firm divided by their mean."
    x = np.asarray(patents_per_firm, dtype=float)
    return x.std(ddof=1) / x.mean()


def lorenz_curve(patents_per_firm):
    "[COURSE 11 §3] identical. Cumulative share of firms (smallest first) and cumulative share of their patents."
    x = np.sort(patents_per_firm)
    share_of_firms = np.arange(0, len(x) + 1) / len(x)
    share_of_patents = np.concatenate([[0], np.cumsum(x) / x.sum()])
    return share_of_firms, share_of_patents


def gini(patents_per_firm):
    "[COURSE 11 §3] identical. Area between the diagonal and the Lorenz curve, divided by the area below the diagonal."
    share_of_firms, share_of_patents = lorenz_curve(patents_per_firm)
    widths = np.diff(share_of_firms)
    heights = (share_of_patents[1:] + share_of_patents[:-1]) / 2
    area_below_curve = np.sum(widths * heights)
    return (0.5 - area_below_curve) / 0.5


def lotka(patents_per_firm):
    "[COURSE 11 §3] identical. Slope (and its p-value) of log(number of firms with n patents) on log(n)."
    f = pd.Series(patents_per_firm).value_counts().sort_index()
    if len(f) < 3:
        return np.nan, np.nan
    fit = stats.linregress(np.log(f.index), np.log(f.values))
    return fit.slope, fit.pvalue


def six_measures(patents_per_firm):
    "[COURSE 11 §3] identical. All the measures for one group of firms, as one row of a table."
    lotka_slope, lotka_pvalue = lotka(patents_per_firm)
    return {
        "firms": len(patents_per_firm),
        "patents (sum over firms)": int(np.sum(patents_per_firm)),
        "CV": coefficient_of_variation(patents_per_firm),
        "CR4 (%)": concentration_ratio(patents_per_firm, 4),
        "CR8 (%)": concentration_ratio(patents_per_firm, 8),
        "HH": herfindahl(patents_per_firm),
        "1/HH": 1 / herfindahl(patents_per_firm),
        "Lotka L": lotka_slope,
        "Lotka p-value": lotka_pvalue,
        "Gini": gini(patents_per_firm),
    }


def concentration_over_time(links, year_min, last_complete_year, window):
    """[OURS, following COURSE 11 §5.1]: the course describes "HH, its numbers-equivalent (1/HH) and CR4 on windows
    of WINDOW consecutive years" but has no code for it. Windows start at year_min and end at last_complete_year."""
    rows = []
    starts = range(last_complete_year - window + 1, year_min - 1, -window)          # aligned on the last complete year
    for start in sorted(starts):
        end = start + window - 1
        part = links[links["year"].between(start, end)]
        per_applicant = part.groupby("applicant")["unit_id"].nunique().to_numpy()
        if len(per_applicant) == 0:
            continue
        hh = herfindahl(per_applicant)
        rows.append({"window": f"{start}-{end}", "end year": end, "applicants": len(per_applicant),
                     "families": part["unit_id"].nunique(), "HH": hh, "HHI (x10,000)": hh * 10_000, "1/HH": 1 / hh,
                     "CR4 (%)": concentration_ratio(per_applicant, 4), "CR8 (%)": concentration_ratio(per_applicant, 8)})
    return pd.DataFrame(rows).set_index("window")


def concentration_trend(over_time, min_families):
    """[OURS] compare the last window with the first window that has at least min_families families
    (the course rule: rising HH and CR4 = consolidation; falling HH = de-concentration)."""
    valid = over_time[over_time["families"] >= min_families]
    if len(valid) < 2:                                   # too few large windows: compare all of them
        valid = over_time
    first, last = valid.iloc[0], valid.iloc[-1]
    if last["HH"] > first["HH"] and last["CR4 (%)"] > first["CR4 (%)"]:
        trend = "consolidating"
    elif last["HH"] < first["HH"] and last["CR4 (%)"] < first["CR4 (%)"]:
        trend = "de-concentrating"
    else:
        trend = "mixed (HH and CR4 move in opposite directions)"
    return valid.index[0], first, last, trend


# =====================================================================================================
# 3. Incumbents and entrants                                                          [COURSE 11 §5.2]
# =====================================================================================================
def top_applicants_table(links, first_ever, split_year, young_firm_year=None):
    """[COURSE 11 §5.2 "Top applicants"] identical table, with the split year as a parameter;
    [OURS] a firm whose first patent ever is from young_firm_year on is typed "young firm (start-up proxy)"."""
    by_applicant = links.groupby("applicant")
    top = pd.DataFrame({
        "type": by_applicant["type"].first(),
        "country": by_applicant["ctry"].first(),
        "families": by_applicant["unit_id"].nunique(),
        f"families since {split_year}": links[links["year"] >= split_year].groupby("applicant")["unit_id"].nunique(),
        "first year in the sector": by_applicant["year"].min(),
        "last year in the sector": by_applicant["year"].max(),
        "first patent ever": first_ever,
    }).dropna(subset=["families"]).fillna({f"families since {split_year}": 0})
    top["status"] = np.where(top["first year in the sector"] < split_year, "incumbent", "entrant")
    if young_firm_year is not None:                                                   # [OURS]
        young = (top["type"] == "firm") & (top["first patent ever"] >= young_firm_year)
        top.loc[young, "type"] = "young firm (start-up proxy)"
    return top.sort_values("families", ascending=False)


def entry_exit_table(links, first_ever, last_complete_year):
    """[COURSE 11 §5.2 "Entry and exit, year by year"] identical computation, with the last complete year as a parameter."""
    by_applicant = links.groupby("applicant")
    first_year = by_applicant["year"].min()
    last_year = by_applicant["year"].max()

    active = links[["applicant", "year"]].drop_duplicates()
    active["new to the sector"] = active["year"] == active["applicant"].map(first_year)
    active["new to patenting"] = active["year"] == active["applicant"].map(first_ever)
    active["last family"] = active["year"] == active["applicant"].map(last_year)

    entry_exit = active.groupby("year").agg(
        active_applicants=("applicant", "count"),
        new_to_the_sector=("new to the sector", "sum"),
        new_to_patenting=("new to patenting", "sum"),
        leaving=("last family", "sum"),
    )
    entry_exit["rate of disappearance (%)"] = entry_exit["leaving"] / entry_exit["active_applicants"] * 100
    entry_exit.loc[entry_exit.index > last_complete_year - 3, "rate of disappearance (%)"] = np.nan

    links_new = links.assign(new=links["year"] == links["applicant"].map(first_year))
    entry_exit["entrants' share of families (%)"] = links_new.groupby(["year", "unit_id"])["new"].any().groupby("year").mean() * 100
    return entry_exit


def country_shares(links, periods, top=8):
    """[OURS] share (%) of the families of each period with at least one applicant of the country (by owner,
    while Step 1 counts by filing office). periods = {label: (first year, last year)}."""
    out = {}
    for label, (a, b) in periods.items():
        part = links[links["year"].between(a, b)]
        n = part["unit_id"].nunique()
        out[label] = part.dropna(subset=["ctry"]).groupby("ctry")["unit_id"].nunique() / n * 100
    shares = pd.DataFrame(out).fillna(0)
    return shares.loc[shares.iloc[:, -1].sort_values(ascending=False).index[:top]]


def watch_list_table(links, top_applicants, watch_list, split_year):
    """[OURS] the client and its peers: for each player (a regular expression on the consolidated names), its families
    (counted once even if the player has several names), recent families, first year and best rank."""
    rows = []
    for player, pattern in watch_list.items():
        names = top_applicants.index[top_applicants.index.str.contains(pattern, regex=True)]
        fams = links.loc[links["applicant"].isin(names)]
        rows.append({"player": player, "names found": "; ".join(names[:4]) + (" ..." if len(names) > 4 else ""),
                     "families": fams["unit_id"].nunique(),
                     f"families since {split_year}": fams.loc[fams["year"] >= split_year, "unit_id"].nunique(),
                     "first year in the sector": fams["year"].min() if len(fams) else np.nan,
                     "best rank": int(top_applicants.index.get_indexer(names).min() + 1) if len(names) else np.nan})
    return pd.DataFrame(rows).set_index("player")


def screen_players(top_applicants, links, family_offices, split_year, types, min_families, min_since_split,
                   restricted_countries=(), client=None, already_acquired=None):
    """[OURS] kick-off, Step 2: "screen the players worth scoring". Keeps the applicants of the given types with enough
    families, still active after split_year, and adds two first signals for Step 3: the share of recent families
    (momentum) and the share of families filed at two or more offices (international reach). Applicants of the
    restricted countries are kept and marked "deal feasible for the client: no". The client (regex on the name) is
    left out; the companies it has already acquired (regex) are kept and marked "already acquired by the client"."""
    since = f"families since {split_year}"
    names = top_applicants.index.to_series()
    is_client = names.str.contains(client) if client else False
    keep = top_applicants[~is_client & top_applicants["type"].isin(types)
                          & (top_applicants["families"] >= min_families)
                          & (top_applicants[since] >= min_since_split)].copy()
    keep[f"share of families since {split_year} (%)"] = keep[since] / keep["families"] * 100
    multi = family_offices.map(len) >= 2
    reach = links.assign(multi=links["unit_id"].map(multi)).groupby("applicant")["multi"].mean() * 100
    keep["families filed at 2+ offices (%)"] = keep.index.map(reach)
    keep["deal feasible for the client"] = np.where(keep["country"].isin(restricted_countries), "no", "yes")
    if already_acquired:
        acquired = keep.index.to_series().str.contains(already_acquired)
        keep.loc[acquired, "deal feasible for the client"] = "already acquired by the client"
    return keep


# =====================================================================================================
# 4. Subfields                                                                       [COURSE 11 §5.3]
# =====================================================================================================
def subfield(cpc):
    "[COURSE 11 §5.3] identical. CPC group with the first two digits after the slash: H01M8/1004 -> H01M8/10."
    main_group, subgroup = cpc.split("/")
    return f"{main_group}/{subgroup[:2]}"


def main_group(cpc):
    "[OURS] CPC main group: B63G8/001 -> B63G8 (the level we use: our query has few, narrow codes)."
    return cpc.split("/")[0]


def is_tagging_or_indexing(cpc):
    """[OURS] Y-section tagging codes (Y02...) and 2000-series indexing codes (e.g. B63G2008, G06T2207) describe
    aspects, not technologies: left out of the main-group subfields."""
    group_number = re.match(r"^[A-HY]\d{2}[A-Z](\d+)", cpc)
    return cpc.startswith("Y") or (group_number is not None and int(group_number.group(1)) >= 2000)


def subfield_growth(family_cpc, family_year, past, recent, level="main group", prefixes=None, min_recent=0):
    """[COURSE 11 §5.3, adapted]: families of each subfield in two periods and their growth, as in the course.
    Changes: the level is a parameter ("subfield" = course rule, "main group", "full" = whole symbol); `prefixes`
    restricts the codes (the course keeps the sector's CPC prefixes); [OURS] the share of the families of the period
    and its change (pp). The denominator is the universe of families in `family_year` (a Series family -> year)."""
    df = family_cpc[["unit_id", "cpc"]].copy()
    if prefixes is not None:
        df = df[df["cpc"].str.startswith(tuple(prefixes))]
    if level == "main group":
        df = df[~df["cpc"].map(is_tagging_or_indexing)]
    df["subfield"] = df["cpc"].map({"subfield": subfield, "main group": main_group, "full": lambda c: c}[level])
    df["year"] = df["unit_id"].map(family_year)
    df = df.dropna(subset=["year"]).drop_duplicates(["unit_id", "subfield"])

    n_past = family_year.between(*past).sum()
    n_recent = family_year.between(*recent).sum()
    p = df[df["year"].between(*past)].groupby("subfield")["unit_id"].nunique()
    r = df[df["year"].between(*recent)].groupby("subfield")["unit_id"].nunique()
    out = pd.DataFrame({f"families {past[0]}-{past[1]}": p, f"families {recent[0]}-{recent[1]}": r}).fillna(0)
    out["growth (%)"] = np.where(out.iloc[:, 0] > 0, (out.iloc[:, 1] / out.iloc[:, 0].replace(0, np.nan) - 1) * 100, np.nan)
    out["share past (%)"] = out.iloc[:, 0] / n_past * 100
    out["share recent (%)"] = out.iloc[:, 1] / n_recent * 100
    out["change of share (pp)"] = out["share recent (%)"] - out["share past (%)"]
    out = out[out.iloc[:, 1] >= min_recent]
    return out.sort_values(out.columns[1], ascending=False)


# =====================================================================================================
# 4. Trajectories: the Innovation Maturity Matrix                     [lecture "Patent intelligence", WIPO 2024]
# =====================================================================================================
MATURITY_QUADRANTS = {(True, True): "current hot topic", (False, True): "emerging interest",
                      (True, False): "mature", (False, False): "modest development"}


def recency(counts_by_year, years):
    """[OURS, from the lecture "Patent intelligence": WIPO (2024), Appendix A.4] R = sum_i(w_i * i) / (n * sum_i w_i), with
    i = 1 for the first year of `years` and n the number of years; w_i = families of year i. R is the mean position of the
    filings in the window, divided by n: higher = more of the filings are recent."""
    first, last = years
    n = last - first + 1
    w = pd.Series(counts_by_year, dtype=float).reindex(range(first, last + 1), fill_value=0)
    i = np.arange(1, n + 1)
    return float((w.values * i).sum() / (n * w.sum())) if w.sum() > 0 else np.nan


def maturity_matrix(family_cpc, family_year, years, min_families, level="main group"):
    """[OURS, WIPO (2024) Innovation Maturity Matrix applied to the subfields of the sector] For each CPC main group:
    families in `years` (innovation intensity) and relative recency = R of the group / R of all the sector's families
    (1 = as recent as the sector). Quadrants: intensity above the median of the groups shown, recency above 1.
    Groups with fewer than `min_families` families in the window are left out (their recency is noise)."""
    in_window = family_year[family_year.between(*years)]
    df = family_cpc[["unit_id", "cpc"]].copy()
    if level == "main group":
        df = df[~df["cpc"].map(is_tagging_or_indexing)]
        df["subfield"] = df["cpc"].map(main_group)
    else:
        df["subfield"] = df["cpc"].str[:4]
    df = df[df["unit_id"].isin(in_window.index)].drop_duplicates(["unit_id", "subfield"])
    df["year"] = df["unit_id"].map(in_window)
    r_sector = recency(in_window.value_counts(), years)
    per_year = df.groupby(["subfield", "year"]).size()
    out = pd.DataFrame({"families": df.groupby("subfield")["unit_id"].nunique()})
    out = out[out["families"] >= min_families]
    out["recency R"] = [recency(per_year.loc[g], years) for g in out.index]
    out["relative recency"] = out["recency R"] / r_sector
    many = out["families"] > out["families"].median()
    recent = out["relative recency"] > 1
    out["quadrant"] = [MATURITY_QUADRANTS[(m, r)] for m, r in zip(many, recent)]
    return out.sort_values("relative recency", ascending=False), r_sector
