# Git Dal Yönetimi ve Pull Request Süreci (Kart #15)

Bu belge projede kullanılan dal (branch) ve Pull Request (PR) akışını tanımlar. Akış, CI
(`.github/workflows/ci.yml`) ile birlikte çalışır: her PR'da testler otomatik koşar.

## Kurallar
1. `main` dalına doğrudan commit/push yapılmaz; her değişiklik bir feature branch'te yapılır.
2. Dal adı: `feature/<kart-no>-<kısa-ad>` (örn. `feature/16-ci-docker`). Hata düzeltmeleri için
   `fix/<kart-no>-<kısa-ad>`.
3. Değişiklikler Pull Request ile `main`'e aktarılır; PR açıklamasında kart numarası yazılır
   (`Closes #15`). Şablon: `.github/pull_request_template.md`.
4. PR, yazan kişiden başka biri tarafından incelenir (ekip 2 kişidir; inceleyen diğer üyedir).
5. Birleştirmeden önce CI yeşil olmalıdır (`test` işi başarılı).
6. Birleştirme sonrası feature branch silinir.

## Adım adım uygulama

### 1) Güncel `main`'den dal aç
```bash
git checkout main
git pull origin main
git checkout -b feature/16-ci-docker
```

### 2) Değişiklik yap, commit'le, gönder
```bash
git add .
git commit -m "ci: GitHub Actions push tetikleyicisi ve Docker testleri (#16, #17)"
git push -u origin feature/16-ci-docker
```
Bu `push` CI'ı tetikler (`push` tüm dallarda dinlenir). GitHub'da **Actions** sekmesinden
sonucu izleyin.

### 3) Pull Request aç
Tarayıcıdan: depo sayfasında çıkan **Compare & pull request** düğmesi. Veya terminalden:
```bash
gh pr create --base main --head feature/16-ci-docker \
  --title "CI ve Docker yapılandırması (#16, #17)" \
  --body "Closes #16, Closes #17"
```

### 4) İncelet ve birleştir
```bash
gh pr checks          # CI sonucu
gh pr view --web      # tarayıcıda aç; inceleyen "Review changes" -> Approve verir
gh pr merge --squash --delete-branch
```
(Tarayıcıdan: **Squash and merge** → **Delete branch**.)

### 5) Yerel depoyu eşitle
```bash
git checkout main
git pull origin main
git branch -d feature/16-ci-docker
```

## İsteğe bağlı: `main` dalını korumak
GitHub → **Settings → Branches → Add branch ruleset/protection rule** (hedef: `main`):
- *Require a pull request before merging*
- *Require status checks to pass* → `test` işini seçin

Bu ayar kodla yapılamaz; depo sahibi tarafından GitHub arayüzünde yapılır.

## Kanıt bağlantıları (kart #15 — elle doldurulacak)
| Kanıt | Bağlantı |
|---|---|
| Feature branch | |
| Pull Request | |
| Merge (birleştirme) | |
| İnceleyen | |

> Bu tablo bilerek boş bırakıldı: bağlantılar ancak branch/PR gerçekten oluşturulunca
> bilinir.
