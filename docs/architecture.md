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
- **Dağıtım:** Dockerfile → Render (Docker runtime). CI: GitHub Actions (pytest + docker build).
