"""Loglama (Kart #20): konsol (cloud logları) + dönen dosya (logs/app.log).

Konsol (stdout) çıktısı Render/Docker log ekranında görünür; dosya logu yerelde ve
konteyner çalıştığı sürece logs/app.log içinde tutulur (Render'da disk geçicidir).
"""
import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path

from src import config

_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
_configured = False


def setup_logging(log_dir=None, level=None, force=False) -> None:
    """Kök logger'ı bir kez yapılandırır (Streamlit yeniden çalıştırmalarında tekrarlamaz).

    log_dir/level verilmezse config'teki değerler kullanılır; force=True önceki
    yapılandırmayı kaldırıp yeniden kurar (testler için).
    """
    global _configured
    if _configured and not force:
        return
    root = logging.getLogger("arac")
    for handler in list(root.handlers):
        root.removeHandler(handler)
        handler.close()
    log_dir = log_dir or config.LOG_DIR
    root.setLevel(getattr(logging, str(level or config.LOG_LEVEL).upper(), logging.INFO))
    root.propagate = False

    formatter = logging.Formatter(_FORMAT)
    console = logging.StreamHandler(sys.stdout)
    console.setFormatter(formatter)
    root.addHandler(console)

    try:
        Path(log_dir).mkdir(parents=True, exist_ok=True)
        file_handler = RotatingFileHandler(
            Path(log_dir) / "app.log",
            maxBytes=1_000_000,
            backupCount=3,
            encoding="utf-8",
        )
        file_handler.setFormatter(formatter)
        root.addHandler(file_handler)
    except OSError:  # salt-okunur dosya sistemi vb.
        root.warning("Dosya logu açılamadı, yalnızca konsol logu kullanılacak.")
    _configured = True


def get_logger(name: str) -> logging.Logger:
    """'arac.<name>' adlı alt logger'ı döndürür (kök yapılandırmayı devralır)."""
    return logging.getLogger(f"arac.{name}")
