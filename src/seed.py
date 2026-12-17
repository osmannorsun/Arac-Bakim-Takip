"""Demo verisi (Kart #18/#19): bulutta boş açılan veritabanını örnek kayıtlarla doldurur.

Render ücretsiz planında dosya sistemi geçicidir; servis uyuyup uyandığında, yeniden
başlatıldığında ya da yeniden dağıtıldığında SQLite dosyası silinir. ARAC_SEED_DEMO=1
verildiğinde uygulama her açılışta veritabanı BOŞSA bu örnek verileri yükler. Tarihler
"bugün"e göre hesaplanır; böylece hatırlatma ekranında her zaman gecikmiş ve yaklaşan
bakım görünür. Kayıtlar normal servis fonksiyonlarıyla (doğrulama dahil) eklenir.
"""
from datetime import date, timedelta

from src.database import get_connection
from src.logger import get_logger
from src.maintenance_service import add_maintenance
from src.vehicle_service import add_vehicle

log = get_logger("seed")

# plaka, marka, model, yıl, km
DEMO_VEHICLES = [
    ("34 ABC 123", "Toyota", "Corolla", 2018, 86500),
    ("06 DEF 456", "Renault", "Clio", 2020, 41200),
    ("35 GHI 789", "Ford", "Focus", 2016, 132800),
]

# plaka, tür, kaç gün önce, km, maliyet, servis, not, sonraki tarih (+gün), sonraki km
DEMO_MAINTENANCE = [
    ("34 ABC 123", "Periyodik Bakım", 170, 76500, 4250.0, "Toyota Yetkili Servis",
     "Yağ ve filtreler değişti", 15, 86500 + 400),
    ("34 ABC 123", "Lastik Değişimi", 60, 84000, 9800.0, "Lastikçi Ahmet",
     "4 adet kış lastiği", 300, None),
    ("06 DEF 456", "Yağ Değişimi", 200, 32000, 1850.0, "Hızlı Servis",
     None, -20, 42000),
    ("06 DEF 456", "Muayene", 700, 20000, 1200.0, "TÜVTÜRK", "Sorunsuz geçti", 30, None),
    ("35 GHI 789", "Fren Bakımı", 30, 132000, 3100.0, "Ford Servis",
     "Ön balatalar değişti", 335, 152000),
]


def is_empty(db_path=None) -> bool:
    """Araç tablosu boşsa True döner."""
    with get_connection(db_path) as conn:
        return conn.execute("SELECT COUNT(*) FROM vehicles").fetchone()[0] == 0


def seed_demo(db_path=None, today=None) -> bool:
    """Veritabanı boşsa demo verisini yükler; yüklediyse True, zaten veri varsa False döner."""
    if not is_empty(db_path):
        log.info("Demo verisi atlandı: veritabanında kayıt var")
        return False
    today = today or date.today()
    ids = {}
    for plate, brand, model, year, km in DEMO_VEHICLES:
        ids[plate] = add_vehicle(plate, brand, model, year, km, db_path=db_path)
    for plate, mtype, ago, km, cost, provider, note, next_in, next_km in DEMO_MAINTENANCE:
        done = today - timedelta(days=ago)
        add_maintenance(ids[plate], mtype, done.isoformat(), km, cost, provider, note,
                        (today + timedelta(days=next_in)).isoformat(), next_km,
                        db_path=db_path, today=today)
    log.info("Demo verisi yüklendi: %s araç, %s bakım kaydı",
             len(DEMO_VEHICLES), len(DEMO_MAINTENANCE))
    return True
