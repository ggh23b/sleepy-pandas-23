import sqlite3
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "todo.db"
MIGRATIONS_DIR = ROOT / "migrations"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@contextmanager
def connection():
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def _run_sql_file(conn: sqlite3.Connection, name: str) -> None:
    sql = (MIGRATIONS_DIR / name).read_text()
    conn.executescript(sql)


def init_db() -> None:
    with connection() as conn:
        exists = conn.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='tasks'"
        ).fetchone()
        if not exists:
            _run_sql_file(conn, "initial.sql")
            _run_sql_file(conn, "seed.sql")
