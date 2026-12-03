"""Dashboard istatistikleri (FR-11; Kart #10) - veriler SQLite'tan dinamik alınır."""
from src.database import get_connection
from src.reminder_service import get_reminders


def get_stats(today=None, db_path=None) -> dict:
    with get_connection(db_path) as conn:
        vehicle_count = conn.execute("SELECT COUNT(*) FROM vehicles").fetchone()[0]
        record_count = conn.execute("SELECT COUNT(*) FROM maintenance_records").fetchone()[0]
        total = conn.execute(
            "SELECT COALESCE(SUM(cost),0) FROM maintenance_records").fetchone()[0]
        by_vehicle = conn.execute(
            """SELECT v.plate AS plate, COALESCE(SUM(m.cost),0) AS cost
               FROM vehicles v LEFT JOIN maintenance_records m ON m.vehicle_id = v.id
               GROUP BY v.id ORDER BY cost DESC""").fetchall()
        by_type = conn.execute(
            """SELECT maintenance_type AS type, COUNT(*) AS count, SUM(cost) AS cost
               FROM maintenance_records GROUP BY maintenance_type ORDER BY cost DESC""").fetchall()
        by_month = conn.execute(
            """SELECT substr(maintenance_date,1,7) AS month, SUM(cost) AS cost
               FROM maintenance_records GROUP BY month ORDER BY month""").fetchall()

    reminders = get_reminders(today=today, db_path=db_path)
    return {
        "vehicle_count": vehicle_count,
        "record_count": record_count,
        "total_cost": round(float(total), 2),
        "upcoming_count": len(reminders["upcoming"]),
        "overdue_count": len(reminders["overdue"]),
        "cost_by_vehicle": [dict(r) for r in by_vehicle],
        "cost_by_type": [dict(r) for r in by_type],
        "cost_by_month": [dict(r) for r in by_month],
    }
