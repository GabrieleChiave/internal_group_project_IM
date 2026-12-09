"""
Team 39 · Underwater drones · Step 3 · present score: the indicators of notebook 40 as functions.

Notebook 40 computes the indicators inline, on global variables (`families`, `fam_firm`, `TOP`, `fcit`...). Here the
same code takes them as arguments, so that the notebook stays short and the indicators can be tested. The formulas
are the course's unless a comment says otherwise.

Data used by the functions
    families   one row per family of the window: docdb_family_id, priority_year, first_publn_year, cpc4, cohort
    fam_firm   one row per (family, firm) of the window, companies only (40 §3.1: full counting)
    top        the list of scored firms (40 §3.2 TOP)

How to read the comments
    [COURSE nb §x]           code taken from the course notebook nb, section x (identical unless stated)
    [COURSE nb §x, adapted]  course code with a change, explained in the comment
    [OURS]                   code written by us: the comment says why
"""
import numpy as np
import pandas as pd

# 40 §1: colours of the course charts
NAVY, ORANGE, BLUE, GREY, MID, LIGHT = "#002B49", "#EF7B00", "#4F7CA3", "#4A5A6A", "#8A9AAB", "#D9E1E8"
LINES = [NAVY, ORANGE, BLUE, "#7A9A3A", "#A23B72", MID]


# =====================================================================================================
# 0. Families: subclass and cohort
# =====================================================================================================
def family_subclass(family_cpc):
    """[COURSE 40 §2 "cpc4", adapted]: the field of a family = the most frequent CPC subclass among its codes. The course
    reads the EP applications of one CPC group; we read all the codes of the family (Step 2, family_cpc), without the
    Y tagging codes, which are not a field."""
    codes = family_cpc.loc[~family_cpc["cpc"].str.startswith("Y"), ["unit_id", "cpc"]].copy()
    codes["cpc4"] = codes["cpc"].str[:4]
    return codes.groupby("unit_id")["cpc4"].agg(lambda s: s.mode().iat[0])


def cohort_keys(families, min_cohort):
    """[OURS] kick-off, Step 3: normalise within the "same CPC subclass x priority-year cohort". The course uses the
    priority year only, because its sample is one CPC group; our sector spans several subclasses (B63C, B63G, G05D,
    G01S...). A cohort with fewer than min_cohort families, or a family without CPC, falls back to the year alone."""
    key = families["cpc4"].fillna("no CPC") + " " + families["priority_year"].astype(str)
    size = key.map(key.value_counts())
    year_only = "all " + families["priority_year"].astype(str)
    return key.where((size >= min_cohort) & families["cpc4"].notna(), year_only)


# =====================================================================================================
# 1. Per-firm aggregation and charts                                                       [COURSE 40 §3]
# =====================================================================================================
def per_firm(fam_firm, families, column, top, how="mean"):
    """[COURSE 40 §3.2 per_firm] identical, with the tables as arguments: aggregate a column of `families` over the
    families of each scored firm."""
    table = fam_firm.merge(families[["docdb_family_id", column]], on="docdb_family_id")
    return table.groupby("firm")[column].agg(how).reindex(top).rename(column)


def firm_bars(values, top, short, title, xlabel, fmt="{:.2f}", ref=None, ref_label=None, color=NAVY, ax=None):
    """[COURSE 40 §3.2 firm_bars] identical, with TOP and SHORT as arguments; [OURS] returns the figure (to save it)."""
    import matplotlib.pyplot as plt
    v = values.reindex(top)[::-1]
    fig, ax = plt.subplots(figsize=(9, 0.42 * len(v) + 1.2))
    ax.barh([short[f] for f in v.index], v.values, color=color)
    for y, x in enumerate(v.values):
        if pd.notna(x):
            ax.text(x, y, (" " + fmt.format(x)) if x >= 0 else (fmt.format(x) + " "), va="center",
                    ha="left" if x >= 0 else "right", fontsize=9, color=GREY)
    if ref is not None:
        ax.axvline(ref, color=ORANGE, ls="--", lw=1.2)
        ax.text(ref, len(v) - 0.45, f" {ref_label}", color=ORANGE, fontsize=9, va="bottom")
    ax.set_xlabel(xlabel)
    ax.set_title(title)
    plt.tight_layout()
    return fig


# =====================================================================================================
# 2. Volume                                                                                 [COURSE 40 §4]
# =====================================================================================================
def yearly_shares(fam_firm_all, families_all, top):
    """[COURSE 40 §4.2] identical computation: share of the sector's families of each firm, year by year."""
    yearly = (fam_firm_all.merge(families_all[["docdb_family_id", "priority_year"]], on="docdb_family_id")
              .groupby(["priority_year", "firm"]).docdb_family_id.nunique()
              .unstack(fill_value=0))
    total = families_all.groupby("priority_year").docdb_family_id.nunique()
    return yearly.reindex(columns=top, fill_value=0).div(total, axis=0)


def change_of_share(share, window, mid_year):
    """[COURSE 40 §4.2] identical: mean share in the second half of the window minus the first half (pp)."""
    in_window = share.loc[window[0]:window[1]]
    return ((in_window.loc[mid_year + 1:].mean() - in_window.loc[:mid_year].mean()) * 100).rename("volume_change")


# =====================================================================================================
# 3. Influence                                                                              [COURSE 40 §5]
# =====================================================================================================
def forward_citations(fcit, families, w, last_year):
    """[COURSE 40 §5.1 forward_citations] identical, with the tables as arguments: citations received within w years of
    the first publication; missing if the window is not complete in the PATSTAT edition."""
    counts = fcit[fcit.lag.between(0, w)].groupby("cited_family").citing_family.nunique()
    fwd = families.docdb_family_id.map(counts).fillna(0)
    complete = families.first_publn_year + w <= last_year
    return fwd.where(complete)


def normalise_by_cohort(values, cohort):
    """[COURSE 40 §5.1 normalise_by_cohort, adapted: the cohort is an argument (CPC subclass x year, see cohort_keys)]
    Each family's value divided by the mean of the families of its cohort."""
    mean_cohort = values.groupby(cohort).transform("mean")
    return (values / mean_cohort).where(mean_cohort > 0, 0.0).where(values.notna())


def blocking_families(families, xi_counts, cohort, top_share):
    """[COURSE 40 §5.4] identical rule, cohort as argument: a family is blocking if its number of citing families that
    cite it as X or I is in the top `top_share` of its cohort, and at least 1."""
    xi = families.docdb_family_id.map(xi_counts).fillna(0)
    threshold = xi.groupby(cohort).transform(lambda s: s.quantile(1 - top_share))
    return xi, ((xi >= threshold) & (xi > 0)).astype(int)


# =====================================================================================================
# 4. Success and globalization                                                           [COURSE 40 §6-7]
# =====================================================================================================
def national_applications(members):
    """[COURSE 40 §6.2] identical: national applications = no PCT requests (WO), no translations of EP patents (kind T)."""
    return members[(members.appln_auth != "WO") & (members.appln_kind != "T")]


def family_success(national):
    """[COURSE 40 §6.2] identical: for each family, the share of its national applications that are granted."""
    return national.groupby("docdb_family_id").granted.apply(lambda s: (s == "Y").mean())


def offices_per_family(national):
    """[COURSE 40 §7.1] identical: distinct offices of the national applications of each family."""
    return national.groupby("docdb_family_id").appln_auth.nunique()


def quadrilateral(national, quad):
    """[COURSE 40 §7.3] identical: 1 if the family is filed at all the offices in `quad` (CN, EP, JP, US)."""
    return national.groupby("docdb_family_id").appln_auth.apply(lambda offices: set(quad).issubset(set(offices)))


# =====================================================================================================
# 5. From indicators to one ranking                                                         [COURSE 40 §8]
# =====================================================================================================
def combine(table, weights, method, rrf_c):
    """[COURSE 40 §8.5 combine] identical, with the RRF constant as an argument (the course uses the global RRF_C).
    One score per firm, higher = better. 'mean': 100 = average firm. 'rrf': 100 = first on every indicator."""
    w = pd.Series(weights, dtype=float)
    w = w / w.sum()
    t = table[w.index]
    if method == "mean":
        return 100 * (t / t.mean() * w).sum(axis=1)
    if method == "rrf":
        pos = t.rank(ascending=False, method="min")           # 1 = best on each indicator
        return 100 * (w * (rrf_c + 1) / (rrf_c + pos)).sum(axis=1)
    raise ValueError("method must be 'mean' or 'rrf'")


def final_rank(scores):
    """[COURSE 40 §8.5 final_rank] identical: from scores to the ranking, 1 = best firm."""
    return scores.rank(ascending=False, method="min").astype(int)
