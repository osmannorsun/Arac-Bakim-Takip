"""Bulut dağıtımı yapılandırması (Kart #18): render.yaml, demo verisi, Render benzeri açılış.

TC-28 ... TC-37. Bu testler Render'a gerçekten dağıtım YAPMAZ; yapılandırmanın tutarlı
olduğunu ve uygulamanın Render'ın vereceği ortam değişkenleriyle açıldığını yerelde kanıtlar.
Canlı dağıtım Kart #19'da elle doğrulanır.
"""
import os
import re
import shutil
import signal
import sqlite3
import subprocess
import sys
from datetime import date
from pathlib import Path

import pytest
import yaml

from src import config
from src.maintenance_service import list_maintenance
from src.reminder_service import get_reminders
from src.seed import DEMO_MAINTENANCE, DEMO_VEHICLES, is_empty, seed_demo
from src.vehicle_service import list_vehicles
from tests import helpers_docker as dk

ROOT = Path(__file__).resolve().parent.parent
TODAY = date(2026, 12, 17)


@pytest.fixture(scope="module")
def service():
    data = yaml.safe_load((ROOT / "render.yaml").read_text(encoding="utf-8"))
    assert isinstance(data, dict) and len(data["services"]) == 1
    return data["services"][0]


def _env_map(service):
    return {item["key"]: str(item["value"]) for item in service.get("envVars", [])}


# ---------- render.yaml ----------
def test_tc28_render_service_is_docker_web_with_health_path(service):
    """TC-28: render.yaml tek bir Docker web servisi tanımlar; sağlık yolu Dockerfile ile aynı."""
    assert service["type"] == "web" and service["runtime"] == "docker"
    assert service["plan"] == "free"
    assert service["healthCheckPath"] == dk.healthcheck_path(dk.load_instructions())
    assert service["healthCheckPath"] == "/_stcore/health"


def test_tc29_render_env_vars_are_known_to_config(service):
    """TC-29: render.yaml'daki her ARAC_* değişkenini uygulama okuyor (yazım hatası yok)."""
    read_by_app = set(re.findall(r'"(ARAC_[A-Z_]+)"', (ROOT / "src" / "config.py").read_text(
        encoding="utf-8")))
    env = _env_map(service)
    assert set(env) <= read_by_app, set(env) - read_by_app
    assert {"ARAC_DB_PATH", "ARAC_LOG_DIR", "ARAC_SEED_DEMO"} <= set(env)


def test_tc30_render_paths_match_dockerfile(service):
    """TC-30: veritabanı ve log yolları Dockerfile'daki klasörlerle aynı (appuser yazabilir)."""
    docker_env = dk.env_vars(dk.load_instructions())
    env = _env_map(service)
    assert env["ARAC_DB_PATH"] == docker_env["ARAC_DB_PATH"]
    assert env["ARAC_LOG_DIR"] == docker_env["ARAC_LOG_DIR"]
    assert env["ARAC_SEED_DEMO"] == "1"


def test_tc31_port_comes_from_platform(service):
    """TC-31: PORT render.yaml'da sabitlenmez; Render'ın verdiği $PORT CMD'de kullanılır."""
    assert "PORT" not in _env_map(service)
    assert "--server.port=${PORT}" in " ".join(dk.cmd_argv(dk.load_instructions()))


# ---------- demo verisi ----------
@pytest.mark.parametrize("value,expected", [
    (None, False), ("", False), ("0", False), ("hayır", False),
    ("1", True), ("true", True), (" EVET ", True),
])
def test_tc32_seed_flag_parsing(value, expected):
    """TC-32: ARAC_SEED_DEMO yalnızca açıkça açıldığında devreye girer (varsayılan kapalı)."""
    env = {} if value is None else {"ARAC_SEED_DEMO": value}
    assert config.seed_demo_enabled(env) is expected


def test_tc33_seed_loads_once_into_empty_db(db):
    """TC-33: boş veritabanına demo verisi yüklenir; ikinci çağrı kayıt çoğaltmaz."""
    assert is_empty(db)
    assert seed_demo(db_path=db, today=TODAY) is True
    assert len(list_vehicles(db_path=db)) == len(DEMO_VEHICLES) == 3
    assert len(list_maintenance(db_path=db)) == len(DEMO_MAINTENANCE) == 5
    assert seed_demo(db_path=db, today=TODAY) is False
    assert len(list_vehicles(db_path=db)) == 3 and len(list_maintenance(db_path=db)) == 5


def test_tc34_seed_never_touches_existing_data(db, vehicle_id):
    """TC-34: kullanıcı verisi varsa demo verisi eklenmez (gerçek kayıtlar karışmaz)."""
    assert seed_demo(db_path=db, today=TODAY) is False
    assert [v["id"] for v in list_vehicles(db_path=db)] == [vehicle_id]


def test_tc35_seed_shows_overdue_and_upcoming_reminders(db):
    """TC-35: demo verisi bugüne göre üretilir; hatırlatmada gecikmiş ve yaklaşan görünür."""
    seed_demo(db_path=db, today=TODAY)
    rem = get_reminders(today=TODAY, db_path=db)
    overdue = {(r["plate"], r["maintenance_type"]) for r in rem["overdue"]}
    upcoming = {(r["plate"], r["maintenance_type"]) for r in rem["upcoming"]}
    assert overdue == {("06DEF456", "Yağ Değişimi")}
    assert upcoming == {("34ABC123", "Periyodik Bakım"), ("06DEF456", "Muayene")}


def test_tc36_app_bootstrap_seeds_only_when_enabled(tmp_path, monkeypatch):
    """TC-36: app.py açılışı ARAC_SEED_DEMO=1 ise demo verisini yükler, değilse boş açar."""
    pytest.importorskip("streamlit")
    import streamlit as st
    from streamlit.testing.v1 import AppTest

    for flag, expected in (("0", 0), ("1", 3)):
        db_file = tmp_path / f"app_{flag}.db"
        monkeypatch.setattr(config, "DB_PATH", str(db_file))
        monkeypatch.setenv("ARAC_SEED_DEMO", flag)
        st.cache_resource.clear()             # _bootstrap her senaryoda yeniden çalışsın
        at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
        assert not at.exception
        con = sqlite3.connect(db_file)
        try:
            assert con.execute("SELECT COUNT(*) FROM vehicles").fetchone()[0] == expected
        finally:
            con.close()
    st.cache_resource.clear()


@pytest.mark.skipif(sys.platform == "win32" or shutil.which("sh") is None,
                    reason="Bu test POSIX 'sh' gerektirir (Linux/macOS/CI).")
def test_tc37_starts_with_render_environment(tmp_path, service):
    """TC-37: Dockerfile CMD'si render.yaml ortamıyla ve platformun verdiği PORT ile açılır.

    Docker KULLANMAZ: komut yerel süreç olarak çalışır; yollar geçici klasöre çevrilir.
    """
    pytest.importorskip("streamlit")
    from tests.test_container_runtime import _env, _free_port, _wait_healthy

    port = _free_port()
    env = _env(tmp_path, port)
    env.update({k: v for k, v in _env_map(service).items()
                if k not in ("ARAC_DB_PATH", "ARAC_LOG_DIR")})
    log_path = tmp_path / "render_like.log"
    with open(log_path, "wb") as log:
        proc = subprocess.Popen(dk.cmd_argv(dk.load_instructions()), cwd=dk.ROOT, env=env,
                                stdout=log, stderr=log, start_new_session=True)
    try:
        assert _wait_healthy(port, proc, log_path) == (200, "ok")
        assert env["ARAC_SEED_DEMO"] == "1" and env["PORT"] == str(port)
    finally:
        if proc.poll() is None:
            os.killpg(proc.pid, signal.SIGTERM)
        proc.wait(timeout=15)
