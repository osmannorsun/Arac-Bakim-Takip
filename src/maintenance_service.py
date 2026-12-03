"""Bakım kayıtları, geçmiş ve maliyet (FR-05, FR-06, FR-07, FR-10; Kart #7, #8)."""
from src.database import get_connection
from src.logger import get_logger
from src.validators import validate_maintenance
from src.vehicle_service import get_vehicle

log = get_logger("maintenance")


def add_maintenance(vehicle_id, maintenance_type, maintenance_date, km, cost=0,
                    service_provider=None, notes=None, next_date=None, next_km=None,
                    db_path=None, today=None) -> int:
    vehicle = get_vehicle(vehicle_id, db_path)  # araç yoksa NotFoundError
    data = validate_maintenance(maintenance_type, maintenance_date, km, cost,
                                service_provider, notes, next_date, next_km, today=today)
    with get_connection(db_path) as conn:
        cur = conn.execute(
            """INSERT INTO maintenance_records
               (vehicle_id, maintenance_type, maintenance_date, km, cost, service_provider,
                notes, next_maintenance_date, next_maintenance_km)
               VALUES (?,?,?,?,?,?,?,?,?)""",
            (vehicle_id, data["maintenance_type"], data["maintenance_date"], data["km"],
             data["cost"], data["service_provider"], data["notes"],
             data["next_maintenance_date"], data["next_maintenance_km"]),
        )
        rid = cur.lastrowid
        # Veri tutarlılığı (Kart #11): aracın güncel km'si geriye gitmez
        if data["km"] > vehicle["km"]:
            conn.execute("UPDATE vehicles SET km = ? WHERE id = ?", (data["km"], vehicle_id))
    log.info("Bakım eklendi: id=%s araç=%s tür=%s", rid, vehicle_id, data["maintenance_type"])
    return rid


def list_maintenance(vehicle_id=None, db_path=None) -> list:
    """Bakım kayıtları, en yeni tarih en üstte. Plaka/marka/model bilgisiyle birlikte."""
    sql = """SELECT m.*, v.plate, v.brand, v.model
             FROM maintenance_records m JOIN vehicles v ON v.id = m.vehicle_id"""
    params = ()
    if vehicle_id is not None:
        sql += " WHERE m.vehicle_id = ?"
        params = (vehicle_id,)
    sql += " ORDER BY m.maintenance_date DESC, m.id DESC"
    with get_connection(db_path) as conn:
        rows = conn.execute(sql, params).fetchall()
    return [dict(r) for r in rows]


def get_vehicle_history(vehicle_id, db_path=None) -> list:
    get_vehicle(vehicle_id, db_path)
    return list_maintenance(vehicle_id, db_path)


def total_cost(vehicle_id=None, db_path=None) -> float:
    sql = "SELECT COALESCE(SUM(cost), 0) FROM maintenance_records"
    params = ()
    if vehicle_id is not None:
        sql += " WHERE vehicle_id = ?"
        params = (vehicle_id,)
    with get_connection(db_path) as conn:
        value = conn.execute(sql, params).fetchone()[0]
    return round(float(value), 2)


def delete_maintenance(record_id, db_path=None) -> None:
    with get_connection(db_path) as conn:
        conn.execute("DELETE FROM maintenance_records WHERE id = ?", (record_id,))
    log.info("Bakım kaydı silindi: id=%s", record_id)
