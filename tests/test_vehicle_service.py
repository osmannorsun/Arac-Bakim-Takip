import pytest

from src import vehicle_service as vs
from src.exceptions import DuplicateError, NotFoundError, ValidationError


def test_add_and_list(db):
    vs.add_vehicle("34ABC123", "Toyota", "Corolla", 2018, 1000, db_path=db)
    vs.add_vehicle("06XY789", "Ford", "Focus", 2015, 2000, db_path=db)
    plates = [v["plate"] for v in vs.list_vehicles(db_path=db)]
    assert plates == ["06XY789", "34ABC123"]


def test_duplicate_plate(db, vehicle_id):
    with pytest.raises(DuplicateError):
        vs.add_vehicle("34abc123", "X", "Y", 2020, 0, db_path=db)


def test_invalid_input_not_saved(db):
    with pytest.raises(ValidationError):
        vs.add_vehicle("", "", "", 2020, 0, db_path=db)
    assert vs.list_vehicles(db_path=db) == []


def test_get_not_found(db):
    with pytest.raises(NotFoundError):
        vs.get_vehicle(999, db_path=db)


def test_update(db, vehicle_id):
    vs.update_vehicle(vehicle_id, "34ABC123", "Toyota", "Auris", 2019, 90000, db_path=db)
    v = vs.get_vehicle(vehicle_id, db_path=db)
    assert (v["model"], v["year"], v["km"]) == ("Auris", 2019, 90000)


def test_update_to_existing_plate_fails(db, vehicle_id):
    other = vs.add_vehicle("06XY789", "Ford", "Focus", 2015, 2000, db_path=db)
    with pytest.raises(DuplicateError):
        vs.update_vehicle(other, "34ABC123", "Ford", "Focus", 2015, 2000, db_path=db)


def test_delete(db, vehicle_id):
    vs.delete_vehicle(vehicle_id, db_path=db)
    assert vs.list_vehicles(db_path=db) == []
    with pytest.raises(NotFoundError):
        vs.delete_vehicle(vehicle_id, db_path=db)
