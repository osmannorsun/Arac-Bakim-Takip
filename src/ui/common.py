"""Ortak UI yardımcıları."""
import pandas as pd
import streamlit as st

from src.exceptions import AppError, ValidationError
from src.logger import get_logger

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


def vehicles_df(vehicles: list) -> pd.DataFrame:
    df = pd.DataFrame(vehicles)
    return df.rename(columns={"id": "ID", "plate": "Plaka", "brand": "Marka", "model": "Model",
                              "year": "Yıl", "km": "Km", "created_at": "Kayıt Tarihi"})


def maintenance_df(records: list) -> pd.DataFrame:
    df = pd.DataFrame(records)
    if df.empty:
        return df
    df = df[["id", "plate", "maintenance_type", "maintenance_date", "km", "cost",
             "service_provider", "notes", "next_maintenance_date", "next_maintenance_km"]]
    return df.rename(columns={
        "id": "ID", "plate": "Plaka", "maintenance_type": "Bakım Türü",
        "maintenance_date": "Tarih", "km": "Km", "cost": "Maliyet (₺)",
        "service_provider": "Servis", "notes": "Not",
        "next_maintenance_date": "Sonraki Tarih", "next_maintenance_km": "Sonraki Km"})
