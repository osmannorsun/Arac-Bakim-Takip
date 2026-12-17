"""Uygulama yapılandırması. Ortam değişkenleri ile geçersiz kılınabilir (Docker/Cloud)."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = os.environ.get("ARAC_DB_PATH", str(BASE_DIR / "data" / "arac_bakim.db"))
LOG_DIR = os.environ.get("ARAC_LOG_DIR", str(BASE_DIR / "logs"))
LOG_LEVEL = os.environ.get("ARAC_LOG_LEVEL", "INFO").upper()
TRUE_VALUES = ("1", "true", "yes", "on", "evet")


def seed_demo_enabled(environ=None) -> bool:
    """ARAC_SEED_DEMO açık mı? (Kart #18) Çağrı anında okunur; varsayılan kapalı."""
    env = os.environ if environ is None else environ
    return str(env.get("ARAC_SEED_DEMO", "")).strip().lower() in TRUE_VALUES


# Hatırlatma eşikleri
UPCOMING_DAYS_DEFAULT = 30      # tarih bazlı "yaklaşan" penceresi (gün)
UPCOMING_KM_DEFAULT = 1000      # km bazlı "yaklaşan" penceresi (km)

MAINTENANCE_TYPES = [
    "Periyodik Bakım",
    "Yağ Değişimi",
    "Lastik Değişimi",
    "Fren Bakımı",
    "Akü Değişimi",
    "Muayene",
    "Sigorta/Kasko",
    "Arıza Onarımı",
    "Diğer",
]
