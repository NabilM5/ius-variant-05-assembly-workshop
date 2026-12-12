"""Database access (TC-03). SQLite through SQLAlchemy Core; the schema is schemas/logical-model.sql unchanged, so the
prototype enforces the same keys and triggers that the design validator checks.

Every connection: PRAGMA foreign_keys = ON, busy timeout, and transactions opened with BEGIN IMMEDIATE (serialised
writers, so a check followed by an insert cannot interleave with another writer)."""
import sqlite3
from contextlib import contextmanager

from sqlalchemy import create_engine, event, text

from .config import REPO, SETTINGS

DDL = REPO / "schemas" / "logical-model.sql"
DATASET = REPO / "validation" / "stage2" / "synthetic-dataset.sql"


def make_engine(path=None):
    path = path or SETTINGS.db_path
    eng = create_engine(f"sqlite:///{path}", future=True)

    @event.listens_for(eng, "connect")
    def _on_connect(dbapi_conn, _rec):
        dbapi_conn.isolation_level = None           # let SQLAlchemy's "begin" event below emit BEGIN itself
        cur = dbapi_conn.cursor()
        cur.execute("PRAGMA foreign_keys = ON")
        cur.execute("PRAGMA busy_timeout = 5000")
        cur.close()

    @event.listens_for(eng, "begin")
    def _on_begin(conn):
        conn.exec_driver_sql("BEGIN IMMEDIATE")

    return eng


_ENGINE = {}


def engine():
    key = str(SETTINGS.db_path)
    if key not in _ENGINE:
        _ENGINE[key] = make_engine()
    return _ENGINE[key]


def reset_engine_cache():
    for e in _ENGINE.values():
        e.dispose()
    _ENGINE.clear()


@contextmanager
def tx():
    """One business transaction: business rows and their audit entry commit together or not at all (FR-29, CP-04)."""
    with engine().begin() as conn:
        yield conn


def q(conn, sql, **kw):
    return conn.execute(text(sql), kw)


def rows(conn, sql, **kw):
    return [dict(r._mapping) for r in conn.execute(text(sql), kw)]


def one(conn, sql, **kw):
    r = conn.execute(text(sql), kw).first()
    return dict(r._mapping) if r else None


def foreign_keys_on():
    with engine().connect() as c:
        return c.exec_driver_sql("PRAGMA foreign_keys").scalar() == 1


def init_db(path=None, demo=True, force=False):
    """Create the database from the DDL, the synthetic dataset and (by default) the synthetic demo seed."""
    from . import seed

    path = path or SETTINGS.db_path
    SETTINGS.ensure_dirs()
    if path.exists():
        if not force:
            raise FileExistsError(f"{path} exists; use reset-db to rebuild it")
        path.unlink()
    for suffix in ("-wal", "-shm", "-journal"):
        p = path.with_name(path.name + suffix)
        if p.exists():
            p.unlink()
    con = sqlite3.connect(path)
    try:
        con.executescript(DDL.read_text(encoding="utf-8"))
        con.executescript(DATASET.read_text(encoding="utf-8"))
        if demo:
            seed.load(con)
        con.commit()
    finally:
        con.close()
    reset_engine_cache()
    return path
