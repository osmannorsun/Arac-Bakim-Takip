from datetime import date

import pytest

from src.exceptions import ValidationError
from src.validators import normalize_plate, parse_date, validate_maintenance, validate_vehicle

TODAY = date(2026, 6, 1)


def test_normalize_plate():
    assert normalize_plate(" 34 abc 123 ") == "34ABC123"


def test_valid_vehicle():
    d = validate_vehicle("34 abc 123", " Toyota ", "Corolla", "2018", "85000", today=TODAY)
    assert d == {"plate": "34ABC123", "brand": "Toyota", "model": "Corolla",
                 "year": 2018, "km": 85000}


@pytest.mark.parametrize("plate", ["", "ABC123", "99ABC123", "34ÇĞ123", "34A1"])
def test_invalid_plate(plate):
    with pytest.raises(ValidationError):
        validate_vehicle(plate, "A", "B", 2020, 0, today=TODAY)


def test_vehicle_collects_all_errors():
    with pytest.raises(ValidationError) as exc:
        validate_vehicle("", "", "", "abc", -5, today=TODAY)
    assert len(exc.value.errors) >= 5


def test_year_and_km_bounds():
    with pytest.raises(ValidationError):
        validate_vehicle("34ABC123", "A", "B", 1900, 0, today=TODAY)
    with pytest.raises(ValidationError):
        validate_vehicle("34ABC123", "A", "B", 2020, -1, today=TODAY)
    with pytest.raises(ValidationError):
        validate_vehicle("34ABC123", "A", "B", 2020, 1.5, today=TODAY)


def test_parse_date():
    assert parse_date("2026-01-31") == date(2026, 1, 31)
    with pytest.raises(ValidationError):
        parse_date("31/01/2026")
    with pytest.raises(ValidationError):
        parse_date("2026-02-30")


def test_valid_maintenance():
    d = validate_maintenance("Yağ Değişimi", "2026-05-01", 90000, 1500.5,
                             next_date="2026-11-01", next_km=100000, today=TODAY)
    assert d["next_maintenance_km"] == 100000 and d["cost"] == 1500.5


def test_maintenance_future_date_rejected():
    with pytest.raises(ValidationError):
        validate_maintenance("Yağ", "2026-12-01", 1, 0, today=TODAY)


def test_maintenance_negative_cost_and_km():
    with pytest.raises(ValidationError) as exc:
        validate_maintenance("Yağ", "2026-05-01", -1, -10, today=TODAY)
    assert len(exc.value.errors) == 2


def test_next_before_current_rejected():
    with pytest.raises(ValidationError):
        validate_maintenance("Yağ", "2026-05-01", 100, 0, next_date="2026-04-01", today=TODAY)
    with pytest.raises(ValidationError):
        validate_maintenance("Yağ", "2026-05-01", 100, 0, next_km=100, today=TODAY)
