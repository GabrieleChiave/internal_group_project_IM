"""
Team 39 · Underwater drones · Step 2 · PATSTAT queries (run on TIP).

The queries of notebook 11 §5.0 (tutorial_1/11_competitive_landscape.ipynb), applied to the families of Step 0.
The course builds the sector inside each query (`families` subquery); we already have the sector's families
from Step 0 (data/step0/ud_families.csv, or src.extract.sector_query), so we pass their ids in chunks of 5000
with src.extract.df_in_chunks, as the course does for the "first patent ever" query.

Kept separate from src/extract.py so that Step 1 and Step 2 can be developed in parallel without conflicts.

How to read the comments: [COURSE nb §x] identical, [COURSE nb §x, adapted] changed as explained, [OURS] ours.
"""
from sqlalchemy import func

from epo.tipdata.patstat.database.models import (
    TLS201_APPLN,               # applications
    TLS206_PERSON,              # persons: standardised name, sector, country
    TLS207_PERS_APPLN,          # person <-> application links (applicant / inventor)
    TLS224_APPLN_CPC,           # CPC classification
)


def applicants_query(db, family_ids):
    """[COURSE 11 §5.0 cell 2, adapted: the families are a list of ids instead of a subquery]
    The applicants of every family (one row per family and person), from ALL the applications of the family.
    [OURS] han_id / han_name (OECD HAN, notebook 11 §2.1) are added when the PATSTAT version has them."""
    columns = [
        TLS201_APPLN.docdb_family_id.label("unit_id"),
        TLS206_PERSON.psn_id, TLS206_PERSON.psn_name, TLS206_PERSON.psn_sector,
        func.trim(TLS206_PERSON.person_ctry_code).label("ctry"),
    ]
    for col in ("han_id", "han_name"):
        if hasattr(TLS206_PERSON, col):
            columns.append(getattr(TLS206_PERSON, col))
    return (
        db.query(*columns)
        .join(TLS207_PERS_APPLN, TLS207_PERS_APPLN.appln_id == TLS201_APPLN.appln_id)
        .join(TLS206_PERSON, TLS206_PERSON.person_id == TLS207_PERS_APPLN.person_id)
        .filter(TLS201_APPLN.docdb_family_id.in_(family_ids),
                TLS207_PERS_APPLN.applt_seq_nr > 0)               # applicants only
        .distinct()
    )


def family_cpc_query(db, family_ids):
    """[COURSE 11 §5.0 cell 3, adapted: list of ids] the CPC codes of every family, blanks removed."""
    return (
        db.query(TLS201_APPLN.docdb_family_id.label("unit_id"),
                 func.replace(TLS224_APPLN_CPC.cpc_class_symbol, " ", "").label("cpc"))
        .join(TLS224_APPLN_CPC, TLS224_APPLN_CPC.appln_id == TLS201_APPLN.appln_id)
        .filter(TLS201_APPLN.docdb_family_id.in_(family_ids))
        .distinct()
    )


def first_patent_query(db, psn_ids, year_max):
    """[COURSE 11 §5.0 cell 4] identical, as a function of a chunk of psn_ids: the first patent ever (any field)
    of each PATSTAT standardised name, to identify newcomers to patenting."""
    return (
        db.query(TLS206_PERSON.psn_id, func.min(TLS201_APPLN.earliest_filing_year).label("first_patent_year"))
        .join(TLS207_PERS_APPLN, TLS207_PERS_APPLN.person_id == TLS206_PERSON.person_id)
        .join(TLS201_APPLN, TLS201_APPLN.appln_id == TLS207_PERS_APPLN.appln_id)
        .filter(TLS206_PERSON.psn_id.in_(psn_ids),
                TLS207_PERS_APPLN.applt_seq_nr > 0,
                TLS201_APPLN.earliest_filing_year.between(1900, year_max))   # drops the 9999 placeholders
        .group_by(TLS206_PERSON.psn_id)
    )
