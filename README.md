# 🚗 Araç Bakım Takip Sistemi

Kullanıcıların araç bilgilerini kaydettiği, bakım/servis geçmişini takip ettiği ve yaklaşan ya da gecikmiş bakımlardan haberdar olduğu Streamlit tabanlı web uygulaması.

## Özellikler
- Araç ekleme, listeleme, güncelleme, silme (FR-01..04)
- Bakım/servis kaydı ekleme ve araç bazında geçmiş görüntüleme (FR-05..07)
- Tarih **ve** km bazlı yaklaşan / gecikmiş bakım hatırlatmaları (FR-08, FR-09)
- Toplam bakım maliyeti ve dashboard istatistikleri (FR-10, FR-11)
- Girdi doğrulama ve anlaşılır hata mesajları (NFR-04)
- Loglama (konsol + `logs/app.log`)

## Teknolojiler
Python 3.12 · Streamlit · SQLite · Pytest · GitHub Actions · Docker · Render

## Kurulum ve Çalıştırma

### Yerel (Windows PowerShell)
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
streamlit run app.py
```
Tarayıcı: http://localhost:8501

### Testler
```powershell
pytest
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
  ui/                   Streamlit sayfaları
tests/                  Pytest (birim, duman, CI/Docker yapılandırma testleri)
docs/                   Gereksinimler, mimari, ER diyagramı, Git akışı, Docker notları
.github/                CI iş akışı ve Pull Request şablonu
```
Detaylar: [docs/architecture.md](docs/architecture.md), [docs/er-diagram.md](docs/er-diagram.md)

## Kapsam Dışı (v1.0)
Kullanıcı kimlik doğrulama, ödeme sistemi, mobil uygulama.
