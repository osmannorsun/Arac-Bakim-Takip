# Render'a Dağıtım (Kart #18, #19)

Uygulama Render'a **Docker tabanlı Web Service** olarak `render.yaml` (Blueprint) ile dağıtılır.
Başlatma komutu `Dockerfile` içindedir; Render'ın verdiği `PORT` değişkenini kullanır.

## Yapılandırma (Kart #18)
| Dosya | Görevi |
|---|---|
| `Dockerfile` | Bağımlılıklar, root olmayan kullanıcı, `streamlit run ... --server.port=${PORT}`, sağlık kontrolü |
| `render.yaml` | Servis tipi (web, docker, free), sağlık yolu `/_stcore/health`, ortam değişkenleri |
| `src/config.py` | `ARAC_DB_PATH`, `ARAC_LOG_DIR`, `ARAC_LOG_LEVEL`, `ARAC_SEED_DEMO` okunur |
| `src/seed.py` | `ARAC_SEED_DEMO=1` iken boş veritabanını demo verisiyle doldurur |

### Ücretsiz plan kısıtı ve çözümü
Render ücretsiz web servislerinde dosya sistemi geçicidir: SQLite dosyası servis yeniden
dağıtıldığında, yeniden başlatıldığında ya da 15 dakika trafik almayıp uykuya geçtiğinde silinir.
Uyuyan servis ilk istekte yaklaşık bir dakikada uyanır. Kalıcı disk yalnızca ücretli planlarda var.

Bu yüzden `render.yaml` içinde `ARAC_SEED_DEMO=1` tanımlıdır: veritabanı boş açıldığında
3 araç ve 5 bakım kaydı yüklenir. Tarihler bugüne göre hesaplanır; hatırlatma ekranında her zaman
gecikmiş ve yaklaşan bakım görünür. Canlıda girilen yeni kayıtlar servis uyuyunca kaybolur;
bu bir hata değil, ücretsiz planın bilinen sınırıdır (sunumda söylenmeli).

## Dağıtım adımları (Kart #19 — elle yapılır)
1. https://render.com adresinde GitHub hesabınızla oturum açın.
2. **New +** → **Blueprint** seçin, `osmannorsun/Arac-Bakim-Takip` reposunu bağlayın.
3. Render `render.yaml`'ı okur ve `arac-bakim-takip` servisini gösterir → **Apply** / **Deploy Blueprint**.
4. Servis sayfasında **Events** ve **Logs** sekmelerinden derlemeyi izleyin. Derleme bitince
   durum **Live** olur ve sağlık kontrolü `/_stcore/health` geçer.
5. Sayfanın üstündeki `https://arac-bakim-takip-XXXX.onrender.com` adresi canlı URL'dir.

## Canlıda kontrol (Kart #19 kabul kriterleri)
- Canlı URL açılıyor, Ana Panel demo verisiyle geliyor.
- `<canlı URL>/_stcore/health` adresi `ok` döndürüyor.
- Araçlar: yeni araç ekleniyor ve listede görünüyor.
- Bakım Ekle: eklenen araca bakım kaydı giriliyor; Bakım Geçmişi'nde görünüyor.
- Hatırlatmalar: gecikmiş ve yaklaşan bakımlar listeleniyor.
- Render → **Logs**: `Demo verisi yüklendi`, `Araç eklendi`, `Bakım eklendi` satırları görünüyor (Kart #20).
