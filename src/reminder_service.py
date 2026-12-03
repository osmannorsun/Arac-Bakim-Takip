"""Yaklaşan / gecikmiş bakım hatırlatmaları (FR-08, FR-09; Kart #9).

Kural: her (araç, bakım türü) çifti için EN SON kayıt esas alınır. Böylece aynı bakım
yenilendiğinde eski kaydın tarihi "gecikmiş" olarak kalmaz.
Hem tarih hem km bazlı kontrol yapılır.
"""
from datetime import date, datetime, timedelta

from src import config
from src.database import get_connection


def _latest_per_type(db_path):
    sql = """
    SELECT m.*, v.plate, v.brand, v.model, v.km AS current_km
    FROM maintenance_records m
    JOIN vehicles v ON v.id = m.vehicle_id
    WHERE m.id = (
        SELECT m2.id FROM maintenance_records m2
        WHERE m2.vehicle_id = m.vehicle_id AND m2.maintenance_type = m.maintenance_type
        ORDER BY m2.maintenance_date DESC, m2.id DESC LIMIT 1
    )
    AND (m.next_maintenance_date IS NOT NULL OR m.next_maintenance_km IS NOT NULL)
    """
    with get_connection(db_path) as conn:
        return [dict(r) for r in conn.execute(sql).fetchall()]


def get_reminders(days=config.UPCOMING_DAYS_DEFAULT, km_threshold=config.UPCOMING_KM_DEFAULT,
                  today=None, db_path=None) -> dict:
    """{'overdue': [...], 'upcoming': [...]} döner. Her öğe neden listelendiğini açıklar."""
    today = today or date.today()
    limit = today + timedelta(days=days)
    overdue, upcoming = [], []

    for r in _latest_per_type(db_path):
        status, reasons = None, []

        if r["next_maintenance_date"]:
            nd = datetime.strptime(r["next_maintenance_date"], "%Y-%m-%d").date()
            delta = (nd - today).days
            if nd < today:
                status = "overdue"
                reasons.append(f"Tarih {abs(delta)} gün geçti ({nd.isoformat()})")
            elif nd <= limit:
                status = status or "upcoming"
                reasons.append(f"{delta} gün kaldı ({nd.isoformat()})")

        if r["next_maintenance_km"]:
            remaining = r["next_maintenance_km"] - r["current_km"]
            if remaining <= 0:
                status = "overdue"
                reasons.append(f"Km aşıldı ({-remaining} km)")
            elif remaining <= km_threshold:
                status = status or "upcoming"
                reasons.append(f"{remaining} km kaldı")

        if status:
            item = {
                "vehicle_id": r["vehicle_id"],
                "plate": r["plate"],
                "vehicle": f"{r['brand']} {r['model']}",
                "maintenance_type": r["maintenance_type"],
                "next_maintenance_date": r["next_maintenance_date"],
                "next_maintenance_km": r["next_maintenance_km"],
                "current_km": r["current_km"],
                "status": status,
                "reason": "; ".join(reasons),
            }
            (overdue if status == "overdue" else upcoming).append(item)

    overdue.sort(key=lambda x: x["next_maintenance_date"] or "9999")
    upcoming.sort(key=lambda x: x["next_maintenance_date"] or "9999")
    return {"overdue": overdue, "upcoming": upcoming}
