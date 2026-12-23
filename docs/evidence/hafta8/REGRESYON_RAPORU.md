# Son Entegrasyon ve Regresyon Raporu – Kart #21

**Tarih:** 21.12.2026 · **Sürüm:** v1.0.0 (canlıda düzeltme öncesi `39406a1` çalışıyordu)
**Ortamlar:** Yerel (Python 3.13, Linux, geçici veritabanı) · Canlı (Render, https://arac-bakim-takip-lqmu.onrender.com)

## 1. Otomatik testler
| Grup | Dosya | Test | Sonuç |
|---|---|---|---|
| Doğrulama | `test_validators.py` | 14 | ✔ |
| Araç servisi | `test_vehicle_service.py` | 7 | ✔ |
| Bakım servisi | `test_maintenance_service.py` | 7 | ✔ |
| Hatırlatmalar | `test_reminders.py` | 7 | ✔ |
| Arayüz duman testi | `test_app_smoke.py` | 5 | ✔ |
| CI / Docker / bulut yapılandırması | `test_ci_workflow.py`, `test_docker_config.py`, `test_container_runtime.py`, `test_cloud_config.py` | 43 | ✔ |
| Loglama | `test_logging.py` | 8 | ✔ |
| **Regresyon (yeni)** | `test_regression.py` | 8 | ✔ |
| **Toplam** | | **99** | **99 geçti, 0 başarısız · kapsam %93** |

Regresyon testleri arayüzü Streamlit AppTest ile sürer: menüden sayfa seçer, formu doldurur,
düğmeye basar ve veritabanını kontrol eder (TC-46 uçtan uca akış, TC-47 hatalı giriş, TC-48 beş
sayfanın demo verisiyle açılması, TC-50 silme sonrası modüller arası tutarlılık, TC-51 bulut
yapılandırmasıyla açılış, TC-52/53 saat dilimi). Çıktı: `test_ciktisi_hafta8.txt`.

## 2. Canlı ortam testi (Render)
Claude masaüstü uygulamasının tarayıcısıyla, 21.12.2026 22:25–22:29 TSİ.

| # | Senaryo | Beklenen | Canlı sonuç | Kanıt |
|---|---|---|---|---|
| 1 | Uyuyan servisin açılması | Render uyandırır, uygulama açılır | ~30 sn'de açıldı | — |
| 2 | Sağlık ucu `/_stcore/health` | `ok` | `ok` | 21_1 |
| 3 | Ana panel (demo verisi) | 3 araç, 5 bakım, 20.200,00 ₺, 2 yaklaşan, 1 gecikmiş | Aynı | 21_2 |
| 4 | Araç ekleme `34 FNL 23` | Başarı mesajı, listede `34FNL23` | Aynı | 21_3, 21_4 |
| 5 | Bakım ekleme (Yağ Değişimi, 1.500 ₺, sonraki 30500 km) | Başarı mesajı | Aynı | 21_5, 21_6 |
| 6 | Bakım geçmişi | Yeni kayıt + toplam 21.700,00 ₺ | Aynı | 21_7 |
| 7 | Hatırlatmalar | Yeni araç yaklaşanlarda (500 km kaldı) | Aynı; yaklaşan 3 | 21_8 |

## 3. Yerel ve canlı karşılaştırması
| Kontrol | Yerel | Canlı | Uyum |
|---|---|---|---|
| Demo verisi sayıları | 3 / 5 / 20.200,00 ₺ | 3 / 5 / 20.200,00 ₺ | ✔ |
| Gecikmiş / yaklaşan | 1 / 2 | 1 / 2 | ✔ |
| Araç ve bakım ekleme | TC-46 geçti | Elle denendi, başarılı | ✔ |
| Boş alan gösterimi | "—" (düzeltme sonrası) | "None" (düzeltme öncesi sürüm) | ✘ → R-01, yeni dağıtımla giderilecek |
| Kayıt tarihi | Yerel saat (düzeltme sonrası) | UTC, 3 saat geri | ✘ → R-02, yeni dağıtımla giderilecek |

## 4. Bulunan ve giderilen hatalar
| ID | Önem | Nerede bulundu | Hata | Düzeltme | Doğrulayan test |
|---|---|---|---|---|---|
| R-01 | Minor | Canlı (21_8) ve Hafta 7 görüntüleri | Hatırlatma ve geçmiş tablolarında boş alan "None" yazıyor | `display_df`: boş → "—" | TC-48, TC-49 |
| R-02 | Minor | Canlı (21_4) | Araç "Kayıt Tarihi" UTC gösteriyor (22:26 yerine 19:26) | `src/timeutil.py`: yerel saat | TC-52, TC-53 |
| R-03 | Minor | R-01 düzeltmesinin yerel görüntüsü | Düzeltme sonrası "86900.0" gösterimi (düzeltmenin yan etkisi) | Tam sayı değerli ondalıklar tam sayı | TC-48, TC-49 |
| T-01 | — (test hatası) | Kural bozma doğrulaması | TC-48 "None" hatasını yakalamıyordu (pandas'ta `astype(str)` boşluğu "nan" yapmıyor) | Test `isna` ile yeniden yazıldı; bozuk kodla kırıldığı görüldü | — |

Kritik (Critical) hata bulunmadı. Her düzeltme için ilgili test, kod bilerek bozulduğunda kırıldı
ve düzeltildiğinde geçti.

## 5. Açık kalan
- Canlıdaki sürüm düzeltme öncesi sürüm. Bu değişiklikler `main`'e birleştirildiğinde Render
  otomatik yeniden dağıtır; ardından 21_8 ve 21_4 ekranları "—" ve yerel saatle görünmelidir.
- "Bugün" sunucu tarihine göre (UTC); 00:00–03:00 TSİ arasında bir gün kayar (README → Bilinen Sınırlar).
