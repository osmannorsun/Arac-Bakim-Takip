import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.database import init_db  # noqa: E402


@pytest.fixture
def db(tmp_path):
    path = tmp_path / "test.db"
    init_db(path)
    return path


@pytest.fixture
def vehicle_id(db):
    from src.vehicle_service import add_vehicle
    return add_vehicle("34 ABC 123", "Toyota", "Corolla", 2018, 85000, db_path=db)
