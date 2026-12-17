"""Loglama ve izleme (Kart #20). TC-38 ... TC-45.

Konsol (stdout) logu Render/Docker log ekranında görünen kanaldır; dosya logu logs/app.log.
Render panelindeki log ekranı bu testlerle DEĞİL, canlı dağıtımda elle doğrulanır.
"""
import logging
import sqlite3

import pytest

from src import logger as logger_mod
from src.database import get_connection
from src.exceptions import DuplicateError, NotFoundError, ValidationError
from src.maintenance_service import add_maintenance, delete_maintenance
from src.vehicle_service import add_vehicle, delete_vehicle, update_vehicle


def _reset():
    root = logging.getLogger("arac")
    for handler in list(root.handlers):
        root.removeHandler(handler)
        handler.close()
    logger_mod._configured = False


@pytest.fixture
def logs(tmp_path):
    """Logları geçici klasöre DEBUG seviyesinde yönlendirir; app.log okuyucusu döner."""
    _reset()
    logger_mod.setup_logging(log_dir=tmp_path / "logs", level="DEBUG", force=True)
    path = tmp_path / "logs" / "app.log"

    def read():
        for handler in logging.getLogger("arac").handlers:
            handler.flush()
        return path.read_text(encoding="utf-8") if path.exists() else ""
    yield read
    _reset()


def test_tc38_logs_go_to_console_and_file(tmp_path, capsys):
    """TC-38: aynı kayıt hem konsola (cloud log) hem logs/app.log'a, zaman ve seviyeyle yazılır."""
    _reset()
    logger_mod.setup_logging(log_dir=tmp_path, level="INFO", force=True)
    logger_mod.get_logger("test").info("Deneme kaydı")
    for handler in logging.getLogger("arac").handlers:
        handler.flush()
    console = capsys.readouterr().out
    text = (tmp_path / "app.log").read_text(encoding="utf-8")
    for out in (console, text):
        assert "| INFO     | arac.test | Deneme kaydı" in out
        assert out[:4].isdigit()                       # zaman damgasıyla başlar
    _reset()


def test_tc39_level_filters_and_setup_is_idempotent(tmp_path):
    """TC-39: seviye filtresi çalışır; tekrar çağrı handler çoğaltmaz (Streamlit rerun)."""
    _reset()
    logger_mod.setup_logging(log_dir=tmp_path, level="WARNING", force=True)
    logger_mod.setup_logging(log_dir=tmp_path, level="DEBUG")      # force yok: etkisiz
    root = logging.getLogger("arac")
    assert len(root.handlers) == 2 and root.level == logging.WARNING
    logger_mod.get_logger("x").info("gizli")
    logger_mod.get_logger("x").warning("görünür")
    for handler in root.handlers:
        handler.flush()
    text = (tmp_path / "app.log").read_text(encoding="utf-8")
    assert "görünür" in text and "gizli" not in text
    _reset()


def test_tc40_unwritable_log_dir_falls_back_to_console(tmp_path, capsys):
    """TC-40: log klasörü açılamazsa uygulama çökmez, yalnızca konsola yazar ve uyarır."""
    blocker = tmp_path / "dosya"
    blocker.write_text("klasör değil")
    _reset()
    logger_mod.setup_logging(log_dir=blocker / "logs", level="INFO", force=True)
    root = logging.getLogger("arac")
    assert len(root.handlers) == 1
    assert "Dosya logu açılamadı" in capsys.readouterr().out
    _reset()


def test_tc41_important_operations_are_logged(db, logs):
    """TC-41: araç ekleme/güncelleme/silme ve bakım ekleme/silme loglanır."""
    vid = add_vehicle("34 XYZ 99", "Fiat", "Egea", 2021, 1000, db_path=db)
    update_vehicle(vid, "34 XYZ 99", "Fiat", "Egea", 2021, 1500, db_path=db)
    rid = add_maintenance(vid, "Yağ Değişimi", "2026-01-10", 1500, 900, db_path=db)
    delete_maintenance(rid, db_path=db)
    delete_vehicle(vid, db_path=db)
    text = logs()
    for msg in (f"Araç eklendi: id={vid} plaka=34XYZ99", f"Araç güncellendi: id={vid}",
                f"Bakım eklendi: id={rid} araç={vid} tür=Yağ Değişimi",
                f"Bakım kaydı silindi: id={rid}", f"Araç silindi: id={vid}"):
        assert msg in text, msg


def test_tc42_duplicate_plate_logged_on_add_and_update(db, logs, vehicle_id):
    """TC-42: mükerrer plaka hem eklemede hem güncellemede WARNING olarak loglanır."""
    other = add_vehicle("06 AA 11", "Opel", "Astra", 2019, 5000, db_path=db)
    with pytest.raises(DuplicateError):
        add_vehicle("34 ABC 123", "X", "Y", 2020, 1, db_path=db)
    with pytest.raises(DuplicateError):
        update_vehicle(other, "34 ABC 123", "Opel", "Astra", 2019, 5000, db_path=db)
    text = logs()
    assert "WARNING  | arac.vehicle | Mükerrer plaka denemesi: 34ABC123" in text
    assert f"Güncellemede mükerrer plaka: id={other} plaka=34ABC123" in text
    assert "ERROR" not in text                     # beklenen hata, ERROR değil


def test_tc43_database_error_logged_with_traceback(db, logs):
    """TC-43: beklenmeyen veritabanı hatası ERROR + traceback ile loglanır ve yükseltilir."""
    with pytest.raises(sqlite3.OperationalError):
        with get_connection(db) as conn:
            conn.execute("SELECT * FROM olmayan_tablo")
    text = logs()
    assert "ERROR    | arac.database | Veritabanı hatası" in text
    assert "Traceback" in text and "no such table: olmayan_tablo" in text


def test_tc44_ui_errors_are_logged(logs):
    """TC-44: kullanıcıya gösterilen doğrulama/uygulama hataları WARNING, beklenmeyenler ERROR."""
    pytest.importorskip("streamlit")
    from src.ui.common import show_error

    show_error(ValidationError(["Plaka zorunludur.", "Kilometre sayı olmalıdır."]))
    show_error(NotFoundError("Araç bulunamadı (id=9)."))
    try:
        raise RuntimeError("beklenmeyen")
    except RuntimeError as exc:
        show_error(exc)
    text = logs()
    assert "WARNING  | arac.ui | Doğrulama hatası: Plaka zorunludur.; Kilometre" in text
    assert "WARNING  | arac.ui | NotFoundError: Araç bulunamadı (id=9)." in text
    assert "ERROR    | arac.ui | Beklenmeyen hata" in text and "RuntimeError" in text


def test_tc45_demo_seed_is_logged(db, logs):
    """TC-45: demo verisinin yüklenmesi ve atlanması loglanır (canlıda açılış izlenebilir)."""
    from src.seed import seed_demo
    seed_demo(db_path=db)
    seed_demo(db_path=db)
    text = logs()
    assert "Demo verisi yüklendi: 3 araç, 5 bakım kaydı" in text
    assert "Demo verisi atlandı: veritabanında kayıt var" in text
