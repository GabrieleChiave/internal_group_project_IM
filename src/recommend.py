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
