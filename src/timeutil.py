"""Saat dilimi (Kart #21 regresyonunda bulunan hata).

SQLite datetime('now') UTC yazar; Render sunucusu da UTC çalışır. Kullanıcıya gösterilen
zaman damgaları yerel saate çevrilir. Saat dilimi ARAC_TZ ortam değişkeninden okunur
(varsayılan Europe/Istanbul); saat dilimi veritabanı (tzdata) yoksa sabit UTC+3 kullanılır.
"""
import os
from datetime import datetime, timedelta, timezone

DEFAULT_TZ = "Europe/Istanbul"
FALLBACK = timezone(timedelta(hours=3), "UTC+03:00")
FORMAT = "%Y-%m-%d %H:%M:%S"


def local_zone(environ=None):
    """Yerel saat dilimini döndürür; bulunamazsa sabit UTC+3."""
    name = ((environ if environ is not None else os.environ).get("ARAC_TZ") or DEFAULT_TZ)
    try:
        from zoneinfo import ZoneInfo
        return ZoneInfo(name)
    except Exception:  # noqa: BLE001 - tzdata yoksa ya da ad geçersizse
        return FALLBACK


def to_local(text, zone=None):
    """'YYYY-MM-DD HH:MM:SS' UTC metnini yerel saate çevirir; boşsa None, bozuksa aynen döner."""
    if not text:
        return None
    try:
        moment = datetime.strptime(str(text)[:19], FORMAT)
    except ValueError:
        return text
    zone = zone or local_zone()
    return moment.replace(tzinfo=timezone.utc).astimezone(zone).strftime(FORMAT)
