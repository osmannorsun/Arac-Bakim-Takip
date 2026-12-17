"""SQLite bağlantısı ve şema (Kart #3, NFR-03)."""
import sqlite3
from contextlib import contextmanager
from pathlib import Path

from src import config
from src.logger import get_logger

log = get_logger("database")

SCHEMA = """
CREATE TABLE IF NOT EXISTS vehicles (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    plate       TEXT    NOT NULL UNIQUE,
    brand       TEXT    NOT NULL,
    model       TEXT    NOT NULL,
    year        INTEGER NOT NULL,
    km          INTEGER NOT NULL DEFAULT 0,
    created_at  TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS maintenance_records (
    id                    INTEGER PRIMARY KEY AUTOINCREMENT,
    vehicle_id            INTEGER NOT NULL
                          REFERENCES vehicles(id) ON DELETE CASCADE,
    maintenance_type      TEXT    NOT NULL,
    maintenance_date      TEXT    NOT NULL,
    km                    INTEGER NOT NULL,
    cost                  REAL    NOT NULL DEFAULT 0,
    service_provider      TEXT,
    notes                 TEXT,
    next_maintenance_date TEXT,
    next_maintenance_km   INTEGER,
    created_at            TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_maint_vehicle ON maintenance_records(vehicle_id);
CREATE INDEX IF NOT EXISTS idx_maint_date    ON maintenance_records(maintenance_date);
"""


@contextmanager
def get_connection(db_path=None):
    """Her işlem için kısa ömürlü bağlantı; başarıda commit, hatada rollback."""
    path = str(db_path or config.DB_PATH)
    if path != ":memory:":
        Path(path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except sqlite3.IntegrityError:
        conn.rollback()      # beklenen durum (ör. mükerrer plaka); çağıran taraf loglar
        raise
    except sqlite3.Error:
        conn.rollback()
        log.exception("Veritabanı hatası (%s)", path)      # Kart #20
        raise
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(db_path=None) -> None:
    """Tabloları oluşturur (idempotent)."""
    with get_connection(db_path) as conn:
        conn.executescript(SCHEMA)
    log.info("Veritabanı hazır: %s", db_path or config.DB_PATH)
