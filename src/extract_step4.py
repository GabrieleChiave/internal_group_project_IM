"""
Team 39 · Underwater drones · Step 4 · extraction for the future score: the data that exist when a family is
published (dates of its applications, inventors, citations made) and the citations it receives afterwards (target).

Notebook 50 runs each query on the EP applications of one CPC group (`SAMPLE`, `FAMILIES`). We have the families of
Step 0 at all offices, so each query takes a **list of ids** and is run in chunks with `src.extract.df_in_chunks`.

How to read the comments
    [COURSE nb §x]           code taken from the course notebook nb, section x (identical unless stated)
    [COURSE nb §x, adapted]  course code with a change, explained in the comment
    [OURS]                   code written by us: the comment says why
"""
from sqlalchemy import func

from epo.tipdata.patstat.database.models import (
    TLS201_APPLN,               # applications: families, dates, offices
    TLS207_PERS_APPLN,          # person <-> application links (inventors)
    TLS211_PAT_PUBLN,           # publications
    TLS212_CITATION,            # citations made, to patents and to non-patent literature
    TLS224_APPLN_CPC,           # CPC codes (of the cited patents, for originality)
)


def member_dates_query(db, family_ids):
    """[COURSE 50 §4.2] identical columns: every application of the families with its filing date and its first
    publication date (to count the offices filed by the first publication of the family)."""
    return (db.query(TLS201_APPLN.appln_id, TLS201_APPLN.docdb_family_id, TLS201_APPLN.appln_auth,
                     TLS201_APPLN.appln_filing_date, TLS201_APPLN.earliest_publn_date)
            .filter(TLS201_APPLN.docdb_family_id.in_(family_ids)))


def inventors_query(db, family_ids):
    """[COURSE 50 §2.2, adapted]: the inventors (invt_seq_nr > 0) of the applications of the families. The course reads
    applicants and inventors together; our applicants are already in data/step2."""
    return (db.query(TLS201_APPLN.docdb_family_id, TLS207_PERS_APPLN.person_id)
            .join(TLS207_PERS_APPLN, TLS207_PERS_APPLN.appln_id == TLS201_APPLN.appln_id)
            .filter(TLS201_APPLN.docdb_family_id.in_(family_ids))
            .filter(TLS207_PERS_APPLN.invt_seq_nr > 0)
            .distinct())


def family_publications_query(db, family_ids):
    """[COURSE 50 §4.3 step 1, adapted]: the publications of all the applications of the families (the course: of the
    EP applications only; most of our families have no EP application)."""
    return (db.query(TLS211_PAT_PUBLN.pat_publn_id, TLS201_APPLN.docdb_family_id)
            .join(TLS201_APPLN, TLS201_APPLN.appln_id == TLS211_PAT_PUBLN.appln_id)
            .filter(TLS201_APPLN.docdb_family_id.in_(family_ids)))


def citations_made_query(db, publn_ids):
    """[COURSE 50 §4.3 step 2] identical: the references of the publications, with their origin."""
    return (db.query(TLS212_CITATION.pat_publn_id, TLS212_CITATION.citn_origin, TLS212_CITATION.cited_pat_publn_id,
                     TLS212_CITATION.cited_npl_publn_id)
            .filter(TLS212_CITATION.pat_publn_id.in_(publn_ids)))


def cited_cpc_query(db, publn_ids):
    """[COURSE 50 §4.4] identical: the CPC codes of the cited publications (spaces removed)."""
    symbol = func.replace(TLS224_APPLN_CPC.cpc_class_symbol, " ", "")
    return (db.query(TLS211_PAT_PUBLN.pat_publn_id.label("cited_pat_publn_id"), symbol.label("cpc"))
            .join(TLS224_APPLN_CPC, TLS224_APPLN_CPC.appln_id == TLS211_PAT_PUBLN.appln_id)
            .filter(TLS211_PAT_PUBLN.pat_publn_id.in_(publn_ids)))
