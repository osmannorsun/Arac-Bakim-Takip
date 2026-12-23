# Uygulama Mimarisi (Kart #3, #22)

Katmanlı ve modüler yapı (NFR-05):

```
┌────────────────────────────┐
│  app.py  (navigasyon)      │
├────────────────────────────┤
│  src/ui/*  (Streamlit)     │  ← yalnızca arayüz; iş mantığı yok
├────────────────────────────┤
│  *_service.py              │  ← iş kuralları, doğrulama çağrıları, loglama
│  validators.py             │
├────────────────────────────┤
│  database.py  (SQLite)     │
└────────────────────────────┘
```

## Önemli tasarım kararları
- **UI ile iş mantığı ayrı:** Servisler Streamlit'e bağımlı değildir, bu yüzden Pytest ile doğrudan test edilir.
- **Hatırlatma kuralı:** Her (araç, bakım türü) için en son kayıt esas alınır; aynı bakım yenilenince eski hatırlatma kalkar. Hem tarih hem km kontrol edilir.
- **Tutarlılık:** Bakım km'si araç km'sinden büyükse araç km'si güncellenir, asla geri gitmez.
- **Hata yönetimi:** `ValidationError`, `NotFoundError`, `DuplicateError` kullanıcıya anlaşılır mesajla gösterilir; beklenmeyen hatalar loglanır.
- **Yapılandırma:** Ortam değişkenleri ile (Docker/Cloud uyumlu).
- **Dağıtım:** Dockerfile → Render (Docker runtime, `render.yaml`). CI: GitHub Actions (pytest + docker build).
- **Bulut verisi:** Render ücretsiz planında disk geçici; `src/seed.py` boş veritabanını demo verisiyle doldurur.
- **İzleme:** `src/logger.py` konsola (Render Logs) ve `logs/app.log`'a yazar; beklenmeyen hatalar ERROR + traceback.
- **Zaman:** Veritabanı UTC tutar (`datetime('now')`); ekranda `src/timeutil.py` ile yerel saat gösterilir.

```
Geliştirici ──push/PR──▶ GitHub ──Actions──▶ pytest + docker build
                           │
                           └──main──▶ Render (Blueprint) ──▶ https://arac-bakim-takip-lqmu.onrender.com
                                        ├─ Docker image (Dockerfile)
                                        ├─ /_stcore/health sağlık kontrolü
                                        └─ Logs (stdout)
```
