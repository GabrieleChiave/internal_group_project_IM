"""
Team 39 · Underwater drones · Step 0 · cleaning (the "02_clean.py" of the kick-off structure:
"families, applicants, dates").

Kick-off, Step 0 "Clean":
    - unit of analysis: the DOCDB family, so each invention is counted once;
    - time: earliest priority year;
    - truncation: the last ~3 years are incomplete because of the 18-month publication lag: flag them,
      do not read them as a decline;
    - applicants: harmonised in Step 2 (notebook 11 §2), where they are downloaded and used.

The rules are those of notebook 02 (`family_scope`, §6.1), applied here in pandas to the applications found
by the query; notebook 02 applies them in the database to the complete families.

How to read the comments: [COURSE nb §x] identical, [COURSE nb §x, adapted] changed as explained, [OURS] ours.
"""
import numpy as np
import pandas as pd

BLOCK_NAMES = ("keywords", "context_keywords", "ipc", "cpc")
FLAG_COLUMNS = [f"by_{name}" for name in BLOCK_NAMES]
SOURCES = ["classes and keywords", "classes only", "keywords only"]


# =====================================================================================================
# Which block found each patent [OURS]
# =====================================================================================================
def source_label(df):
    """[OURS] how a patent (or a family) was found: by the classes, by the keywords, or by both.
    `df` has the boolean columns by_keywords, by_context_keywords, by_ipc, by_cpc."""
    by_classes = df["by_ipc"] | df["by_cpc"]
    by_words = df["by_keywords"] | df["by_context_keywords"]
    return np.select([by_classes & by_words, by_classes, by_words], SOURCES, default="?")


def add_block_flags(applications, block_ids):
    """[OURS] one boolean column per block (by_keywords, ...) and the column `source`.
    `block_ids` is a dict {block name: set of appln_id}. Used for the diagnostics and for the precision
    of each block in the validation."""
    out = applications.copy()
    for name, ids in block_ids.items():
        out[f"by_{name}"] = out["appln_id"].isin(ids)
    out["source"] = source_label(out)
    return out


# =====================================================================================================
# From applications to families
# =====================================================================================================
def families_from_applications(applications, cfg):
    """[COURSE 02 §6.1 family_scope, adapted]: the same rules, applied in pandas to the applications of the query.
        - ipr_type == IPR_TYPE                         (family_scope: .filter(ipr_type == IPR_TYPE))
        - one row per DOCDB family                     (family_scope: .group_by(docdb_family_id))
        - year = min of FAMILY_TIME_COLUMN             (COURSE 02 §3: earliest priority year)
        - year between YEAR_MIN and YEAR_MAX           (family_scope: .having(year.between(...)))
    [OURS] a family is found by a block if any of its applications is; offices and title kept for reading."""
    year_min, year_max = cfg["years"]
    patents = applications[applications["ipr_type"] == cfg["ipr_type"]]
    families = (
        patents.groupby("docdb_family_id")
        .agg(
            year=(cfg["family_time_column"], "min"),
            n_applications=("appln_id", "nunique"),                      # [COURSE 02 §2.2] applications of one family
            offices=("appln_auth", lambda s: " ".join(sorted(set(s)))),
            title=("appln_title", "first"),
            **{c: (c, "max") for c in FLAG_COLUMNS},
        )
        .reset_index()
    )
    families["source"] = source_label(families)
    return families[families["year"].between(year_min, year_max)].reset_index(drop=True)


# =====================================================================================================
# Truncation
# =====================================================================================================
def last_complete_year(cfg):
    """[COURSE 02 §1] identical rule: LAST_COMPLETE_YEAR = YEAR_MAX - TRUNCATED_YEARS[FAMILY_TIME_COLUMN]."""
    return cfg["years"][1] - cfg["truncated_years"][cfg["family_time_column"]]


def shade_truncated(ax, cfg):
    """[COURSE 02 §6.3, adapted: the years come from the configuration instead of globals]
    Shade the incomplete (truncated) years on a time axis."""
    ax.axvspan(last_complete_year(cfg) + 0.5, cfg["years"][1] + 0.5, color="grey", alpha=0.15, lw=0,
               label="incomplete years")


def families_per_year(families, cfg):
    """[COURSE 02 §7 "Volume", adapted]: families per year, split by how they were found ([OURS]).
    [OURS] years with no family are set to 0, otherwise a stacked area plot would interpolate across them."""
    year_min, year_max = cfg["years"]
    return (
        families.groupby(["year", "source"]).size().unstack(fill_value=0)
        .reindex(columns=SOURCES, fill_value=0)
        .reindex(range(year_min, year_max + 1), fill_value=0)
    )
