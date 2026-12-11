"""
Team 39 · Underwater drones · Step 2 · extraction: the applicants, the CPC codes and the first patent ever
of the applicants of the sector families.

Notebook 11 §5.0 builds the sector families inside the query (a subquery `families` with CPC codes or keywords) and
then joins them to the persons and to the CPC codes. We already have the families from Step 0, so every query here
takes a **list of family ids** and is run in chunks of 5,000 ids with `src.extract.df_in_chunks` (the loop of 11 §5.0,
cell "first patent ever"). The year of each family (earliest priority year) is added in pandas from Step 0.

How to read the comments
    [COURSE nb §x]           code taken from the course notebook nb, section x (identical unless stated)
    [COURSE nb §x, adapted]  course code with a change, explained in the comment
    [OURS]                   code written by us: the comment says why
"""
from sqlalchemy import func, or_

from epo.tipdata.patstat.database.models import (
    TLS201_APPLN,               # applications
    TLS206_PERSON,              # persons: standardised name, sector, country
    TLS207_PERS_APPLN,          # person <-> application links (applicant / inventor)
    TLS224_APPLN_CPC,           # CPC classification
)


def applicants_query(db, family_ids):
    """[COURSE 11 §5.0 cell "2. the applicants of every family", adapted]: one row per family and person.
    Same joins and same filter (applicants only: applt_seq_nr > 0), with two changes:
      - the families are a list of ids (Step 0) instead of the subquery `families`;
      - [OURS] two more columns: han_name (OECD HAN, 10 §7.1, to compare the harmonisations) and appln_auth
        (the office of the application, for the country of applicants that PATSTAT leaves without one, 10 §7.2)."""
    return (
        db.query(
            TLS201_APPLN.docdb_family_id.label("unit_id"),
            TLS206_PERSON.psn_id,
            TLS206_PERSON.psn_name,
            TLS206_PERSON.psn_sector,
            func.trim(TLS206_PERSON.person_ctry_code).label("ctry"),   # [COURSE 11]: missing = two blanks -> ""
            TLS206_PERSON.han_name,                                     # [OURS]
            TLS201_APPLN.appln_auth,                                    # [OURS]
        )
        .join(TLS207_PERS_APPLN, TLS207_PERS_APPLN.appln_id == TLS201_APPLN.appln_id)
        .join(TLS206_PERSON, TLS206_PERSON.person_id == TLS207_PERS_APPLN.person_id)
        .filter(TLS201_APPLN.docdb_family_id.in_(family_ids))
        .filter(TLS207_PERS_APPLN.applt_seq_nr > 0)                    # [COURSE 11] applicants only
        .distinct()
    )


def family_cpc_query(db, family_ids):
    """[COURSE 11 §5.0 cell "3. the CPC codes of every family", adapted: list of family ids]: one row per family and
    CPC symbol of any of its applications, blanks removed (as in 01 §5.2 symbol_prefix_condition)."""
    return (
        db.query(
            TLS201_APPLN.docdb_family_id.label("unit_id"),
            func.replace(TLS224_APPLN_CPC.cpc_class_symbol, " ", "").label("cpc"),
        )
        .join(TLS224_APPLN_CPC, TLS224_APPLN_CPC.appln_id == TLS201_APPLN.appln_id)
        .filter(TLS201_APPLN.docdb_family_id.in_(family_ids))
        .distinct()
    )


def first_patent_query(db, psn_ids, year_max):
    """[COURSE 11 §5.0 cell "4. the first patent ever"] identical query (the course runs it in a loop over chunks of
    5,000 psn_ids; here the loop is src.extract.df_in_chunks): the earliest priority year of any patent, in any field,
    on which each PATSTAT name is an applicant. The filter 1900-year_max drops the 9999 placeholders."""
    return (
        db.query(TLS206_PERSON.psn_id, func.min(TLS201_APPLN.earliest_filing_year).label("first_patent_year"))
        .join(TLS207_PERS_APPLN, TLS207_PERS_APPLN.person_id == TLS206_PERSON.person_id)
        .join(TLS201_APPLN, TLS201_APPLN.appln_id == TLS207_PERS_APPLN.appln_id)
        .filter(TLS206_PERSON.psn_id.in_(psn_ids),
                TLS207_PERS_APPLN.applt_seq_nr > 0,
                TLS201_APPLN.earliest_filing_year.between(1900, year_max))
        .group_by(TLS206_PERSON.psn_id)
    )


def applicant_families_query(db, like_patterns, year_min, year_max, ipr="PI"):
    """[OURS] the families, in all of PATSTAT, of the applicants whose standardised name matches one of the SQL LIKE
    patterns: patents of invention (ipr_type `ipr`, from config/step0.yaml) with earliest priority year in [year_min, year_max], as in Step 0.
    Used for the client and its targets (5.2b): are they absent from the sector or from patenting?"""
    return (
        db.query(
            TLS206_PERSON.psn_name,
            TLS201_APPLN.docdb_family_id.label("unit_id"),
            TLS201_APPLN.earliest_filing_year.label("year"),
        )
        .join(TLS207_PERS_APPLN, TLS207_PERS_APPLN.person_id == TLS206_PERSON.person_id)
        .join(TLS201_APPLN, TLS201_APPLN.appln_id == TLS207_PERS_APPLN.appln_id)
        .filter(or_(*[TLS206_PERSON.psn_name.like(p) for p in like_patterns]),
                TLS207_PERS_APPLN.applt_seq_nr > 0,
                TLS201_APPLN.ipr_type == ipr,
                TLS201_APPLN.earliest_filing_year.between(year_min, year_max))
        .distinct()
    )


def first_word_counts_query(db, words):
    """[OURS] for each word of `words`, how many PATSTAT standardised names (psn_id) of non-individual persons start
    with it, in all of PATSTAT: the measure of how GENERIC a word is (src.landscape_step2.brand_key). SHANGHAI or
    UNIVERSITY start a great many names, SONY or SAIPEM only the names of one organisation. The first word is the
    leading run of letters and digits of the upper-cased name, as the cleaning of 11 §2.2 splits words on punctuation.
    REGEXP_EXTRACT is BigQuery SQL (the PATSTAT database of TIP)."""
    first = func.regexp_extract(func.upper(TLS206_PERSON.psn_name), r"^([A-Z0-9]+)")
    names = (db.query(first.label("word"), TLS206_PERSON.psn_id)
             .filter(func.coalesce(TLS206_PERSON.psn_sector, "") != "INDIVIDUAL")
             .distinct()
             .subquery())                                 # a subquery, so the outer GROUP BY is on a plain column
    return (
        db.query(names.c.word, func.count().label("names"))
        .filter(names.c.word.in_(list(words)))
        .group_by(names.c.word)
    )
