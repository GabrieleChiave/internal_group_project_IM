"""
Team 39 · Underwater drones · Step 3 · extraction for the present score: the applications of the families (offices,
kind, grant, publication year), the citations between families, and the citations between publications with their
origin and category.

Notebook 40 runs each query on the families of one CPC group (`FAMILIES`). We have the families of Step 0, so each
query takes a **list of ids** and is run in chunks with `src.extract.df_in_chunks` (as in Step 2).

How to read the comments
    [COURSE nb §x]           code taken from the course notebook nb, section x (identical unless stated)
    [COURSE nb §x, adapted]  course code with a change, explained in the comment
    [OURS]                   code written by us: the comment says why
"""
from sqlalchemy import func

from epo.tipdata.patstat.database.models import (
    TLS201_APPLN,               # applications: families, dates, grant
    TLS211_PAT_PUBLN,           # publications
    TLS212_CITATION,            # citations between publications, with their origin
    TLS215_CITN_CATEG,          # category of each citation (X, Y, A, I...)
    TLS228_DOCDB_FAM_CITN,      # citations between DOCDB families
)


def family_members_query(db, family_ids):
    """[COURSE 40 §6.2 "members", adapted]: all the applications of the families, with office, kind and grant.
    [OURS] also earliest_publn_year (40 §2 reads it on the EP applications only: we need it for all offices)."""
    return (
        db.query(TLS201_APPLN.appln_id, TLS201_APPLN.docdb_family_id, TLS201_APPLN.appln_auth,
                 TLS201_APPLN.appln_kind, TLS201_APPLN.granted, TLS201_APPLN.earliest_publn_year)
        .filter(TLS201_APPLN.docdb_family_id.in_(family_ids))
    )


def family_citations_query(db, family_ids):
    """[COURSE 40 §5.1] identical: the pairs citing family -> cited family, for the cited families in the list."""
    return db.query(
        TLS228_DOCDB_FAM_CITN.docdb_family_id.label("citing_family"),
        TLS228_DOCDB_FAM_CITN.cited_docdb_family_id.label("cited_family"),
    ).filter(TLS228_DOCDB_FAM_CITN.cited_docdb_family_id.in_(family_ids))


def first_publication_year_query(db, family_ids):
    """[COURSE 40 §5.1] identical: the first publication year of each (citing) family; 9999 = unknown, dropped."""
    return (
        db.query(TLS201_APPLN.docdb_family_id, func.min(TLS201_APPLN.earliest_publn_year).label("year"))
        .filter(TLS201_APPLN.docdb_family_id.in_(family_ids))
        .filter(TLS201_APPLN.earliest_publn_year < 9999)
        .group_by(TLS201_APPLN.docdb_family_id)
    )


def publications_query(db, family_ids):
    """[COURSE 40 §5.3 step 1] identical: all the publications of the families (any office)."""
    return (db.query(TLS211_PAT_PUBLN.pat_publn_id, TLS201_APPLN.docdb_family_id.label("cited_family"))
            .join(TLS201_APPLN, TLS201_APPLN.appln_id == TLS211_PAT_PUBLN.appln_id)
            .filter(TLS201_APPLN.docdb_family_id.in_(family_ids)))


def citations_received_query(db, publn_ids):
    """[COURSE 40 §5.3 step 2] identical: the citations received by the publications, with their origin."""
    return (
        db.query(TLS212_CITATION.pat_publn_id.label("citing_publn"), TLS212_CITATION.citn_replenished,
                 TLS212_CITATION.citn_id, TLS212_CITATION.citn_origin, TLS212_CITATION.cited_pat_publn_id)
        .filter(TLS212_CITATION.cited_pat_publn_id.in_(publn_ids))
    )


def citing_publications_query(db, publn_ids):
    """[COURSE 40 §5.3 step 3] identical: the office and the family of each citing publication."""
    return (
        db.query(TLS211_PAT_PUBLN.pat_publn_id.label("citing_publn"), TLS211_PAT_PUBLN.publn_auth.label("citing_office"),
                 TLS201_APPLN.docdb_family_id.label("citing_family"))
        .join(TLS201_APPLN, TLS201_APPLN.appln_id == TLS211_PAT_PUBLN.appln_id)
        .filter(TLS211_PAT_PUBLN.pat_publn_id.in_(publn_ids))
    )


def citation_categories_query(db, publn_ids):
    """[COURSE 40 §5.4] identical: the category (X, Y, A, I...) of the citations made by the citing publications."""
    return (
        db.query(TLS215_CITN_CATEG.pat_publn_id.label("citing_publn"), TLS215_CITN_CATEG.citn_replenished,
                 TLS215_CITN_CATEG.citn_id, TLS215_CITN_CATEG.citn_categ)
        .filter(TLS215_CITN_CATEG.pat_publn_id.in_(publn_ids))
    )
