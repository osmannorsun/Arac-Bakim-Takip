# Kod Anlatımı — Hafta 6 (Kart #15, #16, #17)

Sunumda kullanılacak kısa özet: **modül → ne yapar → sunumda ne söylenir**.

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
