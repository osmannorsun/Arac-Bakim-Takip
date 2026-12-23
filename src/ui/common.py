"""Ortak UI yardımcıları."""
import pandas as pd
import streamlit as st

from src.exceptions import AppError, ValidationError
from src.logger import get_logger
from src.timeutil import to_local

log = get_logger("ui")


def vehicle_label(v: dict) -> str:
    return f"{v['plate']} - {v['brand']} {v['model']} ({v['year']})"


def show_error(exc: Exception) -> None:
    """Kullanıcıya anlaşılır hata göster (NFR-04); beklenmeyen hataları logla."""
    if isinstance(exc, ValidationError):
        log.warning("Doğrulama hatası: %s", "; ".join(exc.errors))      # Kart #20
        st.error("Lütfen şu hataları düzeltin:\n\n" + "\n".join(f"- {e}" for e in exc.errors))
    elif isinstance(exc, AppError):
        log.warning("%s: %s", type(exc).__name__, exc)
        st.error(str(exc))
    else:
        log.exception("Beklenmeyen hata")
        st.error("Beklenmeyen bir hata oluştu. Lütfen tekrar deneyin.")


def money(value) -> str:
    return f"{value:,.2f} ₺".replace(",", "X").replace(".", ",").replace("X", ".")


EMPTY = "—"


def _display_value(value):
    """Boş değeri "—", tam sayı değerli ondalığı (86900.0) tam sayı (86900) yapar."""
    if value is None or (not isinstance(value, str) and pd.isna(value)):
        return EMPTY
    if isinstance(value, float) and value.is_integer():
        return int(value)
    return value


def display_df(df: pd.DataFrame) -> pd.DataFrame:
    """Boş (None/NaN) hücreleri ekranda "None" yerine "—" gösterecek şekilde doldurur (Kart #21).

    "—" içeren sütun tamamen metne çevrilir: sayı ile metin karışık kalırsa Streamlit tabloyu
    Arrow'a çeviremeyip her gösterimde hata loglar (Render Logs'ta görüldü).
    """
    out = df.astype(object).apply(lambda col: col.map(_display_value))
    for column in out.columns:
        if (out[column] == EMPTY).any():
            out[column] = out[column].map(str)
    return out


def vehicles_df(vehicles: list) -> pd.DataFrame:
    """Araç listesini tabloya çevirir; kayıt zamanı yerel saatle gösterilir (Kart #21)."""
    df = pd.DataFrame(vehicles)
    if "created_at" in df:
        df["created_at"] = df["created_at"].map(to_local)
    return df.rename(columns={"id": "ID", "plate": "Plaka", "brand": "Marka", "model": "Model",
                              "year": "Yıl", "km": "Km", "created_at": "Kayıt Tarihi"})


def maintenance_df(records: list) -> pd.DataFrame:
    df = pd.DataFrame(records)
    if df.empty:
        return df
    df = df[["id", "plate", "maintenance_type", "maintenance_date", "km", "cost",
             "service_provider", "notes", "next_maintenance_date", "next_maintenance_km"]]
    return display_df(df).rename(columns={
        "id": "ID", "plate": "Plaka", "maintenance_type": "Bakım Türü",
        "maintenance_date": "Tarih", "km": "Km", "cost": "Maliyet (₺)",
        "service_provider": "Servis", "notes": "Not",
        "next_maintenance_date": "Sonraki Tarih", "next_maintenance_km": "Sonraki Km"})
