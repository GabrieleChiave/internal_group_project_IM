"""
Team 39 · Underwater drones · Step 1 · general description of the sector (src/landscape_step1.py).
The "03_landscape.py" of the kick-off structure covers Steps 1-2: Step 1 is here, Step 2 in src/landscape_step2.py.

Kick-off, Presentation Deck Step 1 "General description of the sector":
    - Volume: families per priority year, growth rate over the window
    - Technology mix: share of families by CPC subclass, and its change over time
    - Geography: filing offices and applicant countries
    - Appropriability: compare the sector with other evidence on patents vs secrecy

The code is that of course notebook tutorial_0/02_step1_general_description (§6 "Scopes", "Counting functions",
"Analysis helpers"). In the course notebook `db`, `patstat` and the constants of §1 (YEAR_MIN, IPR_TYPE, ...) are
global variables; in a module they become the attributes of one object, `Landscape`, built from
config/step0.yaml (sector, years, truncation) and config/step1.yaml (Step 1 settings) ([COURSE 02 §x, adapted]). The SQL and the counting rules are unchanged unless stated.

How to read the comments: [COURSE nb §x] identical, [COURSE nb §x, adapted] changed as explained, [OURS] ours.

Usage on TIP (from a notebook in notebooks/):
    from src.extract import load_config
    from src.landscape_step1 import Landscape
    cfg = load_config()                                   # config/step0.yaml
    s1 = yaml.safe_load(open(ROOT / "config" / "step1.yaml", encoding="utf-8"))   # config/step1.yaml
    ls = Landscape(patstat, db, cfg, s1)
    sector_ids = ls.sector_ids()                 # Step 0 definition (src.extract.sector_family_ids)
    scopes = ls.build_scopes(sector_ids)
"""
from dataclasses import dataclass

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import PercentFormatter
from sqlalchemy import and_, case, distinct, func

from epo.tipdata.patstat.database.models import (
    TLS201_APPLN,               # applications, families, dates
    TLS206_PERSON,              # persons and their country
    TLS207_PERS_APPLN,          # applicant / inventor role of each person
    TLS224_APPLN_CPC,           # CPC classification
    TLS230_APPLN_TECHN_FIELD,   # WIPO technology field of each application
    TLS901_TECHN_FIELD_IPC,     # names of the 35 WIPO fields and 5 sectors
)

from src.extract import sector_family_ids, symbol_prefix_condition

# [COURSE 02 §6.1] identical
IS_PCT_APPLN = and_(TLS201_APPLN.appln_auth == "WO", TLS201_APPLN.appln_kind.like("W%"))
LEVELS = ("family", "application")
UNIT_LABEL = {"family": "families", "application": "applications"}
ALL_PATENTS = "all patents"


@dataclass(frozen=True)
class Scope:
    """[COURSE 02 §6.1] identical: one query with one row per counting unit (unit_id) and its year."""
    name: str     # "all patents", the sector name or a benchmark name
    level: str    # "family" or "application"
    sq: object    # SQLAlchemy subquery, one row per unit


class Landscape:
    """[COURSE 02 §1 and §6, adapted]: the globals of the course notebook (patstat, db, YEAR_MIN, YEAR_MAX,
    FAMILY_TIME_COLUMN, APPLN_TIME_COLUMN, TRUNCATED_YEARS, IPR_TYPE, IP5_OFFICES, TOP_N, LAST_COMPLETE_YEAR)
    become attributes, read from config/step0.yaml (`cfg`) and config/step1.yaml (`s1`)
    (kick-off: "Config, not hard-coding")."""

    def __init__(self, patstat, db, cfg, s1):
        self.patstat, self.db, self.cfg, self.s1 = patstat, db, cfg, s1
        self.SECTOR_NAME = cfg["sector"]
        self.YEAR_MIN, self.YEAR_MAX = cfg["years"]
        self.FAMILY_TIME_COLUMN = cfg["family_time_column"]
        self.APPLN_TIME_COLUMN = s1["appln_time_column"]
        self.TRUNCATED_YEARS = cfg["truncated_years"]
        self.IPR_TYPE = cfg["ipr_type"]
        self.IP5_OFFICES = tuple(s1["ip5_offices"])
        self.TOP_N = s1["top_n"]
        # [COURSE 02 §1] identical rule
        self.LAST_COMPLETE_YEAR = self.YEAR_MAX - max(self.TRUNCATED_YEARS[self.FAMILY_TIME_COLUMN],
                                                      self.TRUNCATED_YEARS[self.APPLN_TIME_COLUMN])

    # =================================================================================================
    # 2.1 Selecting the sector
    # =================================================================================================
    def sector_ids(self):
        """[COURSE 02 §2.1 `sector_family_ids`, replaced by Step 0]: the families of the sector are those of
        `src.extract.sector_family_ids` (keywords ∪ keywords in context ∪ IPC ∪ CPC, minus exclusions).
        [OURS] with step1.materialise_sector_ids the Step 0 query runs once and the ids are returned as a list
        (the Step 0 UNION of LIKEs on all titles and abstracts is slow to re-run inside every Step 1 query)."""
        q = sector_family_ids(self.db, self.cfg)
        if not self.s1.get("materialise_sector_ids", False):
            return q
        ids = self.patstat.df(q)["docdb_family_id"].dropna().astype(int).unique()
        return sorted(int(i) for i in ids)

    def cpc_family_ids(self, cpc_prefixes):
        """[COURSE 02 §2.1 `sector_family_ids`, adapted: CPC part only, codes as a parameter]. Used for the
        benchmark fields of config step1.benchmarks."""
        family_id = TLS201_APPLN.docdb_family_id.label("docdb_family_id")
        return (
            self.db.query(family_id)
            .join(TLS224_APPLN_CPC, TLS201_APPLN.appln_id == TLS224_APPLN_CPC.appln_id)
            .filter(symbol_prefix_condition(TLS224_APPLN_CPC.cpc_class_symbol, cpc_prefixes))
            .distinct()
        )

    # =================================================================================================
    # 6.1 Scopes
    # =================================================================================================
    def _restrict(self, q, family_ids):
        """[COURSE 02 §6.1, adapted]: keep only the families in family_ids (None = all patents).
        [OURS] family_ids can also be a list of ids (see sector_ids)."""
        if family_ids is None:
            return q
        if isinstance(family_ids, (list, tuple, set)):
            return q.filter(TLS201_APPLN.docdb_family_id.in_(list(family_ids)))
        return q.filter(TLS201_APPLN.docdb_family_id.in_(family_ids.subquery().select()))

    def family_scope(self, family_ids=None):
        """[COURSE 02 §6.1] identical. Family level: one row per DOCDB family."""
        year = func.min(getattr(TLS201_APPLN, self.FAMILY_TIME_COLUMN))
        q = self.db.query(
            TLS201_APPLN.docdb_family_id.label("unit_id"),
            year.label("year"),
            func.max(case((IS_PCT_APPLN, 1), else_=0)).label("is_pct"),
            func.max(case((TLS201_APPLN.granted == "Y", 1), else_=0)).label("is_granted"),
            func.max(TLS201_APPLN.docdb_family_size).label("family_size"),
        ).filter(TLS201_APPLN.ipr_type == self.IPR_TYPE)
        return (
            self._restrict(q, family_ids)
            .group_by(TLS201_APPLN.docdb_family_id)
            .having(year.between(self.YEAR_MIN, self.YEAR_MAX))
            .subquery()
        )

    def application_scope(self, family_ids=None, time_column=None):
        """[COURSE 02 §6.1] identical. Application level: one row per appln_id, dated by its own time_column."""
        year = getattr(TLS201_APPLN, time_column or self.APPLN_TIME_COLUMN)
        q = self.db.query(
            TLS201_APPLN.appln_id.label("unit_id"),
            year.label("year"),
            case((IS_PCT_APPLN, 1), else_=0).label("is_pct"),
            case((TLS201_APPLN.granted == "Y", 1), else_=0).label("is_granted"),
            TLS201_APPLN.docdb_family_size.label("family_size"),
        ).filter(TLS201_APPLN.ipr_type == self.IPR_TYPE, year.between(self.YEAR_MIN, self.YEAR_MAX))
        return self._restrict(q, family_ids).subquery()

    def build_scopes(self, sector_ids, benchmarks=None):
        """[COURSE 02 §6.1 SCOPES, adapted]: {family, application} × {all patents, sector};
        [OURS] plus {family, application} × each benchmark field (dict name -> family ids)."""
        named = {ALL_PATENTS: None, self.SECTOR_NAME: sector_ids, **(benchmarks or {})}
        return [Scope(name, "family", self.family_scope(ids)) for name, ids in named.items()] + \
               [Scope(name, "application", self.application_scope(ids)) for name, ids in named.items()]

    # =================================================================================================
    # 6.2 Counting functions
    # =================================================================================================
    def _join_applications(self, q, scope):
        """[COURSE 02 §6.2] identical."""
        key = TLS201_APPLN.docdb_family_id if scope.level == "family" else TLS201_APPLN.appln_id
        return q.join(TLS201_APPLN, key == scope.sq.c.unit_id).filter(TLS201_APPLN.ipr_type == self.IPR_TYPE)

    @staticmethod
    def _tag(df, scope):
        return df.assign(scope=scope.name, level=scope.level)

    def count_per_year(self, scope, only_pct=False):
        """[COURSE 02 §6.2] identical. Units per year; only_pct keeps those via PCT."""
        sq = scope.sq
        q = self.db.query(sq.c.year, func.count().label("n")).group_by(sq.c.year).order_by(sq.c.year)
        if only_pct:
            q = q.filter(sq.c.is_pct == 1)
        return self._tag(self.patstat.df(q), scope)

    def _split_equally(self, scope, unit_category, category):
        """[COURSE 02 §6.2] identical. Fractional counting: each unit split equally across its categories."""
        pairs = unit_category.distinct().subquery()
        k = self.db.query(pairs.c.unit_id, func.count().label("k")).group_by(pairs.c.unit_id).subquery()
        q = (
            self.db.query(getattr(pairs.c, category), pairs.c.year, func.sum(1.0 / k.c.k).label("n_frac"))
            .join(k, k.c.unit_id == pairs.c.unit_id)
            .group_by(getattr(pairs.c, category), pairs.c.year)
        )
        return self._tag(self.patstat.df(q), scope)

    def fractional_by_country(self, scope, role="applicant"):
        """[COURSE 02 §6.2] identical. Fractional counts by person country and year."""
        sq = scope.sq
        seq_nr = TLS207_PERS_APPLN.applt_seq_nr if role == "applicant" else TLS207_PERS_APPLN.invt_seq_nr
        ctry = func.trim(TLS206_PERSON.person_ctry_code)
        persons = (
            self._join_applications(
                self.db.query(sq.c.unit_id, sq.c.year, TLS207_PERS_APPLN.person_id, ctry.label("ctry")).distinct(),
                scope,
            )
            .join(TLS207_PERS_APPLN, TLS207_PERS_APPLN.appln_id == TLS201_APPLN.appln_id)
            .join(TLS206_PERSON, TLS206_PERSON.person_id == TLS207_PERS_APPLN.person_id)
            .filter(seq_nr > 0, ctry.isnot(None), ctry != "")
            .subquery()
        )
        k = self.db.query(persons.c.unit_id, func.count().label("k")).group_by(persons.c.unit_id).subquery()
        q = (
            self.db.query(persons.c.ctry, persons.c.year, func.sum(1.0 / k.c.k).label("n_frac"))
            .join(k, k.c.unit_id == persons.c.unit_id)
            .group_by(persons.c.ctry, persons.c.year)
        )
        return self._tag(self.patstat.df(q), scope).assign(role=role)

    def units_with_country(self, scope, role="applicant"):
        """[OURS] number of units with at least one person of known country (course §5: "unknown countries are
        excluded from country counts (their number is reported)"): the coverage of the country tables."""
        sq = scope.sq
        seq_nr = TLS207_PERS_APPLN.applt_seq_nr if role == "applicant" else TLS207_PERS_APPLN.invt_seq_nr
        ctry = func.trim(TLS206_PERSON.person_ctry_code)
        q = (
            self._join_applications(self.db.query(func.count(distinct(sq.c.unit_id)).label("n_known")), scope)
            .join(TLS207_PERS_APPLN, TLS207_PERS_APPLN.appln_id == TLS201_APPLN.appln_id)
            .join(TLS206_PERSON, TLS206_PERSON.person_id == TLS207_PERS_APPLN.person_id)
            .filter(seq_nr > 0, ctry.isnot(None), ctry != "", sq.c.year <= self.LAST_COMPLETE_YEAR)
        )
        return self._tag(self.patstat.df(q), scope).assign(role=role)

    def fractional_by_cpc_subclass(self, scope):
        """[COURSE 02 §6.2] identical. Fractional counts by CPC subclass (first 4 characters) and year."""
        sq = scope.sq
        subclass = func.substr(func.replace(TLS224_APPLN_CPC.cpc_class_symbol, " ", ""), 1, 4)
        q = (
            self._join_applications(self.db.query(sq.c.unit_id, sq.c.year, subclass.label("subclass")), scope)
            .join(TLS224_APPLN_CPC, TLS224_APPLN_CPC.appln_id == TLS201_APPLN.appln_id)
        )
        return self._split_equally(scope, q, "subclass")

    def fractional_by_techn_field(self, scope):
        """[COURSE 02 §6.2] identical. Fractional counts by WIPO technology field (1-35) and year."""
        sq = scope.sq
        unit_field = (
            self._join_applications(
                self.db.query(sq.c.unit_id, sq.c.year, TLS230_APPLN_TECHN_FIELD.techn_field_nr,
                              func.sum(TLS230_APPLN_TECHN_FIELD.weight).label("w")),
                scope,
            )
            .join(TLS230_APPLN_TECHN_FIELD, TLS230_APPLN_TECHN_FIELD.appln_id == TLS201_APPLN.appln_id)
            .group_by(sq.c.unit_id, sq.c.year, TLS230_APPLN_TECHN_FIELD.techn_field_nr)
            .subquery()
        )
        unit_total = (
            self.db.query(unit_field.c.unit_id, func.sum(unit_field.c.w).label("w_total"))
            .group_by(unit_field.c.unit_id)
            .subquery()
        )
        q = (
            self.db.query(unit_field.c.techn_field_nr, unit_field.c.year,
                          func.sum(unit_field.c.w / unit_total.c.w_total).label("n_frac"))
            .join(unit_total, unit_total.c.unit_id == unit_field.c.unit_id)
            .group_by(unit_field.c.techn_field_nr, unit_field.c.year)
        )
        return self._tag(self.patstat.df(q), scope)

    def techn_field_names(self):
        """[COURSE 02 §8.2] identical: names of the 35 WIPO fields and of the 5 technology sectors."""
        return self.patstat.df(
            self.db.query(TLS901_TECHN_FIELD_IPC.techn_field_nr, TLS901_TECHN_FIELD_IPC.techn_field,
                          TLS901_TECHN_FIELD_IPC.techn_sector).distinct()
        ).drop_duplicates("techn_field_nr")

    def count_by_office(self, scope):
        """[COURSE 02 §6.2] identical. Units per office and year."""
        sq = scope.sq
        q = (
            self._join_applications(
                self.db.query(TLS201_APPLN.appln_auth.label("office"), sq.c.year,
                              func.count(distinct(sq.c.unit_id)).label("n")),
                scope,
            )
            .group_by(TLS201_APPLN.appln_auth, sq.c.year)
        )
        return self._tag(self.patstat.df(q), scope)

    def scope_profile(self, scope):
        """[COURSE 02 §6.2, adapted]: units, units via PCT, granted units and mean family size (complete years
        only). [OURS] added: units in a family filed at more than one application (family_size > 1), the
        simplest signal that protection is sought beyond one market (appropriability comparison, Section 7)."""
        sq = scope.sq
        q = self.db.query(
            func.count().label("n"),
            func.sum(sq.c.is_pct).label("n_pct"),
            func.sum(sq.c.is_granted).label("n_granted"),
            func.sum(case((sq.c.family_size > 1, 1), else_=0)).label("n_multi"),
            func.avg(sq.c.family_size * 1.0).label("mean_family_size"),
        ).filter(sq.c.year <= self.LAST_COMPLETE_YEAR)
        return self._tag(self.patstat.df(q), scope)

    def granted_by_cohort(self, scope, last_decided_year=None):
        """[OURS] same profile on cohorts old enough to have been decided (kick-off Step 3 "Success": filings
        old enough to have been decided). Default: up to LAST_COMPLETE_YEAR - 3 (examination takes ~3-5 years)."""
        sq = scope.sq
        last = last_decided_year or self.LAST_COMPLETE_YEAR - 3
        q = self.db.query(
            func.count().label("n_decided_cohorts"),
            func.sum(sq.c.is_granted).label("n_granted_decided_cohorts"),
        ).filter(sq.c.year <= last)
        return self._tag(self.patstat.df(q), scope).assign(last_decided_year=last)

    # =================================================================================================
    # 6.3 Analysis helpers (pandas)
    # =================================================================================================
    def shade_truncated(self, ax):
        """[COURSE 02 §6.3] identical. Shade the incomplete (truncated) years on a time axis."""
        ax.axvspan(self.LAST_COMPLETE_YEAR + 0.5, self.YEAR_MAX + 0.5, color="grey", alpha=0.15, lw=0,
                   label="incomplete years")

    def complete_years(self, df):
        """[COURSE 02 §6.3] identical."""
        return df[df["year"] <= self.LAST_COMPLETE_YEAR]

    def pool_other(self, df, category, n=None, value="n_frac", other_label="Other"):
        """[COURSE 02 §6.3] identical. Keep the n largest categories and pool the rest into 'Other'."""
        top = self.complete_years(df).groupby(category)[value].sum().nlargest(n or self.TOP_N).index
        out = df.copy()
        out[category] = out[category].where(out[category].isin(top), other_label)
        return out.groupby([category, "year"], as_index=False)[value].sum()

    def share_over_time(self, df, category, value="n_frac"):
        """[COURSE 02 §6.3] identical. Year x category table of percentages (each year sums to 100)."""
        wide = df.pivot_table(index="year", columns=category, values=value, aggfunc="sum", fill_value=0)
        wide = wide.div(wide.sum(axis=1), axis=0) * 100
        order = [c for c in self.complete_years(wide.reset_index()).set_index("year").sum()
                 .sort_values(ascending=False).index if c != "Other"]
        return wide[order + (["Other"] if "Other" in wide.columns else [])]

    def stack_100(self, ax, shares, title):
        """[COURSE 02 §6.3] identical. Stacked area of percentages, y axis from 0% to 100%."""
        palette = [c for i, c in enumerate(plt.get_cmap("tab10").colors) if i != 7]
        colors = ["lightgrey" if c == "Other" else palette[i % len(palette)] for i, c in enumerate(shares.columns)]
        ax.stackplot(shares.index, shares.T.values, labels=shares.columns, colors=colors, alpha=0.85)
        self.shade_truncated(ax)
        ax.set(title=title, xlabel="year", xlim=(self.YEAR_MIN, self.YEAR_MAX), ylim=(0, 100))
        ax.yaxis.set_major_formatter(PercentFormatter(100))


# =====================================================================================================
# Helpers that do not need the database
# =====================================================================================================
def share_table(counts):
    """[COURSE 02 §6.3] identical. Counts -> percentages that sum to 100 in every column, 'Other' last, 'Total' row."""
    shares = counts / counts.sum() * 100
    order = [c for c in shares.sort_values(shares.columns[0], ascending=False).index if c != "Other"]
    order += ["Other"] if "Other" in shares.index else []
    shares = shares.loc[order]
    shares.loc["Total"] = shares.sum()
    return shares


def pct_format(df):
    """[COURSE 02 §6.3] identical."""
    return df.style.format("{:.1f}%")


def side_by_side(title, **kw):
    """[COURSE 02 §6.3] identical. Two axes: families (left) and applications (right)."""
    fig, axes = plt.subplots(1, 2, figsize=(14, 4.5), **kw)
    fig.suptitle(title)
    return fig, axes


def cagr(first, last, years):
    """[OURS] compound annual growth rate (%) between two counts `years` apart. The course reports the total growth
    between two end points (02 §7.2); the CAGR makes windows of different length comparable on the deck."""
    return ((last / first) ** (1 / years) - 1) * 100 if first and years else float("nan")


def growth_table(totals, starts, end, levels=LEVELS, scopes=None):
    """[COURSE 02 §7.2, adapted]: growth (%) sector vs all patents; [OURS] several start years and the CAGR.
    `totals` is the year x (level, scope) table of counts of 02 §7.2."""
    scopes = scopes or [s for s in totals.columns.get_level_values(1).unique()]
    rows = []
    for level in levels:
        for scope in scopes:
            col = (level, scope)
            if col not in totals.columns:
                continue
            for start in starts:
                first, last = totals.loc[start, col], totals.loc[end, col]
                rows.append({"level": level, "scope": scope, "period": f"{start}-{end}",
                             f"count first": first, "count last": last,
                             "growth (%)": (last / first - 1) * 100 if first else float("nan"),
                             "CAGR (%)": cagr(first, last, end - start)})
    return pd.DataFrame(rows)
