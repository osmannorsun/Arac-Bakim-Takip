# Demo Senaryosu ve Sunum Teknik Çıktıları (Kart #23)

**Sürüm:** v1.0.0 · **Canlı:** https://arac-bakim-takip-lqmu.onrender.com · **Süre:** yaklaşık 8 dakika

## Sunumdan önce (5 dakika önce)
1. Canlı adresi bir kez açın: Render ücretsiz planda servis uyuyorsa uyanması yaklaşık bir dakika sürer.
2. Ana Panel'de **3 araç, 5 bakım, 20.200,00 ₺** görünmeli (demo verisi). Daha önce denemeyle
   eklenen kayıt görünüyorsa sorun değil; servis uyuyunca veriler sıfırlanır.
3. Yedek: canlı açılmazsa yerelde `ARAC_SEED_DEMO=1` ile `streamlit run app.py` (README).

## Demo akışı
| # | Süre | Ekran | Yapılacak | Söylenecek |
|---|---|---|---|---|
| 1 | 0:30 | Ana Panel | KPI'ları ve 3 grafiği gösterin | "Veriler SQLite'tan dinamik hesaplanıyor; gecikmiş bakım kırmızı uyarıyla çıkıyor." |
| 2 | 1:00 | Araçlar → Yeni Araç | Plaka `34 DEM 01`, Toyota, Yaris, 12000 km → Aracı Kaydet | "Plaka normalize ediliyor (boşluksuz büyük harf); zorunlu alanlar sunucuda doğrulanıyor." |
| 3 | 0:30 | Araçlar → Yeni Araç | Plakaya `XX 1` yazıp kaydet | "Hatalı girişte anlaşılır mesaj; bu uyarı loglara da düşüyor." |
| 4 | 1:00 | Bakım Ekle | `34DEM01`, Yağ Değişimi, 950 ₺, sonraki km 12500 | "Bakım km'si araç km'sinden büyükse aracın km'si güncellenir, asla geri gitmez." |
| 5 | 0:45 | Bakım Geçmişi | Araç filtresi, toplam maliyet | "Toplam maliyet seçime göre değişiyor; boş alanlar '—' gösteriliyor." |
| 6 | 1:00 | Hatırlatmalar | Gecikmiş ve yaklaşan tablolar; gün/km kaydırıcıları | "Hem tarih hem km kontrol ediliyor; yeni eklediğimiz araç 500 km kaldığı için yaklaşanlarda." |
| 7 | 1:30 | GitHub → Actions | Son yeşil iş akışı | "Her PR'da testler ve Docker derlemesi otomatik koşuyor; sonucu birleştirmeden önce PR üzerinde görüyoruz." |
| 8 | 1:00 | Render → Logs | `Araç eklendi: ... plaka=34DEM01` satırı | "Az önce yaptığımız işlemler canlı loglarda; hatalar ERROR seviyesinde." |
| 9 | 0:45 | — | Bilinen sınırlar | "Ücretsiz planda disk geçici; demo verisi bu yüzden var. Kullanıcı girişi v1.0 kapsamı dışında." |

## Teknik çıktılar (sunumda gösterilecekler)
| Çıktı | Nerede |
|---|---|
| Kaynak kod ve sürüm | GitHub deposu, `v1.0.0` etiketi ve Release |
| Canlı uygulama | https://arac-bakim-takip-lqmu.onrender.com |
| CI | GitHub → Actions (`.github/workflows/ci.yml`) |
| Konteyner | `Dockerfile`, `.dockerignore`, `docs/docker-notlari.md` |
| Bulut yapılandırması | `render.yaml`, `docs/deploy-render.md` |
| Testler | 99 test, kapsam %93 (`docs/evidence/hafta8/test_ciktisi_hafta8.txt`) |
| Mimari ve veri | `docs/architecture.md`, `docs/er-diagram.md` |
| Kod anlatımı | `docs/KOD_ANLATIMI.md` |
| Değişiklik geçmişi | `CHANGELOG.md` |
| Kanıtlar | `docs/evidence/hafta7/`, `docs/evidence/hafta8/` |

## Olası sorular
- **Veriler neden kayboluyor?** Render ücretsiz planında dosya sistemi geçici; kalıcılık için ücretli disk ya da harici veritabanı gerekir.
- **Testler gerçek arayüzü deniyor mu?** Evet; regresyon testleri Streamlit'in AppTest aracıyla sayfaları açıp formları dolduruyor (TC-46…TC-53).
- **Neden SQLite?** Tek kullanıcılı, kurulum gerektirmeyen bir demo için yeterli; servis katmanı Streamlit'ten ayrı olduğu için veritabanı değiştirilebilir.
