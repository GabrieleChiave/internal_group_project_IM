"""
Shared set-up of the tests.
The EPO PATSTAT client (epo.tipdata) exists only on TIP. Some modules of src/ hold both PATSTAT queries and
pure functions (e.g. the CAGR of Step 1). Off TIP, a stand-in of the PATSTAT tables (each column is a plain
SQLAlchemy column) lets those modules be imported, so their pure functions can be tested anywhere.
On TIP the real client is used and nothing changes. No test runs a query.
"""

import sys
import types

from sqlalchemy import column

try:
    import epo.tipdata.patstat.database.models  # noqa: F401
except ImportError:
    class _StandInTable:
        "A PATSTAT table whose columns are plain SQLAlchemy columns."
        def __init__(self, name):
            self.__tablename__ = name.lower()

        def __getattr__(self, col):
            return column(col)

    for name in ("epo", "epo.tipdata", "epo.tipdata.patstat", "epo.tipdata.patstat.database"):
        sys.modules.setdefault(name, types.ModuleType(name))
    models = types.ModuleType("epo.tipdata.patstat.database.models")
    models.__getattr__ = _StandInTable          # `from ...models import TLS201_APPLN` gives a stand-in table
    sys.modules["epo.tipdata.patstat.database.models"] = models
