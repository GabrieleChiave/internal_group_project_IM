"""
Team 39 · Underwater drones · Step 0 · extraction (the "01_extract.py" of the kick-off structure:
"SQL queries run on TIP").

The search strategy follows the AI example of the course (notebook 01 §5: AI = Keywords ∪ IPC ∪ CPC):

    UD = (keywords ∪ keywords in context ∪ IPC ∪ CPC) \\ exclusions

All the sector-specific choices are read from config/step0.yaml (kick-off: "Config, not hard-coding").

How to read the comments
    [COURSE nb §x]           code taken from the course notebook nb, section x (identical unless stated)
    [COURSE nb §x, adapted]  course code with a change, explained in the comment
    [OURS]                   code written by us: the comment says why

One change applies to every query builder taken from the course: in the notebooks `db` and the lists of
terms/codes are global variables; in a module they are passed as parameters ([COURSE ..., adapted]).

Usage on TIP (from a notebook in notebooks/):
    from src.extract import load_config, sector_query
    cfg = load_config()
    q = sector_query(db, cfg, TLS201_APPLN.appln_id)
"""
from pathlib import Path

import pandas as pd
import yaml
from sqlalchemy import and_, func, or_

from epo.tipdata.patstat.database.models import (
    TLS201_APPLN,               # applications
    TLS202_APPLN_TITLE,         # titles
    TLS203_APPLN_ABSTR,         # abstracts
    TLS209_APPLN_IPC,           # IPC classification
    TLS224_APPLN_CPC,           # CPC classification
)


# =====================================================================================================
# Configuration
# =====================================================================================================
def project_root():
    """[OURS] the repository folder: the parent of notebooks/ when run from a notebook, else the current folder."""
    here = Path.cwd()
    return here.parent if here.name == "notebooks" else here


def load_config(path=None):
    """[OURS, kick-off "Config, not hard-coding"] the constants of notebook 01 §5.1 and 02 §1, read from
    config/step0.yaml. Lists become tuples, as in the course (AI_KEYWORDS, AI_CPC_CODES are tuples)."""
    path = Path(path) if path else project_root() / "config" / "step0.yaml"
    with open(path, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    for key in ("keywords", "ipc_codes", "cpc_codes", "exclude_cpc_codes"):
        cfg[key] = tuple(cfg[key])
    cfg["context_rules"] = {term: tuple(words) for term, words in cfg["context_rules"].items()}
    return cfg


# =====================================================================================================
# Conditions
# =====================================================================================================
def keyword_condition(terms):
    """[COURSE 01 §5.2] identical.
    OR-condition: any term appears in the title or in the abstract (case-insensitive)."""
    title = func.lower(TLS202_APPLN_TITLE.appln_title)
    abstract = func.lower(TLS203_APPLN_ABSTR.appln_abstract)
    return or_(
        *(title.like(f"%{t.lower()}%") for t in terms),
        *(abstract.like(f"%{t.lower()}%") for t in terms),
    )


def symbol_prefix_condition(symbol_column, codes):
    """[COURSE 01 §5.2] identical.
    OR-condition: the blank-stripped classification symbol starts with one of the codes."""
    symbol = func.replace(symbol_column, " ", "")
    return or_(*(symbol.like(code.replace(" ", "") + "%") for code in codes))


def context_keyword_condition(rules):
    """[OURS] built on keyword_condition: for each rule, the term AND at least one of its context words
    appear in title + abstract (searched together). Used for ambiguous terms (config: context_rules)."""
    text = func.concat(
        " ",                    # [OURS] leading blank: a title starting with "AUV" matches the rule " auv"
        func.coalesce(func.lower(TLS202_APPLN_TITLE.appln_title), ""),
        " ",
        func.coalesce(func.lower(TLS203_APPLN_ABSTR.appln_abstract), ""),
    )
    return or_(*(
        and_(
            text.like(f"%{term.lower()}%"),
            or_(*(text.like(f"%{word.lower()}%") for word in context)),
        )
        for term, context in rules.items()
    ))


# =====================================================================================================
# The four blocks of the query
# =====================================================================================================
# [COURSE 01 §5.2] identical
APPLN_COLUMNS = (
    TLS201_APPLN.appln_id,
    TLS201_APPLN.appln_auth,
    TLS201_APPLN.appln_nr,
    TLS201_APPLN.appln_kind,
    TLS201_APPLN.appln_filing_date,
)


def query_by_keywords(db, terms, *columns):
    """[COURSE 01 §5.2, adapted: db and the terms are parameters]
    Applications whose title or abstract contains one of the keywords."""
    return (
        db.query(*columns)
        .select_from(TLS201_APPLN)
        .outerjoin(TLS202_APPLN_TITLE, TLS201_APPLN.appln_id == TLS202_APPLN_TITLE.appln_id)
        .outerjoin(TLS203_APPLN_ABSTR, TLS201_APPLN.appln_id == TLS203_APPLN_ABSTR.appln_id)
        .filter(keyword_condition(terms))
    )


def query_by_context_keywords(db, rules, *columns):
    """[OURS] same query as query_by_keywords, with the condition in context."""
    return (
        db.query(*columns)
        .select_from(TLS201_APPLN)
        .outerjoin(TLS202_APPLN_TITLE, TLS201_APPLN.appln_id == TLS202_APPLN_TITLE.appln_id)
        .outerjoin(TLS203_APPLN_ABSTR, TLS201_APPLN.appln_id == TLS203_APPLN_ABSTR.appln_id)
        .filter(context_keyword_condition(rules))
    )


def query_by_ipc(db, codes, *columns):
    """[COURSE 01 §5.2, adapted: db and the codes are parameters]
    Applications with at least one IPC symbol in the list."""
    return (
        db.query(*columns)
        .select_from(TLS201_APPLN)
        .join(TLS209_APPLN_IPC, TLS201_APPLN.appln_id == TLS209_APPLN_IPC.appln_id)
        .filter(symbol_prefix_condition(TLS209_APPLN_IPC.ipc_class_symbol, codes))
    )


def query_by_cpc(db, codes, *columns):
    """[COURSE 01 §5.2, adapted: db and the codes are parameters]
    Applications with at least one CPC symbol in the list. Called with three lists: our codes,
    the exclusions, and single candidate codes in the diagnostics (e.g. B63G8/001)."""
    return (
        db.query(*columns)
        .select_from(TLS201_APPLN)
        .join(TLS224_APPLN_CPC, TLS201_APPLN.appln_id == TLS224_APPLN_CPC.appln_id)
        .filter(symbol_prefix_condition(TLS224_APPLN_CPC.cpc_class_symbol, codes))
    )


def appln_id_column():
    """[COURSE 01 §5.6] identical: `appln_id = TLS201_APPLN.appln_id.label("appln_id")`."""
    return TLS201_APPLN.appln_id.label("appln_id")


def blocks(db, cfg):
    """[COURSE 01 §5.3-5.5, adapted]: one query per block, appln_id only (the course downloads the details of
    each block; we need only the ids, to measure what each block contributes and which block found each patent)."""
    appln_id = appln_id_column()
    return {
        "keywords":         query_by_keywords(db, cfg["keywords"], appln_id),
        "context_keywords": query_by_context_keywords(db, cfg["context_rules"], appln_id),
        "ipc":              query_by_ipc(db, cfg["ipc_codes"], appln_id),
        "cpc":              query_by_cpc(db, cfg["cpc_codes"], appln_id),
    }


def excluded_query(db, cfg):
    """[OURS] the applications to exclude (config: exclude_cpc_codes)."""
    return query_by_cpc(db, cfg["exclude_cpc_codes"], appln_id_column())


# =====================================================================================================
# The sector: union of the blocks, minus the exclusions
# =====================================================================================================
SECTOR_COLUMNS = (
    *APPLN_COLUMNS,                          # [COURSE 01 §5.6]
    TLS201_APPLN.docdb_family_id,            # [COURSE 02 §2.2] columns needed for families and dates
    TLS201_APPLN.ipr_type,
    TLS201_APPLN.appln_filing_year,
    TLS201_APPLN.earliest_filing_year,
    TLS201_APPLN.granted,
    TLS202_APPLN_TITLE.appln_title,          # [COURSE 01 §5.6]
)


def sector_query(db, cfg, *columns):
    """[COURSE 01 §5.6, adapted]: "an OR across different tables is a UNION of the sets of appln_ids ... and then
    join the union back to the applications to retrieve their details". Four blocks instead of three, and
    [OURS] the exclusions removed with the NOT IN filter of [COURSE 02 §6.1 _restrict], negated.
    Default columns: SECTOR_COLUMNS (one row per application, with its title)."""
    columns = columns or SECTOR_COLUMNS
    b = blocks(db, cfg)
    ud_ids = b["keywords"].union(b["context_keywords"], b["ipc"], b["cpc"]).subquery()
    excluded = excluded_query(db, cfg).subquery()
    return (
        db.query(*columns)
        .select_from(TLS201_APPLN)
        .join(ud_ids, TLS201_APPLN.appln_id == ud_ids.c.appln_id)
        .outerjoin(TLS202_APPLN_TITLE, TLS201_APPLN.appln_id == TLS202_APPLN_TITLE.appln_id)
        .filter(~TLS201_APPLN.appln_id.in_(excluded.select()))
        .distinct()
    )


def sector_family_ids(db, cfg):
    """[COURSE 02 §2.1 `sector_family_ids`, adapted]: same output as the course function, a query of the
    docdb_family_id of the sector, to be passed to the Step 1 and Step 2 notebooks (`_restrict`)."""
    return sector_query(db, cfg, TLS201_APPLN.docdb_family_id.label("docdb_family_id"))


# =====================================================================================================
# Helpers to download details of a list of applications
# =====================================================================================================
def df_in_chunks(patstat, make_query, ids, chunk=5000):
    """[COURSE 11, cell "first patent ever of each applicant", adapted]: the loop over chunks of 5000 ids,
    written as a reusable function. Runs make_query(list_of_ids) on each chunk and stacks the results."""
    ids = [int(i) for i in ids]
    parts = [patstat.df(make_query(ids[s:s + chunk])) for s in range(0, len(ids), chunk)]
    return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()


def text_query(db, ids):
    """[OURS] title and abstract of a list of applications (outer joins: applications without text are kept)."""
    return (
        db.query(TLS201_APPLN.appln_id, TLS202_APPLN_TITLE.appln_title, TLS203_APPLN_ABSTR.appln_abstract)
        .outerjoin(TLS202_APPLN_TITLE, TLS201_APPLN.appln_id == TLS202_APPLN_TITLE.appln_id)
        .outerjoin(TLS203_APPLN_ABSTR, TLS201_APPLN.appln_id == TLS203_APPLN_ABSTR.appln_id)
        .filter(TLS201_APPLN.appln_id.in_(ids))
    )


def cpc_query(db, ids):
    """[COURSE 01 §5.5, adapted]: the CPC symbols of a list of applications, one row per application-symbol
    pair, blanks removed as in symbol_prefix_condition."""
    return db.query(
        TLS224_APPLN_CPC.appln_id,
        func.replace(TLS224_APPLN_CPC.cpc_class_symbol, " ", "").label("cpc"),
    ).filter(TLS224_APPLN_CPC.appln_id.in_(ids))


def abstract_query(db, family_ids):
    """[OURS] the abstracts (with their language and appln_id) of all the applications of a list of families."""
    return (
        db.query(TLS201_APPLN.docdb_family_id, TLS201_APPLN.appln_id, TLS203_APPLN_ABSTR.appln_abstract,
                 TLS203_APPLN_ABSTR.appln_abstract_lg)
        .join(TLS203_APPLN_ABSTR, TLS201_APPLN.appln_id == TLS203_APPLN_ABSTR.appln_id)
        .filter(TLS201_APPLN.docdb_family_id.in_(family_ids))
    )


def one_abstract_per_family(patstat, db, family_ids, chunk=5000):
    """[OURS] one abstract per family, the English one when it exists (for reading and for Patent SBERT)."""
    abstracts = df_in_chunks(patstat, lambda ids: abstract_query(db, ids), family_ids, chunk)
    if abstracts.empty:
        return pd.DataFrame(columns=["docdb_family_id", "appln_abstract", "appln_abstract_lg"])
    abstracts["is_en"] = abstracts["appln_abstract_lg"].eq("en")
    # [OURS] the English one first, then the lowest appln_id: a fixed choice, whatever the order of the SQL rows
    abstracts = abstracts.sort_values(["docdb_family_id", "appln_id"])
    return (abstracts.sort_values("is_en", ascending=False, kind="mergesort")
                     .drop_duplicates("docdb_family_id")
                     .drop(columns=["is_en", "appln_id"]))
