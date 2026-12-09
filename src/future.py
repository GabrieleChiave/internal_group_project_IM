"""
Team 39 · Underwater drones · Step 4 · future score: the ingredients, the target and the checks of notebook 50 as
functions.

Notebook 50 computes everything inline on global variables (`feat`, `cpc`, `members`...). Here the same code takes
them as arguments, so that the notebook stays short and every step can be tested. The formulas are the course's
unless a comment says otherwise.

Data used by the functions
    feat      one row per family (index docdb_family_id): priority_year and the ingredients
    tech      one row per (family, CPC code) without indexing and tagging codes: docdb_family_id, group, subclass, section

How to read the comments
    [COURSE nb §x]           code taken from the course notebook nb, section x (identical unless stated)
    [COURSE nb §x, adapted]  course code with a change, explained in the comment
    [OURS]                   code written by us: the comment says why
"""
from itertools import combinations

import numpy as np
import pandas as pd


# =====================================================================================================
# 1. Ingredients                                                                           [COURSE 50 §4]
# =====================================================================================================
def technology_codes(family_cpc):
    """[COURSE 50 §2.1 and §4.5, adapted]: main group, subclass and section of each CPC code of the families, without
    the indexing codes (main group numbered 2000 and above, 50 §4.5) and [OURS] without the Y tagging codes, which
    are not a technology (Y02A...: climate-change adaptation)."""
    t = family_cpc.rename(columns={"unit_id": "docdb_family_id"})[["docdb_family_id", "cpc"]].copy()
    t["group"] = t.cpc.str.split("/").str[0]
    t["subclass"] = t.cpc.str[:4]
    t["section"] = t.cpc.str[0]
    number = pd.to_numeric(t.group.str[4:], errors="coerce")
    return t[(number < 2000) & (t.section != "Y")].drop_duplicates(["docdb_family_id", "group"])


def family_at_publication(members):
    """[COURSE 50 §4.2] identical: offices where the family is filed by its first publication (WO excluded) and
    whether it has a PCT request by then. Returns (family_size_pub, pct_pub, first publication year)."""
    m = members.drop_duplicates("appln_id").copy()
    for col in ["appln_filing_date", "earliest_publn_date"]:
        m[col] = pd.to_datetime(m[col], errors="coerce")       # 9999-12-31 (not published) -> missing
    m["t0_date"] = m.docdb_family_id.map(m.groupby("docdb_family_id").earliest_publn_date.min())
    at_t0 = m[m.appln_filing_date <= m.t0_date]
    size = at_t0[at_t0.appln_auth != "WO"].groupby("docdb_family_id").appln_auth.nunique()
    pct = at_t0.appln_auth.eq("WO").groupby(at_t0.docdb_family_id).any().astype(int)
    published = m.groupby("docdb_family_id").earliest_publn_date.min().dt.year
    return size, pct, published


def backward_citations(cit_made, pubs):
    """[COURSE 50 §4.3] identical rules: citations that exist at publication (examination EXA and opposition OPP
    dropped); counts of distinct cited patents and non-patent documents per family. Returns (bw_pat rows, counts)."""
    bw = cit_made[~cit_made.citn_origin.astype(str).str.strip().isin(["EXA", "OPP"])].copy()
    bw["docdb_family_id"] = bw.pat_publn_id.map(pubs.drop_duplicates("pat_publn_id").set_index("pat_publn_id").docdb_family_id)
    bw_pat = bw[bw.cited_pat_publn_id > 0]
    bw_npl = bw[bw.cited_npl_publn_id.astype(str).str.strip() != "0"]
    counts = pd.DataFrame({"backward_pat": bw_pat.groupby("docdb_family_id").cited_pat_publn_id.nunique(),
                           "backward_npl": bw_npl.groupby("docdb_family_id").cited_npl_publn_id.nunique()})
    return bw_pat, counts


def originality(bw_pat, cited_cpc):
    """[COURSE 50 §4.4] identical: 1 - sum of squared shares of the subclasses of the cited patents (each cited patent
    counts once, split over its subclasses); missing with fewer than 2 cited patents."""
    c = cited_cpc.copy()
    c["subclass"] = c.cpc.str[:4]
    c = c[["cited_pat_publn_id", "subclass"]].drop_duplicates()
    c["weight"] = 1 / c.groupby("cited_pat_publn_id").subclass.transform("size")
    links = bw_pat[["docdb_family_id", "cited_pat_publn_id"]].drop_duplicates().merge(c, on="cited_pat_publn_id")
    n_cited = links.groupby("docdb_family_id").cited_pat_publn_id.nunique()
    s = links.groupby(["docdb_family_id", "subclass"]).weight.sum() / n_cited
    return (1 - (s ** 2).groupby(level=0).sum()).where(n_cited >= 2)


def recombination(tech, priority_year):
    """[COURSE 50 §4.5] identical: pairs of main groups in each family, first year of each pair in the sector;
    new_pair = a pair first seen in the family's own priority year; new_pair_far = such a pair across CPC sections.
    Returns (pairs table, new_pair, new_pair_far) with new_pair* indexed by family."""
    fam_groups = (tech.groupby("docdb_family_id")[["group", "section"]]
                  .apply(lambda g: list(zip(g.group, g.section))))
    pairs = pd.DataFrame([(f, a[0], b[0], a[1] != b[1]) for f, gs in fam_groups.items()
                          for a, b in combinations(sorted(gs), 2)], columns=["docdb_family_id", "a", "b", "far"])
    pairs["year"] = pairs.docdb_family_id.map(priority_year)
    pairs["first_year"] = pairs.groupby(["a", "b"]).year.transform("min")
    new = pairs[pairs.year == pairs.first_year]
    idx = priority_year.index
    return (pairs, pd.Series(idx.isin(new.docdb_family_id).astype(int), index=idx),
            pd.Series(idx.isin(new[new.far].docdb_family_id).astype(int), index=idx))


# =====================================================================================================
# 2. Target                                                                              [COURSE 50 §6.3]
# =====================================================================================================
def target(fcit, priority_year, h, last_year, top_share):
    """[COURSE 50 §6.3] identical: fwd_t1 = distinct citing families within h years of the priority year (missing if
    the window is not in the data); y = 1 if strictly above the (1 - top_share) quantile of its priority year and > 0."""
    lag = fcit.citing_year - fcit.cited_family.map(priority_year)
    fwd = fcit[lag.between(0, h)].groupby("cited_family").citing_family.nunique()
    complete = priority_year + h <= last_year
    fwd_t1 = fwd.reindex(priority_year.index).fillna(0).where(complete)
    threshold = fwd_t1.groupby(priority_year).transform(lambda s: s.quantile(1 - top_share))
    y = ((fwd_t1 > threshold) & (fwd_t1 > 0)).astype(float).where(complete)
    return fwd_t1, y, threshold


# =====================================================================================================
# 3. Rule-based score and its checks                                               [COURSE 50 §5, §6.6]
# =====================================================================================================
def ratio_to_mean(table, weights):
    """[COURSE 50 §5.2 combine_mean] identical: each indicator / its mean, weighted mean, 100 = average row."""
    w = pd.Series(weights, dtype=float)
    w = w / w.sum()
    t = table[w.index]
    return 100 * (t / t.mean()).fillna(0).mul(w).sum(axis=1)


def family_rule_score(feat, weights, reference):
    """[OURS] the recipe of 50 §5.2 applied family by family (the course applies it to firms only): each ingredient
    divided by its mean over the `reference` families (the families of the same period), weighted mean; originality
    missing (< 2 cited patents) counts as 0, as in the models of 50 §6.4. Used to test the recipe against the target."""
    w = pd.Series(weights, dtype=float)
    w = w / w.sum()
    t = feat[w.index].fillna(0)
    return 100 * (t / t.loc[reference].mean()).mul(w).sum(axis=1)


def ranking_quality(y, scores, seed=0):
    """[COURSE 50 §6.6] identical metrics: average precision, ROC AUC and lift (AP / base rate) of each ranking;
    ties broken at random, as in the course baselines."""
    from sklearn.metrics import average_precision_score, roc_auc_score
    rng = np.random.default_rng(seed)
    out = {}
    for name, s in scores.items():
        s = pd.Series(s, index=y.index).fillna(0).values + rng.uniform(0, 1e-6, len(y))
        out[name] = {"average precision": average_precision_score(y, s), "ROC AUC": roc_auc_score(y, s)}
    table = pd.DataFrame(out).T
    table.loc["random ranking"] = [y.mean(), 0.5]
    table["lift (AP / base rate)"] = table["average precision"] / y.mean()
    return table.sort_values("average precision", ascending=False)


def precision_at_k(y, score, ks=(50, 100, 200)):
    """[COURSE 50 §6.6 "the short list"]: of the k families ranked highest, the share that is highly cited."""
    order = pd.Series(score, index=y.index).sort_values(ascending=False).index
    return pd.Series({f"precision@{k}": y.loc[order[:k]].mean() for k in ks})


# =====================================================================================================
# 4. From families to firms                                                               [COURSE 50 §7]
# =====================================================================================================
def firm_aggregates(score, fam_firm, top, top_decile_of):
    """[COURSE 50 §7] identical aggregations of a family score over the families of each firm: count, mean, sum,
    share in the top decile of `top_decile_of`, max, mean of the top three. Firms without families get 0."""
    scored = score.rename("s").reset_index().rename(columns={"index": "docdb_family_id"}).merge(fam_firm, on="docdb_family_id")
    cut = top_decile_of.quantile(0.90)
    g = scored.groupby("firm").s
    agg = pd.DataFrame({"families": g.size(), "mean": g.mean(), "sum": g.sum(),
                        "top_decile": g.apply(lambda s: (s >= cut).mean()), "max": g.max(),
                        "top3": g.apply(lambda s: s.nlargest(3).mean())})
    return agg.reindex(top).fillna(0)
