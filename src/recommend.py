"""Step 6 · Strategic analysis: the core competences of the candidates and their fit with the client.

All [OURS]: the course gives the questions (kick-off, Step 6) but no code. Each function is one measure named in the
kick-off, kept as simple as possible:
- access to many markets: breadth of CPC classes, offices per family (as globalization in notebook 40 §7.1);
- hard to imitate: revealed technological advantage (Patel & Pavitt, 1997), citations received, persistence;
- fit with the client (Teece, 1986): how close and how new the candidate's technologies are to the client's portfolio.
"""
import re

import numpy as np
import pandas as pd

from src.landscape_step2 import is_tagging_or_indexing


def like_to_regex(pattern):
    "SQL LIKE pattern -> regular expression (as in notebook 02, 5.2b)."
    return "^" + re.escape(pattern).replace("%", ".*") + "$"


def technology_codes(family_cpc, level="subclass"):
    """One row per (family, code) at the CPC level asked (subclass B63G or main group B63G8); tagging and indexing
    codes left out (they describe aspects, not technologies: Step 2)."""
    codes = family_cpc[~family_cpc["cpc"].map(is_tagging_or_indexing)].copy()
    codes["code"] = codes["cpc"].str[:4] if level == "subclass" else codes["cpc"].str.split("/").str[0]
    return codes[["unit_id", "code"]].drop_duplicates()


def profile(codes, families):
    "Number of families of a portfolio in each code (a family counts once per code)."
    return codes[codes["unit_id"].isin(families)].groupby("code")["unit_id"].nunique().sort_values(ascending=False)


def rta(firm_profile, n_firm, sector_profile, n_sector):
    """Revealed technological advantage (Patel & Pavitt, 1997), inside the sector: the firm's share of families in a
    code divided by the sector's share. > 1: the firm is specialised in that code compared with the sector."""
    return (firm_profile / n_firm) / (sector_profile.reindex(firm_profile.index) / n_sector)


def cosine(a, b):
    "Cosine similarity of two profiles (0 = no code in common, 1 = the same mix of codes)."
    a, b = a.align(b, fill_value=0)
    den = np.sqrt((a ** 2).sum()) * np.sqrt((b ** 2).sum())
    return float((a * b).sum() / den) if den else 0.0


def new_to_client(firm_profile, client_profile, min_client_families):
    """Share of the firm's family-code pairs in codes where the client has fewer than min_client_families families:
    technologies the client does not have yet (what a partner or a target would add)."""
    known = client_profile[client_profile >= min_client_families].index
    total = firm_profile.sum()
    return float(firm_profile[~firm_profile.index.isin(known)].sum() / total) if total else np.nan


def persistence(years, last_year):
    """Years with at least one family between the firm's first year and last_year, as a share of those years: 1 =
    the firm has filed every year since it entered (a sustained effort, harder to imitate)."""
    years = pd.Series(years).dropna().astype(int)
    years = years[years <= last_year]
    if years.empty:
        return np.nan
    return years.nunique() / (last_year - years.min() + 1)


def citing_firms(fcit, fam_firm, families, firm_names):
    """Distinct other firms of the sector whose families cite the portfolio: how many builds on it (a simple
    centrality in the citation network of the sector)."""
    cites = fcit[fcit["cited_family"].isin(families)]
    citing = fam_firm[fam_firm["docdb_family_id"].isin(cites["citing_family"])]
    return int(citing.loc[~citing["firm"].isin(firm_names), "firm"].nunique())


# --- Step 6 tools of the lecture "Matching the client's needs" (7 Dec 2026): VRIO, AS-IS -> TO-BE, overlap, risks ---

def firms_active_in(codes, fam_firm, family_year, code_list, years, exclude=()):
    """[OURS, VRIO "imitability"] Firms with at least one family in `years` in EACH of the codes of `code_list` (not
    necessarily the same family): how many firms already work on the same technologies, or on the same combination."""
    in_years = family_year[family_year.between(*years)].index
    firms = None
    for code in code_list:
        fams = codes.loc[(codes["code"] == code) & codes["unit_id"].isin(in_years), "unit_id"]
        these = set(fam_firm.loc[fam_firm["docdb_family_id"].isin(fams), "firm"])
        firms = these if firms is None else firms & these
    return sorted((firms or set()) - set(exclude))


def exploration_share(codes, families, family_year, window):
    """[OURS, ambidexterity] Share of the portfolio's families in `window` with at least one code never used in the
    portfolio's earlier families (priority year before the window): exploring new technologies vs exploiting known ones.
    NaN if the portfolio has no family in the window."""
    years = family_year.reindex(pd.Index(families)).dropna()
    recent = years[years.between(*window)].index
    if len(recent) == 0:
        return np.nan
    known = set(codes.loc[codes["unit_id"].isin(years[years < window[0]].index), "code"])
    rc = codes[codes["unit_id"].isin(recent)]
    new = rc.groupby("unit_id")["code"].apply(lambda c: bool(set(c) - known))
    return float(new.reindex(recent, fill_value=False).mean())


def overlap(a, b):
    """[OURS, overlap of Sears & Hoetker (2014), as suggested in the lecture] Share of the codes of `a` where `b` also
    files (0-1). overlap(target, acquirer): the acquirer knows what the target knows; overlap(acquirer, target): the
    target knows what the acquirer knows. NaN if `a` is empty."""
    a, b = set(a), set(b)
    return len(a & b) / len(a) if a else np.nan


OVERLAP_READING = {  # (acquirer knows much of the target's, target knows much of the acquirer's) -> lecture's reading
    (False, False): "low absorptive capacity, high diversity, room for innovation, low conflict (Nvidia-Mellanox)",
    (False, True): "low absorptive capacity, high diversity, opportunity to learn, high conflict (Lenovo-IBM PC)",
    (True, False): "high absorptive capacity, low diversity, opportunity to specialise, low conflict (Cisco-Linksys)",
    (True, True): "high absorptive capacity, low diversity, opportunity to innovate, high conflict (HP-Compaq)",
}


def fto_holders(groups, members, fam_firm, family_year, target_groups, exclude_firms, offices, since):
    """[OURS, freedom-to-operate screen] Families of the sector in `target_groups`, with priority year >= `since` (still
    within a 20-year patent term) and at least one member filed at one of `offices`, not filed by `exclude_firms`.
    Returns (number of such families, families per firm). A screen of who could block a product, not a legal opinion."""
    fams = set(groups.loc[groups["code"].isin(target_groups), "unit_id"])
    fams &= set(family_year[family_year >= since].index)
    fams &= set(members.loc[members["appln_auth"].isin(offices), "docdb_family_id"])
    own = set(fam_firm.loc[fam_firm["firm"].isin(exclude_firms), "docdb_family_id"])
    fams -= own
    holders = (fam_firm[fam_firm["docdb_family_id"].isin(fams)].groupby("firm")["docdb_family_id"].nunique()
               .sort_values(ascending=False, kind="mergesort"))
    return len(fams), holders
