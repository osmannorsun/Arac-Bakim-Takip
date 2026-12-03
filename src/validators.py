"""Girdi doğrulama (Kart #12, NFR-04). Tüm hataları toplayıp tek seferde fırlatır."""
import re
from datetime import date, datetime

from src.exceptions import ValidationError

# Türk plaka formatı: 2 rakam (il kodu) + 1-3 harf + 2-4 rakam. Örn: 34ABC123
PLATE_RE = re.compile(r"^(0[1-9]|[1-7][0-9]|8[01])[A-Z]{1,3}[0-9]{2,4}$")
MIN_YEAR = 1950
MAX_KM = 3_000_000


def normalize_plate(plate) -> str:
    return re.sub(r"\s+", "", str(plate or "")).upper()


def parse_date(value, field="Tarih"):
    """date / datetime / 'YYYY-MM-DD' kabul eder; geçersizse ValidationError."""
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    try:
        return datetime.strptime(str(value).strip(), "%Y-%m-%d").date()
    except (ValueError, TypeError):
        raise ValidationError(f"{field} geçersiz (beklenen biçim: YYYY-AA-GG).")


def _to_int(value, field, errors, minimum=0, maximum=None):
    if value is None or str(value).strip() == "":
        errors.append(f"{field} zorunludur.")
        return None
    try:
        number = float(value)
        if number != int(number):
            raise ValueError
        number = int(number)
    except (ValueError, TypeError):
        errors.append(f"{field} tam sayı olmalıdır.")
        return None
    if number < minimum:
        errors.append(f"{field} {minimum} veya daha büyük olmalıdır.")
        return None
    if maximum is not None and number > maximum:
        errors.append(f"{field} en fazla {maximum} olabilir.")
        return None
    return number


def validate_vehicle(plate, brand, model, year, km, today=None) -> dict:
    today = today or date.today()
    errors = []

    plate_n = normalize_plate(plate)
    if not plate_n:
        errors.append("Plaka zorunludur.")
    elif not PLATE_RE.match(plate_n):
        errors.append("Plaka geçersiz (örnek: 34ABC123, Türkçe karakter kullanmayın).")

    brand_n = str(brand or "").strip()
    model_n = str(model or "").strip()
    if not brand_n:
        errors.append("Marka zorunludur.")
    if not model_n:
        errors.append("Model zorunludur.")

    year_n = _to_int(year, "Üretim yılı", errors, minimum=MIN_YEAR, maximum=today.year + 1)
    km_n = _to_int(km, "Kilometre", errors, minimum=0, maximum=MAX_KM)

    if errors:
        raise ValidationError(errors)
    return {"plate": plate_n, "brand": brand_n, "model": model_n, "year": year_n, "km": km_n}


def validate_maintenance(maintenance_type, maintenance_date, km, cost,
                         service_provider=None, notes=None,
                         next_date=None, next_km=None, today=None) -> dict:
    today = today or date.today()
    errors = []

    type_n = str(maintenance_type or "").strip()
    if not type_n:
        errors.append("Bakım türü zorunludur.")

    m_date = None
    try:
        m_date = parse_date(maintenance_date, "Bakım tarihi")
        if m_date > today:
            errors.append("Bakım tarihi gelecekte olamaz.")
    except ValidationError as exc:
        errors.extend(exc.errors)

    km_n = _to_int(km, "Bakım kilometresi", errors, minimum=0, maximum=MAX_KM)

    try:
        cost_n = float(cost if cost not in (None, "") else 0)
        if cost_n < 0:
            errors.append("Maliyet negatif olamaz.")
    except (ValueError, TypeError):
        errors.append("Maliyet sayı olmalıdır.")
        cost_n = None

    n_date = None
    if next_date not in (None, ""):
        try:
            n_date = parse_date(next_date, "Sonraki bakım tarihi")
            if m_date and n_date < m_date:
                errors.append("Sonraki bakım tarihi, bakım tarihinden önce olamaz.")
        except ValidationError as exc:
            errors.extend(exc.errors)

    n_km = None
    if next_km not in (None, "", 0):
        n_km = _to_int(next_km, "Sonraki bakım kilometresi", errors, minimum=0, maximum=MAX_KM)
        if n_km is not None and km_n is not None and n_km <= km_n:
            errors.append("Sonraki bakım kilometresi, bakım kilometresinden büyük olmalıdır.")

    if errors:
        raise ValidationError(errors)
    return {
        "maintenance_type": type_n,
        "maintenance_date": m_date.isoformat(),
        "km": km_n,
        "cost": round(cost_n, 2),
        "service_provider": (str(service_provider).strip() or None) if service_provider else None,
        "notes": (str(notes).strip() or None) if notes else None,
        "next_maintenance_date": n_date.isoformat() if n_date else None,
        "next_maintenance_km": n_km,
    }
