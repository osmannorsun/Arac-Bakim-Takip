# Kod Anlatımı — Hafta 6–8 (Kart #15–#23)

Sunumda kullanılacak kısa özet: **modül → ne yapar → sunumda ne söylenir**.

## Kart #21 — Son entegrasyon ve regresyon testleri
| Modül | Ne yapar | Sunumda ne söylenir |
|---|---|---|
| `tests/test_regression.py` | TC-46…TC-53: arayüzü AppTest ile sürer (araç → bakım → geçmiş → hatırlatma → panel), hatalı giriş, 5 sayfa demo verisiyle, silme sonrası tutarlılık, saat dilimi | "Testler servisleri değil gerçek sayfaları da deniyor: form dolduruyor, düğmeye basıyor." |
| `src/ui/common.py` → `display_df` | Tablolarda boş hücreyi "None" yerine "—" gösterir | "Bu hatayı canlıda gördük, testle yakaladık, düzelttik; testin hatayı yakaladığını kodu bozarak doğruladık." |
| `src/timeutil.py` | UTC kayıt zamanını yerel saate çevirir (`ARAC_TZ`) | "Canlıda kayıt saati 3 saat geri görünüyordu; Render UTC çalışıyor." |
| Canlı doğrulama | Render'da sağlık, araç, bakım, geçmiş, hatırlatma denendi | "Lokal ve canlı aynı sonucu verdi: 3 araç, 5 bakım, 20.200 ₺." |

## Kart #22 — Teknik dokümantasyon
`README.md` (canlı adres, teknolojiler, kurulum, bilinen sınırlar), `docs/architecture.md` (dağıtım/izleme akışı).

## Kart #23 — Son sürüm ve demo
`CHANGELOG.md` (v1.0.0), `docs/DEMO_SENARYOSU.md` (8 dakikalık akış, teknik çıktılar, olası sorular).

## Kart #18 — Bulut dağıtımı için yapılandırma
| Modül | Ne yapar | Sunumda ne söylenir |
|---|---|---|
| `render.yaml` | Render'a Docker web servisi, ücretsiz plan, sağlık yolu ve ortam değişkenlerini tanımlar | "Render bu dosyayı okuyup servisi kendisi kurar; panelde elle ayar yapmıyoruz." |
| `src/seed.py` | `ARAC_SEED_DEMO=1` iken boş veritabanına 3 araç, 5 bakım yükler; tarihler bugüne göre | "Ücretsiz planda disk geçici, servis uyuyunca SQLite silinir. Demo her açılışta dolu ve hatırlatmalar canlı görünür." |
| `src/config.py` → `seed_demo_enabled` | Bayrağı çağrı anında okur, varsayılan kapalı | "Yerelde kendi verinize asla demo karışmaz; yalnızca Render'da açık." |
| `tests/test_cloud_config.py` | TC-28…TC-37: render.yaml ↔ Dockerfile ↔ config tutarlılığı, demo verisi, Render ortamıyla açılış | "render.yaml'da bir değişken adını yanlış yazarsak test yakalıyor; bilerek bozup denedik." |

## Kart #20 — Loglama ve izleme
| Modül | Ne yapar | Sunumda ne söylenir |
|---|---|---|
| `src/logger.py` | Konsol (stdout) + `logs/app.log` (dönen dosya); tekrar kurulumda handler çoğaltmaz | "Render'ın Logs ekranı konsolu gösterir; yerelde dosyaya da yazıyoruz." |
| `src/database.py` | Beklenmeyen veritabanı hatalarını ERROR + traceback ile loglar | "Mükerrer plaka gibi beklenen durumlar WARNING; gerçek hatalar ERROR." |
| `src/ui/common.py` → `show_error` | Kullanıcıya gösterilen doğrulama/uygulama hatalarını WARNING olarak loglar | "Kullanıcının gördüğü her hata logda da iz bırakıyor." |
| `tests/test_logging.py` | TC-38…TC-45: konsol+dosya, seviye, yazılamayan klasör, işlem/hata logları | "Log klasörü açılamazsa uygulama çökmüyor, konsola devam ediyor." |

## Kart #19 — Buluta dağıtım
Kod değil, işlem: adımlar `docs/deploy-render.md`. Canlı URL ve Render Logs ekranı dağıtımdan sonra alınır.

## Kart #16 — GitHub Actions ile otomatik test
| Modül | Ne yapar | Sunumda ne söylenir |
|---|---|---|
| `.github/workflows/ci.yml` (`test` işi) | Her `push`'ta ve `main`'e açılan her PR'da Python 3.12 kurar, `requirements-dev.txt`'i yükler, `pytest` çalıştırır | "Kod GitHub'a gönderilir göndermez testler kendiliğinden koşar; kırık kod fark edilmeden `main`'e giremez." |
| `ci.yml` (`docker` işi) | Testler geçerse `docker build` ile image'ı derler (`needs: test`) | "Testi geçmeyen kod için Docker image'ı hiç derlenmez." |
| `requirements-dev.txt` | Uygulama bağımlılıkları + `pytest` + `pyyaml` | "`pyyaml` yalnızca testler workflow dosyasını okusun diye geliştirme tarafında; production image'a girmez." |
| `tests/test_ci_workflow.py` | Workflow dosyasının yapısını denetler (tetikleyiciler, Python sürümü, hata gizleme yok) | "Workflow'u yanlışlıkla bozarsak (ör. PR tetikleyicisini silersek) test bunu yakalar." |

## Kart #17 — Docker ile konteynerleştirme
| Modül | Ne yapar | Sunumda ne söylenir |
|---|---|---|
| `Dockerfile` | `python:3.12-slim` üzerine bağımlılıkları kurar, `app.py` + `src/` kopyalar, root olmayan kullanıcıyla Streamlit'i başlatır | "Aynı image her makinede aynı şekilde çalışır. Önce bağımlılık, sonra kod kopyalanır; kod değişince pip yeniden çalışmaz." |
| `.dockerignore` | `.git`, yerel veritabanı, testler ve önbellekleri image dışında tutar | "Image küçük kalır, yerel veritabanı veya `.git` içeri sızmaz." |
| `HEALTHCHECK` | Streamlit'in `/_stcore/health` ucunu yoklar | "Docker, uygulamanın ayakta olup olmadığını kendisi izler." |
| `tests/helpers_docker.py` | Dockerfile'ı komut listesine ayrıştırır | "Dockerfile'ı metin olarak değil, komut komut inceleyip test ediyoruz." |
| `tests/test_docker_config.py` | Dockerfile ve `.dockerignore` kurallarını denetler (sıra, non-root, ortam değişkenleri, port, CMD) | "Dockerfile'daki ayarların uygulama koduyla (`config.py`) tutarlı olduğunu test ediyoruz." |
| `tests/test_container_runtime.py` | Dockerfile'daki CMD ve HEALTHCHECK komutlarını yerel süreç olarak çalıştırır | "Bu Docker testi değil; Dockerfile'ın başlatma komutunun gerçekten çalıştığını Docker'sız kanıtlar." |

## Kart #15 — Git dal yönetimi ve PR süreci
| Modül | Ne yapar | Sunumda ne söylenir |
|---|---|---|
| `docs/git-workflow.md` | Dal adlandırma, commit → push → PR → inceleme → birleştirme adımları | "`main`'e doğrudan yazmıyoruz; her iş `feature/...` dalında, PR ile ve CI yeşilse birleşiyor." |
| `.github/pull_request_template.md` | Her PR'a otomatik gelen kontrol listesi | "PR açan kişi kart numarasını ve test durumunu yazmadan geçemez." |

## Sunumda dürüstçe söylenmesi gerekenler
- Workflow'un GitHub'daki **gerçek** koşusu (Actions yeşil tik) ve `docker build/run` çıktıları,
  kodu yazan ortamda doğrulanamadı; sizin depoda/makinenizde alınmalıdır.
- Feature branch, PR ve merge (kart #15) elle yapılır; bu belgeler yalnızca süreci tanımlar.
- Render'a gerçek dağıtım (kart #19) ve Render Logs ekranı bu belgeleri yazan ortamda yapılamadı;
  `docs/evidence/hafta7` içindeki görüntüler uygulamanın Render ortam değişkenleriyle **yerelde**
  çalıştırılmasından alındı. Canlı URL ve canlı loglar dağıtımdan sonra eklenmeli.
- Render ücretsiz planında canlıda girilen kayıtlar servis uyuyunca kaybolur; demo verisi bu yüzden var.
- Testler artık repo klasörüne `data/arac_bakim.db` ve `logs/` yazmıyor (duman testinin yalıtımı düzeltildi).
