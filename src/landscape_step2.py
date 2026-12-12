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


def consolidated_names(psn_names, method, table=None):
    """[COURSE 11 §2.3, adapted: the method is a parameter instead of the global NAME_METHOD]
    Dictionary {PATSTAT name: consolidated name}. [OURS] table: {PATSTAT name: applicant} made by `harmonise` (3.2) and
    saved by notebook 02 in outputs/tables/step2_applicant_names.csv; a name missing from it keeps its cleaned name."""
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
    table = table or {}
    return {n: table.get(n, c) for n, c in out.items()}                             # [OURS]


# -----------------------------------------------------------------------------------------------------
# [OURS] 1b. Harmonisation without hand-written spelling rules (3.1-3.3)
# 11 §2.4 asks for a method that puts the names of one organisation together and keeps different organisations
# apart, measured on a gold standard. Ours has three parts, in this order:
#   1. ownership: a name that contains the name of a firm owned by another one (WASS -> Fincantieri) goes to the owner.
#      Who owns whom cannot be read from the names: these are facts, each with its source (config/step2_owners.csv);
#   2. brand key: the first word of the cleaned name, plus the next words while the word is GENERIC. A word is generic
#      if (a) it starts many names in all of PATSTAT (SHANGHAI, CHINA, UNIVERSITY), or (b) it appears inside many names
#      of the sector, i.e. it describes rather than names (OCEAN, MARINE, UNDERWATER), or (c) it is a Chinese city
#      (GeoNames: Chinese applicants put the city first), or (d) it is a word of the language, not of a firm
#      (LANGUAGE_WORDS: OF, AND, UNIVERSIDAD, NORTH...). SONY PICTURES and SONY EUROPE share the key SONY;
#      HARBIN ENGINEERING UNIVERSITY and HARBIN INSTITUTE OF TECHNOLOGY do not;
#   3. containment: a name that contains the whole name of another applicant (QINGDAO INNOVATION DEVELOPMENT CENTER
#      OF HARBIN ENGINEERING UNIVERSITY) joins it, unless the next word is OF / AND / FOR (TIANJIN UNIVERSITY OF
#      TECHNOLOGY is not TIANJIN UNIVERSITY).
# Persons (psn_sector INDIVIDUAL) keep their cleaned name. The two thresholds of (a) and (b) are chosen on two
# hand-made references (3.1).
# -----------------------------------------------------------------------------------------------------
# (d) words of the language: function words, and "university" / "institute" in other languages and the points of the
# compass, which start the names of many different organisations (UNIVERSIDAD DE HUELVA, SOUTHWEST UNIVERSITY)
LANGUAGE_WORDS = {
    "OF", "AND", "FOR", "THE", "IN", "AT", "ON", "DE", "DES", "DU", "LA", "LE", "DI", "DEL", "DELLA", "VON", "DER",
    "Y", "E", "ET",
    "UNIVERSIDAD", "UNIVERSIDADE", "UNIVERSITAT", "UNIVERSITE", "UNIVERSITA", "UNIVERSITEIT", "ECOLE", "INSTITUT",
    "INSTITUTO", "ISTITUTO",
    "NORTH", "SOUTH", "EAST", "WEST", "NORTHEAST", "NORTHWEST", "SOUTHEAST", "SOUTHWEST", "CENTRAL",
}
STOP_AFTER = {"OF", "AND", "FOR"}


def clean_name(name):
    """[OURS] method B of 11 §2.2 (cleanco), with the fallback of consolidated_names for names cleaned to "". The name
    is first put in Unicode NFKC form, so that full-width letters (ＤＥＥＰＦＡＲ, common in CN, JP and KR records) become
    ordinary letters (DEEPFAR) and are not deleted by the cleaning."""
    import unicodedata
    name = unicodedata.normalize("NFKC", str(name))
    c = clean_with_cleanco(name)
    return c if c else name.strip().upper()


def generic_words(first_word_counts, min_names, inner_counts=None, min_inner=None, places=(), language=LANGUAGE_WORDS):
    """[OURS] the generic words (section 1b, part 2): (a) words that start at least `min_names` PATSTAT names
    (first_word_counts: Series word -> names); (b) words that appear, not as first word, in at least `min_inner` names
    of the sector (inner_counts: Series word -> names); (c) `places`; (d) `language`."""
    out = set(first_word_counts.index[first_word_counts >= min_names]) | set(places) | set(language)
    if inner_counts is not None and min_inner is not None:
        out |= set(inner_counts.index[inner_counts >= min_inner])
    return out


def inner_word_counts(clean_names):
    "[OURS] for each word, in how many of the (cleaned) names it appears in a position other than the first."
    from collections import Counter
    return pd.Series(Counter(w for c in set(clean_names) for w in set(c.split()[1:])), dtype=int)


def chinese_cities():
    """[OURS] the first word of the names of the Chinese cities of GeoNames (cities over 15,000 inhabitants, package
    geonamescache): HARBIN, YICHANG, GUILIN, ZHOUSHAN..."""
    import geonamescache                 # installed by the notebook (%pip), like cleanco
    cities = geonamescache.GeonamesCache().get_cities().values()
    return {clean_with_dictionary(c["name"]).split()[0] for c in cities
            if c["countrycode"] == "CN" and clean_with_dictionary(c["name"])}


def brand_key(clean, generic, max_words=10):
    """[OURS] the first word, plus the next ones while the word is generic (at most max_words words).
    'SONY PICTURES ENTERTAINMENT' -> 'SONY'; 'HARBIN ENGINEERING UNIVERSITY' -> 'HARBIN ENGINEERING' if HARBIN is generic."""
    words = clean.split()
    key = []
    for w in words[:max_words]:
        key.append(w)
        if w not in generic:
            break
    return " ".join(key) if key else clean


def load_owners(path):
    """[OURS] config/step2_owners.csv: phrase, match (word | start), unless, owner, country, relation, source; one row
    per name. country: only where the owner's country differs from the one PATSTAT gives most often (owner_countries)."""
    try:
        df = pd.read_csv(path, keep_default_na=False)
    except FileNotFoundError:
        return []
    return df.to_dict("records")


def owner_countries(path):
    """[OURS] {owner: country} from the rows of config/step2_owners.csv with a country. Used by prepare_applicants for
    groups whose families with a country in PATSTAT are mostly those of a foreign subsidiary (CRRC: the Chinese records
    often lack the country, those of its UK company SMD have it)."""
    o = pd.DataFrame(load_owners(path))
    if o.empty or "country" not in o:
        return {}
    o = o[o["country"] != ""]
    return dict(zip(o["owner"], o["country"]))


def owner_of(clean, owners):
    """[OURS] the owner of the first row of `owners` whose phrase is in the cleaned name, as whole words (match "word")
    or at the start (match "start"), unless the name contains the words of `unless`; None if no row matches."""
    padded = f" {clean} "
    for o in owners:
        if o.get("unless") and f" {o['unless']} " in padded:
            continue
        phrase = o["phrase"]
        hit = (clean == phrase or clean.startswith(phrase + " ")) if o.get("match") == "start" else f" {phrase} " in padded
        if hit:
            return o["owner"]
    return None


def contained_name(clean, others):
    """[OURS] the longest name of `others` (2 words or more, different from `clean`) contained in `clean` as whole words
    and not followed by OF / AND / FOR; None if there is none."""
    words = clean.split()
    best = None
    for i in range(len(words)):
        for j in range(len(words), i + 1, -1):           # longest first; at least 2 words
            if j - i < 2 or j - i == len(words):
                continue
            if j < len(words) and words[j] in STOP_AFTER:
                continue
            cand = " ".join(words[i:j])
            if cand in others and (best is None or len(cand.split()) > len(best.split())):
                best = cand
                break
    return best


def harmonise(psn_names, generic, owners=(), max_words=10, contain=True, weights=None, individuals=()):
    """[OURS] one applicant for every PATSTAT name (parts 1-3 above). weights: {PATSTAT name: families}, used only to
    name each group: the cleaned name with most families (then the shortest, then alphabetical). individuals: the
    PATSTAT names of persons (psn_sector INDIVIDUAL): they keep their cleaned name, because a surname is not a brand
    (WANG WEI and WANG LEI are two people).
    Returns a DataFrame psn_name, cleaned, owner, key, contains, applicant."""
    names = pd.Series(sorted(set(psn_names)), dtype=object)
    df = pd.DataFrame({"psn_name": names, "cleaned": names.map(clean_name)})
    df["owner"] = df["cleaned"].map(lambda c: owner_of(c, owners))
    df["key"] = df["cleaned"].map(lambda c: brand_key(c, generic, max_words))
    person = df["psn_name"].isin(set(individuals))
    df.loc[person, "key"] = df.loc[person, "cleaned"]

    free = sorted(set(df.loc[df["owner"].isna(), "cleaned"]))
    df["root"] = df["key"].where(df["owner"].isna())       # the names without owner are grouped by key

    # the name of each group
    w = df["psn_name"].map(weights).fillna(1) if weights is not None else pd.Series(1, index=df.index)
    sizes = df.assign(w=w).groupby(["root", "cleaned"])["w"].sum().reset_index()
    sizes["len"] = sizes["cleaned"].str.len()
    label = (sizes.sort_values(["root", "w", "len", "cleaned"], ascending=[True, False, True, True])
                  .drop_duplicates("root").set_index("root")["cleaned"])
    df["applicant"] = df["owner"]
    free_rows = df["owner"].isna()
    df.loc[free_rows, "applicant"] = df.loc[free_rows, "root"].map(label)

    # containment: the name alone (not its key group) moves to the applicant of the name it contains
    df["contains"] = None
    if contain:
        app_of = df.drop_duplicates("cleaned").set_index("cleaned")["applicant"]
        multi = {c for c in df["cleaned"] if len(c.split()) >= 2}
        persons = set(df.loc[person, "cleaned"])
        inside = {c: contained_name(c, multi - persons) for c in free if c not in persons}
        inside = {c: b for c, b in inside.items() if b is not None}
        df["contains"] = df["cleaned"].map(inside)
        # [OURS] followed to the end: the contained name may itself have moved (A contains B, B contains C)
        def final(c, seen=()):
            b = inside.get(c)
            return app_of[c] if b is None or b in seen else final(b, seen + (c,))
        moved = free_rows & df["contains"].notna()
        df.loc[moved, "applicant"] = df.loc[moved, "cleaned"].map(final)
        # a group whose own name moved follows it (the group TKMS is named TKMS ATLAS ELEKTRONIK, which moves)
        follow = free_rows & ~moved & df["applicant"].isin(inside)
        df.loc[follow, "applicant"] = df.loc[follow, "applicant"].map(final)
    return df.drop(columns="root")


def naming_table(path):
    "[OURS] {PATSTAT name: applicant} from the table saved by notebook 02 (outputs/tables/step2_applicant_names.csv)."
    df = pd.read_csv(path, keep_default_na=False)
    return dict(zip(df["psn_name"], df["applicant"]))


NON_NATIONAL_OFFICES = {"WO", "EP", "EA", "AP", "OA", "GC"}      # PCT and regional offices: no country of the owner


def prepare_applicants(raw, method, table=None, country_fallback=True, countries=None):
    """[COURSE 11 §2.3 prepare_applicants, adapted: naming as parameters; one type per applicant]
    From (unit_id, year, person) rows to one row per (unit_id, applicant) with type and country.
    [OURS] country_fallback: an applicant that has no country on any of its families (frequent at CN, JP, KR: 10 §7.2)
    gets the national office where it filed, if it filed at one national office only; `ctry_source` says which.
    [OURS] countries: {applicant: country} from the ownership facts (owner_countries), used before PATSTAT."""
    df = raw.copy()

    # 1. the consolidated name of each applicant
    df["applicant"] = df["psn_name"].map(consolidated_names(df["psn_name"], method, table))

    # 2. the type of applicant
    df["type"] = df["psn_sector"].map(applicant_type)
    # [OURS] one type per applicant: the most frequent known type among its PATSTAT names. After 3.2, one applicant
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
    if countries:                                         # [OURS] the country of the owner, from its source
        fact = df["applicant"].isin(set(countries))
        df.loc[fact, "ctry"] = df.loc[fact, "applicant"].map(countries)
        df.loc[fact, "ctry_source"] = "ownership fact"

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


def first_patent_ever(raw, first_patents, method, table=None):
    """[COURSE 11 §5.0 cell after the queries, adapted: naming as parameters]
    First patent ever of each consolidated applicant: the earliest among the PATSTAT names it groups."""
    psn = raw[["psn_id", "psn_name"]].drop_duplicates().merge(first_patents, on="psn_id")
    psn["applicant"] = psn["psn_name"].map(consolidated_names(psn["psn_name"], method, table))
    return psn.groupby("applicant")["first_patent_year"].min()


def name_mapping(names_table, raw):
    """[OURS] every PATSTAT name whose applicant differs from its cleaned name, with the part of 3.2 that moved it
    (ownership, brand key or containment) and its families: the table to read all the merges by hand."""
    fams = raw.groupby("psn_name")["unit_id"].nunique()
    out = names_table[names_table["applicant"] != names_table["cleaned"]].copy()
    out["by"] = np.where(out["owner"].notna() & (out["owner"] != ""), "ownership", "brand key or containment")
    out["families"] = out["psn_name"].map(fams).fillna(0).astype(int)
    return out.sort_values(["applicant", "families"], ascending=[True, False]).reset_index(drop=True)


def merged_pairs(names_table):
    """[OURS] every pair of different cleaned names that the method puts in the same applicant, leaving out the names
    moved by an ownership fact (they are checked by their source): the population of the precision sample (3.3)."""
    from itertools import combinations
    t = names_table[names_table["owner"].isna() | (names_table["owner"] == "")].drop_duplicates("cleaned")
    rows = [(app, a, b) for app, g in t.groupby("applicant") for a, b in combinations(sorted(g["cleaned"]), 2)]
    return pd.DataFrame(rows, columns=["applicant", "name_a", "name_b"])


def sample_pairs(pairs, n, seed=42):
    """[OURS] a random sample of n pairs that is stable: each pair gets a pseudo-random number from its own two names
    (md5 of seed|name_a|name_b) and the n smallest are taken. A pair that comes or goes elsewhere in the population
    does not reshuffle the sample, so the labels written by hand stay valid when the data change a little."""
    import hashlib
    key = (str(seed) + "|" + pairs["name_a"] + "|" + pairs["name_b"]).map(lambda x: hashlib.md5(x.encode()).hexdigest())
    return pairs.assign(_k=key).sort_values("_k").head(n).drop(columns="_k").reset_index(drop=True)


def precision_from_labels(sample, labels):
    """[OURS] share of the sampled pairs labelled 1 (same organisation), with a 95% Wilson interval; pairs without a
    label are counted apart. labels: DataFrame name_a, name_b, label (1 same organisation, 0 different)."""
    labels = labels.reindex(columns=["name_a", "name_b", "label", "note"])
    lab = sample.merge(labels.drop_duplicates(["name_a", "name_b"]), on=["name_a", "name_b"], how="left")
    done = pd.to_numeric(lab["label"], errors="coerce").dropna()
    n, k = len(done), done.sum()
    if n == 0:
        return {"labelled": 0, "to label": len(lab), "precision": np.nan, "95% low": np.nan, "95% high": np.nan}, lab
    p, z = k / n, 1.96
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return {"labelled": n, "to label": len(lab) - n, "precision": p, "95% low": centre - half, "95% high": centre + half}, lab


def cofiling_candidates(links, min_shared=3, top=40):
    """[OURS] candidate ownership links that no name can show: pairs of applicants that file many families TOGETHER.
    share = shared families / families of the smaller applicant (a subsidiary that files with its parent has a high
    share). A candidate is not a proof (universities and firms co-file in research partnerships): each one is
    confirmed with a public source before it goes into config/step2_owners.csv. Persons (type individual) are left out."""
    if "type" in links:                                  # an inventor filing with their employer is not an owner
        links = links[links["type"] != "individual"]
    fams = links.groupby("applicant")["unit_id"].nunique()
    pairs = links[["unit_id", "applicant"]].drop_duplicates()
    pairs = pairs[pairs["applicant"].isin(fams[fams >= min_shared].index)]
    m = pairs.merge(pairs, on="unit_id")
    m = m[m["applicant_x"] < m["applicant_y"]]
    shared = m.groupby(["applicant_x", "applicant_y"])["unit_id"].nunique().rename("shared families").reset_index()
    shared = shared[shared["shared families"] >= min_shared]
    shared["families (first)"] = shared["applicant_x"].map(fams)
    shared["families (second)"] = shared["applicant_y"].map(fams)
    shared["share of the smaller"] = shared["shared families"] / shared[["families (first)", "families (second)"]].min(axis=1)
    out = shared.rename(columns={"applicant_x": "first", "applicant_y": "second"})
    return out.sort_values(["share of the smaller", "shared families"], ascending=False).head(top).reset_index(drop=True)


def name_disagreements(names_table, reference, raw, top=40):
    """[OURS] the largest merges on which the algorithm and a reference grouping disagree: pairs of cleaned names put
    together by one and kept apart by the other, by families. reference: {PATSTAT name: group}."""
    fams = raw.groupby("psn_name")["unit_id"].nunique()
    t = names_table.assign(ref=names_table["psn_name"].map(reference).fillna(names_table["cleaned"]),
                           families=names_table["psn_name"].map(fams).fillna(0))
    rows = []
    by_app = t.groupby("applicant")["ref"].nunique()
    by_ref = t.groupby("ref")["applicant"].nunique()
    for app in by_app[by_app > 1].index:                  # the algorithm merges what the reference keeps apart
        g = t[t["applicant"] == app].groupby("ref")["families"].sum().sort_values(ascending=False)
        rows.append({"kind": "merged by the algorithm only", "group": app, "families": int(g.sum()),
                     "the other side": "; ".join(f"{k} ({int(v)})" for k, v in g.head(6).items())})
    for ref in by_ref[by_ref > 1].index:                  # the reference merges what the algorithm keeps apart
        g = t[t["ref"] == ref].groupby("applicant")["families"].sum().sort_values(ascending=False)
        rows.append({"kind": "merged by the reference only", "group": ref, "families": int(g.sum()),
                     "the other side": "; ".join(f"{k} ({int(v)})" for k, v in g.head(6).items())})
    out = pd.DataFrame(rows, columns=["kind", "group", "families", "the other side"])
    return out.sort_values("families", ascending=False).head(top).reset_index(drop=True)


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
