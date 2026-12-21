"""SQLite local / Neon PostgreSQL database adapter."""
import os, re, sqlite3
from contextlib import contextmanager
from pathlib import Path

DATABASE_URL = os.getenv("DATABASE_URL", "").strip()
try:
    import psycopg
    from psycopg.rows import dict_row
    _PG_ERRORS = (psycopg.IntegrityError,)
except ImportError:
    psycopg = None
    dict_row = None
    _PG_ERRORS = ()

IntegrityError = (sqlite3.IntegrityError,) + _PG_ERRORS

class HybridRow(dict):
    def __getitem__(self, key):
        if isinstance(key, int):
            key = tuple(self.keys())[key]
        return super().__getitem__(key)

def _row_factory(cursor):
    make_row = dict_row(cursor)
    return lambda row: HybridRow(make_row(row))

class _Cursor:
    def __init__(self, cursor, returning_id=False):
        self.cursor, self.returning_id = cursor, returning_id
        self.buffer, self._lastrowid = None, None
    @property
    def lastrowid(self):
        if self.returning_id and self._lastrowid is None:
            self.buffer = self.cursor.fetchone()
            if self.buffer is not None:
                self._lastrowid = self.buffer["id"]
        return self._lastrowid
    @property
    def rowcount(self): return self.cursor.rowcount
    def fetchone(self):
        if self.buffer is not None:
            row, self.buffer = self.buffer, None
            return row
        return self.cursor.fetchone()
    def fetchall(self):
        rows = self.cursor.fetchall()
        if self.buffer is not None:
            rows.insert(0, self.buffer)
            self.buffer = None
        return rows

class _PostgresConnection:
    def __init__(self, raw): self.raw = raw
    def execute(self, query, params=()):
        sql = query.replace("?", "%s")
        match = re.match(r"\s*INSERT\s+INTO\s+(users|reports|checks|audit)\b", sql, re.I)
        returning_id = bool(match and not re.search(r"\bRETURNING\b", sql, re.I))
        if returning_id: sql = sql.rstrip().rstrip(";") + " RETURNING id"
        return _Cursor(self.raw.execute(sql, params), returning_id)
    def commit(self): self.raw.commit()
    def rollback(self): self.raw.rollback()
    def close(self): self.raw.close()

@contextmanager
def connection(path=None):
    if DATABASE_URL:
        if psycopg is None:
            raise RuntimeError("Thiếu psycopg; hãy cài requirements.txt đã cập nhật.")
        db = _PostgresConnection(psycopg.connect(DATABASE_URL, row_factory=_row_factory, connect_timeout=15))
    else:
        if path is None: raise RuntimeError("Cần DATABASE_URL hoặc đường dẫn SQLite.")
        db = sqlite3.connect(str(path), timeout=15)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
    try:
        yield db
        db.commit()
    except BaseException:
        db.rollback()
        raise
    finally:
        db.close()

POSTGRES_SCHEMA = [
"CREATE TABLE IF NOT EXISTS users (id BIGSERIAL PRIMARY KEY, username TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL, role TEXT NOT NULL CHECK(role IN ('user','admin')), active INTEGER NOT NULL DEFAULT 1, created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP)",
"CREATE TABLE IF NOT EXISTS sessions (token_hash TEXT PRIMARY KEY, user_id BIGINT REFERENCES users(id), csrf TEXT NOT NULL, expires_at DOUBLE PRECISION NOT NULL)",
"CREATE TABLE IF NOT EXISTS reports (id BIGSERIAL PRIMARY KEY, user_id BIGINT NOT NULL REFERENCES users(id), target_type TEXT NOT NULL CHECK(target_type IN ('phone','url','bank_account')), target TEXT NOT NULL, description TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending','approved','rejected')), admin_note TEXT NOT NULL DEFAULT '', version INTEGER NOT NULL DEFAULT 1, deleted INTEGER NOT NULL DEFAULT 0, created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP, updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP)",
"CREATE UNIQUE INDEX IF NOT EXISTS one_report_per_user_target ON reports(user_id,target_type,target) WHERE deleted=0",
"CREATE INDEX IF NOT EXISTS report_lookup ON reports(target_type,target,status,deleted)",
"CREATE TABLE IF NOT EXISTS checks (id BIGSERIAL PRIMARY KEY, user_id BIGINT NOT NULL REFERENCES users(id), input_text TEXT NOT NULL, result_json TEXT NOT NULL, alert INTEGER NOT NULL, created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP)",
"CREATE INDEX IF NOT EXISTS check_user ON checks(user_id,created_at)",
"CREATE TABLE IF NOT EXISTS audit (id BIGSERIAL PRIMARY KEY, user_id BIGINT, action TEXT NOT NULL, object_id BIGINT, detail TEXT NOT NULL DEFAULT '', created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP)"
]

SCHEMA = (
"CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL, role TEXT NOT NULL CHECK(role IN ('user','admin')), active INTEGER NOT NULL DEFAULT 1, created_at TEXT NOT NULL DEFAULT(strftime('%Y-%m-%dT%H:%M:%fZ','now')));"
"CREATE TABLE IF NOT EXISTS sessions(token_hash TEXT PRIMARY KEY,user_id INTEGER REFERENCES users(id),csrf TEXT NOT NULL, expires_at REAL NOT NULL);"
"CREATE TABLE IF NOT EXISTS reports(id INTEGER PRIMARY KEY,user_id INTEGER NOT NULL REFERENCES users(id),target_type TEXT NOT NULL CHECK(target_type IN ('phone','url','bank_account')),target TEXT NOT NULL,description TEXT NOT NULL,status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending','approved','rejected')),admin_note TEXT NOT NULL DEFAULT '',version INTEGER NOT NULL DEFAULT 1,deleted INTEGER NOT NULL DEFAULT 0,created_at TEXT NOT NULL DEFAULT(strftime('%Y-%m-%dT%H:%M:%fZ','now')),updated_at TEXT NOT NULL DEFAULT(strftime('%Y-%m-%dT%H:%M:%fZ','now')));"
"CREATE UNIQUE INDEX IF NOT EXISTS one_report_per_user_target ON reports(user_id,target_type,target) WHERE deleted=0;"
"CREATE INDEX IF NOT EXISTS report_lookup ON reports(target_type,target,status,deleted);"
"CREATE TABLE IF NOT EXISTS checks(id INTEGER PRIMARY KEY,user_id INTEGER NOT NULL REFERENCES users(id),input_text TEXT NOT NULL,result_json TEXT NOT NULL,alert INTEGER NOT NULL,created_at TEXT NOT NULL DEFAULT(strftime('%Y-%m-%dT%H:%M:%fZ','now')));"
"CREATE INDEX IF NOT EXISTS check_user ON checks(user_id,created_at);"
"CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY,user_id INTEGER,action TEXT NOT NULL,object_id INTEGER,detail TEXT NOT NULL DEFAULT '',created_at TEXT NOT NULL DEFAULT(strftime('%Y-%m-%dT%H:%M:%fZ','now')));"
)

def initialize(path):
    if DATABASE_URL:
        if psycopg is None: raise RuntimeError("Thiếu psycopg; hãy cài requirements.txt đã cập nhật.")
        with connection() as db:
            for statement in POSTGRES_SCHEMA: db.execute(statement)
        return
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with connection(path) as db:
        db.execute("PRAGMA journal_mode=WAL")
        db.executescript(SCHEMA)
        row = db.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='reports'").fetchone()
        if row and "'bank_account'" not in (row["sql"] or ''):
            db.execute("""CREATE TABLE reports_new(
                id INTEGER PRIMARY KEY,user_id INTEGER NOT NULL REFERENCES users(id),
                target_type TEXT NOT NULL CHECK(target_type IN ('phone','url','bank_account')),
                target TEXT NOT NULL,description TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending','approved','rejected')),
                admin_note TEXT NOT NULL DEFAULT '',version INTEGER NOT NULL DEFAULT 1,
                deleted INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT(strftime('%Y-%m-%dT%H:%M:%fZ','now')),
                updated_at TEXT NOT NULL DEFAULT(strftime('%Y-%m-%dT%H:%M:%fZ','now'))
            )""")
            db.execute("""INSERT INTO reports_new
                (id,user_id,target_type,target,description,status,admin_note,version,deleted,created_at,updated_at)
                SELECT id,user_id,target_type,target,description,status,admin_note,version,deleted,created_at,updated_at FROM reports""")
            db.execute("DROP TABLE reports")
            db.execute("ALTER TABLE reports_new RENAME TO reports")
        db.execute("CREATE UNIQUE INDEX IF NOT EXISTS one_report_per_user_target ON reports(user_id,target_type,target) WHERE deleted=0")
        db.execute("CREATE INDEX IF NOT EXISTS report_lookup ON reports(target_type,target,status,deleted)")
