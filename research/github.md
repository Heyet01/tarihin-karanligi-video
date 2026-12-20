# GitHub Keşif Raporu — 20 Aralık 2026
İncelenen proje: 8 (fastsdcpu, stable-diffusion.cpp, TurkishSpellChecker-Py, DepthFlow, captions-cli, DukeSaputra/caption, whisply, subsai). Kaynak: web araması + proje sayfaları. GitHub API bu oturumda kapalıydı; yıldız/tarih proje sayfasındaki bilgiden.
Odak: research/sorunlar.md — görsel servisi 402/429/zaman aşımı, 6 görselden 2-10'u yedek görsel (en acil).

## Öneri 1 — FastSD CPU (rupeshs/fastsdcpu) — github.com/rupeshs/fastsdcpu
- Ne yapar: GPU'suz, sadece işlemciyle 1-3 adımda Stable Diffusion görseli üretir; komut satırı (CLI) var.
- Çözdüğü sorun: Pollinations 402 + Horde sırası → FALLBACK görseller. İnternet servisine bağımlılığı kaldırır.
- EKLERSEK SİSTEM ŞÖYLE İYİLEŞİR: "images_ok" 4/6 → 6/6 hedefi; yedek (düz) görsel oranı ~%30-80'den ~%0'a. Tahmin: sayfadaki ölçüm i7-12700'de 512x512 tek görsel 1,7 sn (OpenVINO+TAESD); Actions makinesinde 3-5 kat yavaş varsayımıyla 18 görsel ~2-5 dk (doğrulanmadı).
- Entegrasyon: daily.yml'e kurulum + model önbelleği (actions/cache) adımı; render.py fetch_all_images'a "fetch_local" eklenir: Horde başarısız/süre aşımı olunca yerel üretim (sıra: Horde → yerel → FALLBACK). Kalite Horde SDXL'den düşük olabilir → sadece yedek olarak.
- Risk/zorluk: ORTA. Model indirme 2-4 GB (önbellekle bir kez). DİKKAT: SD-Turbo modelleri "sadece araştırma" lisanslı → reklam geliri için ticari kullanıma izin veren model (ör. SD1.5 tabanlı LCM-LoRA) seçilmeli.
- Lisans: MIT · Yıldız: ~2,2 bin · Son güncelleme: haber kaydı 18 Ekim 2026 (commit tarihi görülemedi).

## Öneri 2 — stable-diffusion.cpp (leejet) — github.com/leejet/stable-diffusion.cpp
- Ne yapar: C/C++ ile hafif, bağımlılıksız görsel üretimi (SD1.x/2.x, SD-Turbo, SDXL-Turbo, FLUX, Z-Image vb.); "sd-cli" komutu.
- Çözdüğü sorun: Öneri 1 ile aynı (yerel yedek görsel). Python/OpenVINO kurulumu yerine tek ikili dosya; kuantize (4-8 bit) modellerle düşük RAM.
- EKLERSEK SİSTEM ŞÖYLE İYİLEŞİR: yedek görsel oranı ~%0'a; dış servis kesintisinde video yine tam görselle çıkar (tahmini, test edilmedi).
- Entegrasyon: daily.yml'de derleme veya hazır ikili + model önbelleği; render.py'ye subprocess ile "sd-cli -m model -p prompt -o out.png" çağıran fetch_local.
- Risk/zorluk: ORTA-ZOR (derleme/ikili seçimi; CPU hızı sayfada verilmemiş, görülemedi). FLUX gibi büyük modeller CPU'da çok yavaş olur → küçük model şart.
- Lisans: MIT · Yıldız: ~7,8 bin · Son güncelleme: haber kaydı 16 Ekim 2026 (commit tarihi görülemedi).
- Not: 1 ve 2 alternatiftir; ikisinden biri yeter (kolaylık için önce 1).

## Elenen dikkat çekici projeler
- TurkishSpellChecker-Py (starlangsoftware): Türkçe yazım denetimi ('günyüzüne', 'ENUZUNU' sorunlarına uygun) ama son PyPI sürümü 29 Nisan 2026 → 6 ay kuralını geçmiyor; GitHub sayfası okunamadı (fetch limiti). Bir sonraki taramada tekrar bakılabilir.
- DepthFlow (BrokenSource): görselden 3B paralaks video; AGPL-3.0, son güncelleme ~Nisan 2026 (6 aydan eski) ve GPU odaklı → elendi.
- captions-cli, DukeSaputra/caption, whisply, subsai: kelime kelime altyazı araçları; sistemimizde karaoke altyazı zaten var → ek fayda düşük. captions-cli 0 yıldız (yeni/doğrulanmamış).
- Ücretli API isteyen veya etkileşim botu olan hiçbir proje dahil edilmedi.
