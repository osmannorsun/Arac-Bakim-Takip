from datetime import date

from src import maintenance_service as ms
from src.reminder_service import get_reminders
from src.stats_service import get_stats

TODAY = date(2026, 6, 1)


def add(db, vid, mtype, d, km=86000, next_date=None, next_km=None, cost=100):
    return ms.add_maintenance(vid, mtype, d, km, cost, next_date=next_date, next_km=next_km,
                              db_path=db, today=TODAY)


def test_upcoming_by_date(db, vehicle_id):
    add(db, vehicle_id, "Muayene", "2025-06-10", next_date="2026-06-20")
    r = get_reminders(days=30, today=TODAY, db_path=db)
    assert len(r["upcoming"]) == 1 and not r["overdue"]
    assert "19 gün" in r["upcoming"][0]["reason"]


def test_overdue_by_date(db, vehicle_id):
    add(db, vehicle_id, "Muayene", "2025-01-10", next_date="2026-05-01")
    r = get_reminders(today=TODAY, db_path=db)
    assert len(r["overdue"]) == 1 and r["overdue"][0]["maintenance_type"] == "Muayene"


def test_far_future_not_listed(db, vehicle_id):
    add(db, vehicle_id, "Muayene", "2026-05-01", next_date="2027-05-01")
    r = get_reminders(days=30, today=TODAY, db_path=db)
    assert not r["overdue"] and not r["upcoming"]


def test_km_based_upcoming(db, vehicle_id):
    # araç km=86000, hedef 86500 -> 500 km kaldı
    add(db, vehicle_id, "Yağ Değişimi", "2026-01-01", km=86000, next_km=86500)
    r = get_reminders(km_threshold=1000, today=TODAY, db_path=db)
    assert len(r["upcoming"]) == 1 and "500 km kaldı" in r["upcoming"][0]["reason"]


def test_km_based_overdue(db, vehicle_id):
    add(db, vehicle_id, "Lastik Değişimi", "2026-03-01", km=86000, next_km=86500)
    # sonraki bakım araç km'sini 90000'e çıkarır -> lastik hedefi (86500) aşıldı
    add(db, vehicle_id, "Fren Bakımı", "2026-04-01", km=90000)
    r = get_reminders(today=TODAY, db_path=db)
    assert [i["maintenance_type"] for i in r["overdue"]] == ["Lastik Değişimi"]
    assert "Km aşıldı" in r["overdue"][0]["reason"]


def test_newer_record_supersedes_old_reminder(db, vehicle_id):
    add(db, vehicle_id, "Muayene", "2024-06-01", next_date="2025-06-01")
    assert len(get_reminders(today=TODAY, db_path=db)["overdue"]) == 1
    add(db, vehicle_id, "Muayene", "2026-05-20", next_date="2028-05-20")
    r = get_reminders(today=TODAY, db_path=db)
    assert not r["overdue"] and not r["upcoming"]


def test_stats(db, vehicle_id):
    add(db, vehicle_id, "Muayene", "2025-01-10", next_date="2026-05-01", cost=300)
    add(db, vehicle_id, "Yağ Değişimi", "2026-05-20", next_date="2026-06-10", cost=700)
    s = get_stats(today=TODAY, db_path=db)
    assert s["vehicle_count"] == 1 and s["record_count"] == 2
    assert s["total_cost"] == 1000 and s["overdue_count"] == 1 and s["upcoming_count"] == 1
    assert s["cost_by_vehicle"][0]["plate"] == "34ABC123"
    assert {m["month"] for m in s["cost_by_month"]} == {"2025-01", "2026-05"}
