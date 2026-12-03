from datetime import date

import pytest

from src import maintenance_service as ms
from src import vehicle_service as vs
from src.exceptions import NotFoundError, ValidationError

TODAY = date(2026, 6, 1)


def add(db, vid, mtype="Yağ Değişimi", d="2026-01-10", km=86000, cost=1000, **kw):
    return ms.add_maintenance(vid, mtype, d, km, cost, db_path=db, today=TODAY, **kw)


def test_add_and_history_sorted_desc(db, vehicle_id):
    add(db, vehicle_id, d="2026-01-10")
    add(db, vehicle_id, "Fren Bakımı", d="2026-03-10", km=87000)
    hist = ms.get_vehicle_history(vehicle_id, db_path=db)
    assert [h["maintenance_date"] for h in hist] == ["2026-03-10", "2026-01-10"]
    assert hist[0]["plate"] == "34ABC123"


def test_unknown_vehicle(db):
    with pytest.raises(NotFoundError):
        add(db, 999)


def test_invalid_record_not_saved(db, vehicle_id):
    with pytest.raises(ValidationError):
        add(db, vehicle_id, d="2030-01-01")
    assert ms.list_maintenance(db_path=db) == []


def test_vehicle_km_updated_but_never_decreases(db, vehicle_id):
    add(db, vehicle_id, km=90000)
    assert vs.get_vehicle(vehicle_id, db_path=db)["km"] == 90000
    add(db, vehicle_id, "Fren Bakımı", d="2025-01-01", km=50000)
    assert vs.get_vehicle(vehicle_id, db_path=db)["km"] == 90000


def test_total_cost(db, vehicle_id):
    v2 = vs.add_vehicle("06XY789", "Ford", "Focus", 2015, 2000, db_path=db)
    add(db, vehicle_id, cost=1000.5)
    add(db, vehicle_id, "Fren Bakımı", cost=500)
    add(db, v2, km=3000, cost=250)
    assert ms.total_cost(vehicle_id, db_path=db) == 1500.5
    assert ms.total_cost(db_path=db) == 1750.5


def test_cascade_delete(db, vehicle_id):
    add(db, vehicle_id)
    vs.delete_vehicle(vehicle_id, db_path=db)
    assert ms.list_maintenance(db_path=db) == []


def test_delete_record(db, vehicle_id):
    rid = add(db, vehicle_id)
    ms.delete_maintenance(rid, db_path=db)
    assert ms.list_maintenance(db_path=db) == []
