"""Araç CRUD işlemleri (FR-01..FR-04; Kart #5, #6)."""
import sqlite3

from src.database import get_connection
from src.exceptions import DuplicateError, NotFoundError
from src.logger import get_logger
from src.validators import validate_vehicle

log = get_logger("vehicle")


def add_vehicle(plate, brand, model, year, km, db_path=None) -> int:
    data = validate_vehicle(plate, brand, model, year, km)
    try:
        with get_connection(db_path) as conn:
            cur = conn.execute(
                "INSERT INTO vehicles (plate, brand, model, year, km) VALUES (?,?,?,?,?)",
                (data["plate"], data["brand"], data["model"], data["year"], data["km"]),
            )
            vid = cur.lastrowid
    except sqlite3.IntegrityError:
        log.warning("Mükerrer plaka denemesi: %s", data["plate"])
        raise DuplicateError(f"{data['plate']} plakalı araç zaten kayıtlı.")
    log.info("Araç eklendi: id=%s plaka=%s", vid, data["plate"])
    return vid


def list_vehicles(db_path=None) -> list:
    with get_connection(db_path) as conn:
        rows = conn.execute("SELECT * FROM vehicles ORDER BY plate").fetchall()
    return [dict(r) for r in rows]


def get_vehicle(vehicle_id, db_path=None) -> dict:
    with get_connection(db_path) as conn:
        row = conn.execute("SELECT * FROM vehicles WHERE id = ?", (vehicle_id,)).fetchone()
    if row is None:
        raise NotFoundError(f"Araç bulunamadı (id={vehicle_id}).")
    return dict(row)


def update_vehicle(vehicle_id, plate, brand, model, year, km, db_path=None) -> None:
    get_vehicle(vehicle_id, db_path)
    data = validate_vehicle(plate, brand, model, year, km)
    try:
        with get_connection(db_path) as conn:
            conn.execute(
                "UPDATE vehicles SET plate=?, brand=?, model=?, year=?, km=? WHERE id=?",
                (data["plate"], data["brand"], data["model"], data["year"], data["km"], vehicle_id),
            )
    except sqlite3.IntegrityError:
        log.warning("Güncellemede mükerrer plaka: id=%s plaka=%s", vehicle_id, data["plate"])
        raise DuplicateError(f"{data['plate']} plakalı başka bir araç zaten kayıtlı.")
    log.info("Araç güncellendi: id=%s", vehicle_id)


def delete_vehicle(vehicle_id, db_path=None) -> None:
    """Araç silinince bakım kayıtları da silinir (ON DELETE CASCADE)."""
    get_vehicle(vehicle_id, db_path)
    with get_connection(db_path) as conn:
        conn.execute("DELETE FROM vehicles WHERE id = ?", (vehicle_id,))
    log.info("Araç silindi: id=%s", vehicle_id)
