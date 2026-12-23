# 🚗 Araç Bakım Takip Sistemi

Kullanıcıların araç bilgilerini kaydettiği, bakım/servis geçmişini takip ettiği ve yaklaşan ya da gecikmiş bakımlardan haberdar olduğu Streamlit tabanlı web uygulaması.

**Sürüm:** v1.0.0 · **Canlı uygulama:** https://arac-bakim-takip-lqmu.onrender.com
(Render ücretsiz plan: 15 dakika boşta kalan servis uyur, ilk açılış yaklaşık bir dakika sürebilir.)
**Değişiklikler:** [CHANGELOG.md](CHANGELOG.md) · **Demo senaryosu:** [docs/DEMO_SENARYOSU.md](docs/DEMO_SENARYOSU.md)

## Özellikler
- Araç ekleme, listeleme, güncelleme, silme (FR-01..04)
- Bakım/servis kaydı ekleme ve araç bazında geçmiş görüntüleme (FR-05..07)
- Tarih **ve** km bazlı yaklaşan / gecikmiş bakım hatırlatmaları (FR-08, FR-09)
- Toplam bakım maliyeti ve dashboard istatistikleri (FR-10, FR-11)
- Girdi doğrulama ve anlaşılır hata mesajları (NFR-04)
- Loglama ve izleme: konsol (Render Logs) + `logs/app.log`; hatalar seviyesiyle loglanır
- Bulutta demo verisi: boş açılan veritabanı örnek araç ve bakımlarla dolar (`ARAC_SEED_DEMO`)

## Teknolojiler
| Katman | Teknoloji |
|---|---|
| Dil | Python 3.12 |
| Arayüz | Streamlit (sayfalar `src/ui/`) |
| Veri | SQLite (elle yazılmış, parametreli SQL; ORM yok) |
| Test | Pytest, pytest-cov, Streamlit AppTest (arayüz/regresyon testleri) |
| CI | GitHub Actions: her push/PR'da pytest + Docker derlemesi |
| Konteyner | Docker (`python:3.12-slim`, root olmayan kullanıcı, sağlık kontrolü) |
| Bulut | Render (Docker web servisi, `render.yaml` Blueprint) |

## Kurulum ve Çalıştırma

### Yerel (Windows PowerShell)
```powershell
git clone https://github.com/osmannorsun/Arac-Bakim-Takip.git
cd Arac-Bakim-Takip
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
streamlit run app.py
```
Linux/macOS'ta etkinleştirme: `source .venv/bin/activate`. Tarayıcı: http://localhost:8501
İlk açılışta veritabanı boş gelir; demo verisiyle açmak için: `$env:ARAC_SEED_DEMO="1"` (PowerShell)
ya da `ARAC_SEED_DEMO=1 streamlit run app.py` (Linux/macOS).

### Testler
```powershell
pytest                          # 99 test (Windows'ta 5 POSIX testi atlanır)
pytest --cov=src --cov=app      # kapsam %93
```

### Docker
```bash
docker build -t arac-bakim-takip .
docker run -d --name arac-bakim -p 8501:8501 -v arac_data:/app/data arac-bakim-takip
```
Tarayıcı: http://localhost:8501 · Loglar: `docker logs arac-bakim`

### Bulut (Render)
`render.yaml` ile Docker tabanlı Web Service olarak yayınlanır. Başlatma komutu `Dockerfile` içindedir ve Render'ın verdiği `PORT` değişkenini kullanır.
Ücretsiz planda disk geçici olduğu için `ARAC_SEED_DEMO=1` ile boş açılan veritabanı demo verisiyle doldurulur.
Adımlar ve kısıtlar: [docs/deploy-render.md](docs/deploy-render.md).

### Sürekli Entegrasyon (GitHub Actions)
`.github/workflows/ci.yml` her `push` işleminde ve `main`'e açılan her Pull Request'te çalışır:
Python 3.12 kurulur, `requirements-dev.txt` yüklenir ve `pytest` koşulur; testler geçerse
Docker image'ı derlenir. Sonuçlar GitHub'da **Actions** sekmesinde görünür.

### Git Akışı
Değişiklikler `feature/<kart-no>-<ad>` dallarında yapılır ve Pull Request ile `main`'e
birleştirilir. Adımlar ve PR şablonu: [docs/git-workflow.md](docs/git-workflow.md).
Docker kullanım notları: [docs/docker-notlari.md](docs/docker-notlari.md).

## Ortam Değişkenleri
| Değişken | Varsayılan | Açıklama |
|---|---|---|
| `ARAC_DB_PATH` | `data/arac_bakim.db` | SQLite dosya yolu |
| `ARAC_LOG_DIR` | `logs` | Log klasörü |
| `ARAC_LOG_LEVEL` | `INFO` | Log seviyesi |
| `ARAC_SEED_DEMO` | kapalı | `1` ise boş veritabanı demo verisiyle doldurulur (Render'da açık) |
| `ARAC_TZ` | `Europe/Istanbul` | Ekranda gösterilen saatlerin saat dilimi (veritabanı UTC tutar) |
| `PORT` | `8501` | Docker/Cloud port |

## Proje Yapısı
```
app.py                  Streamlit giriş noktası + navigasyon
src/
  config.py             Yapılandırma
  database.py           SQLite bağlantısı + şema
  validators.py         Girdi doğrulama
  vehicle_service.py    Araç CRUD
  maintenance_service.py Bakım kayıtları, geçmiş, maliyet
  reminder_service.py   Yaklaşan/gecikmiş bakım mantığı
  stats_service.py      Dashboard istatistikleri
  logger.py             Loglama (konsol = cloud logları + logs/app.log)
  seed.py               Demo verisi (ARAC_SEED_DEMO)
  timeutil.py           UTC → yerel saat gösterimi
  ui/                   Streamlit sayfaları
tests/                  Pytest: birim, arayüz (AppTest), regresyon, loglama, bulut ve Docker yapılandırması
docs/                   Gereksinimler, mimari, ER diyagramı, Git akışı, Docker, Render dağıtımı, demo senaryosu
docs/evidence/          Haftalık kanıtlar (ekran görüntüleri, test ve log çıktıları)
.github/                CI iş akışı ve Pull Request şablonu
```
Detaylar: [docs/architecture.md](docs/architecture.md), [docs/er-diagram.md](docs/er-diagram.md)

## Bilinen Sınırlar (v1.0.0)
- Render ücretsiz planında disk geçicidir: canlıda girilen kayıtlar servis uyuyunca ya da yeniden
  dağıtılınca silinir; açılışta demo verisi yeniden yüklenir.
- Kullanıcı girişi yoktur; canlı adresi bilen herkes kayıt ekleyip silebilir (demo amaçlı).
- "Bugün" sunucunun tarihine göre hesaplanır (Render'da UTC); gece 00:00–03:00 (TSİ) arasında
  bakım tarihi seçicisi bir önceki günü bugün kabul eder.

## Kapsam Dışı (v1.0)
Kullanıcı kimlik doğrulama, ödeme sistemi, mobil uygulama.
