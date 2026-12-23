# CHANGELOG – Araç Bakım Takip Sistemi

Biçim: [Keep a Changelog](https://keepachangelog.com/tr/1.1.0/). Kart numaraları GitHub Projects
panosundaki (proje 3) issue numaralarıdır.

## [1.0.0] – 2026-12-21 · etiket: `v1.0.0`
Son sürüm (Kart #23). Canlı: https://arac-bakim-takip-lqmu.onrender.com

### Eklendi
- **#21** Uçtan uca regresyon testleri (`tests/test_regression.py`, TC-46…TC-53): arayüz
  Streamlit AppTest ile sürülür; araç → bakım → geçmiş → hatırlatma → panel akışı, hatalı giriş,
  5 sayfanın demo verisiyle açılması, silme sonrası modüller arası tutarlılık.
- **#21** Canlı ortam doğrulaması: Render'daki uygulamada sağlık ucu, araç ekleme, bakım ekleme,
  geçmiş ve hatırlatmalar denendi (`docs/evidence/hafta8/`).
- **#22** README: canlı adres, teknoloji tablosu, kurulum (Windows/Linux), bilinen sınırlar;
  `docs/architecture.md`'ye dağıtım ve izleme akışı.
- **#23** `docs/DEMO_SENARYOSU.md` ve bu CHANGELOG.
- `src/timeutil.py`, `ARAC_TZ` ortam değişkeni.

### Düzeltildi
- Hatırlatma ve bakım geçmişi tablolarında boş alanlar "None" yazıyordu; artık "—" (canlıda görüldü).
- Araç listesindeki "Kayıt Tarihi" UTC gösteriyordu (Türkiye saatinden 3 saat geri); artık yerel saat.

## [0.3.0] – 2026-12-17 · PR #25 (`39406a1`)
### Eklendi
- **#18** `render.yaml` ortam değişkenleri, `src/seed.py` demo verisi (`ARAC_SEED_DEMO`), yapılandırma testleri (TC-28…TC-37).
- **#19** Render'a dağıtım (Blueprint); `docs/deploy-render.md`.
- **#20** Loglama: doğrulama ve veritabanı hataları, logger testleri (TC-38…TC-45).
### Düzeltildi
- Duman testi repo klasörüne `data/arac_bakim.db` ve `logs/` yazıyordu (test yalıtımı).

## [0.2.0] – 2026-12-10 · PR #24 (`c1dd326`)
### Eklendi
- **#15** Feature branch + Pull Request akışı, PR şablonu. **#16** GitHub Actions (pytest + Docker derlemesi).
- **#17** Dockerfile, `.dockerignore`, sağlık kontrolü, Docker yapılandırma ve çalıştırma testleri.

## [0.1.0] – 2026-12-04 · `2940cb7`
### Eklendi
- **#4** Streamlit arayüzü ve navigasyon, **#5–#6** araç kayıt/listeleme/güncelleme/silme,
  **#7–#8** bakım kaydı ve geçmiş, **#9** tarih ve km bazlı hatırlatmalar, **#10** ana panel ve istatistikler,
  **#11** modül entegrasyonu, **#12** doğrulama ve hata yönetimi, **#13–#14** Pytest testleri.

## [0.0.1] – 2026-11-03 · `d433f2c`…`24f7bab`
### Eklendi
- **#1–#3** Depo, gereksinim listesi (`docs/requirements.txt`), mimari ve veritabanı tasarımı.
