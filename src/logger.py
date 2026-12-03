"""Loglama (Kart #20): konsol (cloud logları) + dönen dosya (logs/app.log)."""
import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path

from src import config

_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
_configured = False


def setup_logging() -> None:
    """Kök logger'ı bir kez yapılandırır (Streamlit yeniden çalıştırmalarında tekrarlamaz)."""
    global _configured
    if _configured:
        return
    root = logging.getLogger("arac")
    root.setLevel(getattr(logging, config.LOG_LEVEL, logging.INFO))
    root.propagate = False

    formatter = logging.Formatter(_FORMAT)
    console = logging.StreamHandler(sys.stdout)
    console.setFormatter(formatter)
    root.addHandler(console)

    try:
        Path(config.LOG_DIR).mkdir(parents=True, exist_ok=True)
        file_handler = RotatingFileHandler(
            Path(config.LOG_DIR) / "app.log",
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
    return logging.getLogger(f"arac.{name}")
