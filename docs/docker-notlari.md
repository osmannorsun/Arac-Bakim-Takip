# Docker Notları (Kart #17)

## Dockerfile ne yapar
| Satır | Amaç |
|---|---|
| `FROM python:3.12-slim` | Küçük Python 3.12 taban imajı (CI ile aynı sürüm) |
| `ENV ARAC_DB_PATH, ARAC_LOG_DIR, PORT` | `src/config.py`'nin okuduğu ayarlar; DB `/app/data` altında |
| `COPY requirements.txt` + `pip install` | Bağımlılıklar kaynak koddan önce kurulur (katman önbelleği) |
| `COPY app.py`, `COPY src` | Yalnızca çalışma için gerekenler (testler `.dockerignore` ile hariç) |
| `useradd appuser` + `USER appuser` | Container root olarak çalışmaz |
| `VOLUME /app/data` | SQLite dosyası container silinse de korunur |
| `HEALTHCHECK` | `/_stcore/health` ucunu yoklar |
| `CMD streamlit run ...` | `$PORT` üzerinde, `0.0.0.0`'da, headless başlatır |

## Derleme ve çalıştırma (kendi bilgisayarınızda)
```bash
docker build -t arac-bakim-takip .
docker images arac-bakim-takip
docker run -d --name arac-bakim -p 8501:8501 -v arac_data:/app/data arac-bakim-takip
docker ps
docker logs arac-bakim
docker inspect --format "{{.State.Health.Status}}" arac-bakim   # birkaç saniye sonra: healthy
```
Tarayıcı: http://localhost:8501. PowerShell'de sağlık ucunu denemek için:
`curl.exe http://localhost:8501/_stcore/health` (beklenen çıktı: `ok`).

Temizlik: `docker rm -f arac-bakim`

Farklı port: `docker run -d -p 9000:9000 -e PORT=9000 ... arac-bakim-takip`

## Bilinen kısıt
`-v arac_data:/app/data` (adlandırılmış volume) kullanın. Windows/Linux'ta ana makinedeki bir
klasörü bind-mount ederseniz (`-v ./data:/app/data`) klasör `appuser` tarafından
yazılamayabilir ve veritabanı oluşturulamaz.

## Bu ortamda ne doğrulandı, ne doğrulanmadı
- Doğrulandı: Dockerfile ve `.dockerignore` içeriği (`tests/test_docker_config.py`), Dockerfile'daki
  CMD ve HEALTHCHECK komutlarının yerel süreç olarak çalışması (`tests/test_container_runtime.py`).
- **Doğrulanmadı:** `docker build` ve `docker run`. Geliştirme ortamının ağı Docker Hub'a
  erişimi engellediği için taban imaj çekilemedi. Kart #17'nin 2. ve 3. kriterleri
  (image oluştu, container içinde çalıştı) yukarıdaki komutlarla sizin makinenizde
  doğrulanmalıdır.
