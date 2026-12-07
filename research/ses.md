# Ses Direktörü — 7 Aralık 2026
Yöntem: Ses dosyalarını dinleyemedim (Piper modeli bu ortamdan indirilemedi). Bunun yerine metinleri voicefix.py + render.speakable zincirinden geçirdim ve Piper'ın kullandığı espeak-ng (tr) fonemlerine çevirdim. Aşağıdaki hatalar duyulmadı, fonem çıktısında görüldü.
Performans (Metricool IG, 23 Kas–7 Ara, ort. izlenme sn): Bamsı Beyrek 14,9 · Viking 19,8 · Hunlar 8,2 · Kanuni 7,4 · Urban 6,9 | en düşük: Endurance 4,0 · Deli Dumrul 4,2 · Tutankamon 4,4 · Miryokefalon 4,6 · Truva 4,9. Bu farkın sesten mi yoksa konudan mı geldiği verilerden ayrılamıyor.
Not: 30 Kas Reels başlığında "Raspotin" yazıyor (yazım hatası, ses değil; başlık üreten adım kontrol edilmeli).

## Risk taşıyan kelimeler (yazılan → doğru okunuş) — yakın konulardan
- "II. Abdülhamid" cümle başında → "Ikinci" olarak çıkıyor, "ıkıncı" gibi okunuyor → **İkinci Abdülhamid** (GERÇEK HATA, aşağıda öneri 1)
- FBI (D.B. Cooper konusu) → espeak "fbı" diye yutuyor → **Ef Bi Ay**
- CIA → "Ce I A" → **Si Ay Ey**; KGB → "Ke Ge Be" (kabul edilebilir)
- 1914-1918 → "on dört-bin" bitişik, durak yok → **bin dokuz yüz on dört ile bin dokuz yüz on sekiz**
- 100. yıl / 60 ve üstü sıralı sayılar → "yüz" (sıra değil) → **yüzüncü**
- Thomsen (Orhun Yazıtları) → "Th" İngilizce okunuyor → **Tomsen**
- Kailasa → "Ka-i-lasa" → **Kaylasa**
- Washington/Wilhelm gibi W'li isimler → "w" sesi → **Vaşington / Vilhelm** (gelecek konular için)
Doğru çıkanlar (dokunmaya gerek yok): Shackleton, Endurance, D.B., Cooper, Machu Picchu, da Vinci, Herculaneum, Moctezuma, L'Anse aux Meadows, Codex, Arthur, Lusitania, Dyatlov, Hindenburg, Pripyat, Çernobil, Napolyon, Merer, Sfenks, Truva, Petra, Ellora, Romen Diyojen, Alparslan, Kağan (kaan), Göbeklitepe, Derinkuyu, Tepegöz, Basat, zekâ, MÖ, Hz., XVI. yüzyıl, 13'üncü, 1453'te, 1.600, %49,6, 75 kg, 1 m.

## Mevcut düzeltmelerin kapsamadığı durumlar
- render.speakable içindeki roman()/dotted() cümle başında w[:1].upper() kullanıyor; "i" → "I" oluyor (Türkçe "İ" değil). Sadece "ikinci" etkileniyor ama II./2. çok sık (II. Abdülhamid, 2. Dünya Savaşı, II. Mehmed).
- Kısaltma listesinde FBI/CIA/KGB/NATO yok (NATO doğru okunuyor).
- Yıl aralıklarındaki tire ("-", "–") ele alınmıyor.
- Sıralı sayı çevirisi 1–59 ile sınırlı; 60+ ve cümle sonundaki "100." kardinal okunuyor.
- Müzik: drone ortalama -34/-36 dBFS, ses tepe 0,89'a normalize → müzik sesin ~15 dB altında, uygun; ama son mikste LUFS normalizasyonu yok (sadece tepe normalizasyonu), platformlar -14 LUFS bekliyor.
- Tempo: PIPER_SPEED 0.92 (≈%8 hızlı) ve sahne arası 0,25 sn — makul; değişiklik önermiyorum.

## Öneriler (hepsi ücretsiz, uygulama kullanıcı onayına bağlı)
1. voicefix.py, install() içindeki r.speakable satırı: sonuca `re.sub(r"\bIkinci\b", "İkinci", ...)` ekle (veya render.py roman()/dotted() içinde `"İ" if w[0]=="i" else w[0].upper()`). Neden: II. Abdülhamid yakın konuda, şu an yanlış okunacak.
2. voicefix.py PRON/_ABBR2'ye ekle: FBI→Ef Bi Ay, CIA→Si Ay Ey, Thomsen→Tomsen, Kailasa→Kaylasa, Washington→Vaşington; ve `(\d)\s?[-–]\s?(\d)` → `\1 ile \2`. Neden: D.B. Cooper, Orhun, Ellora konuları sırada; altyazı doğru yazımı korur (voice_prep sadece sese uygulanıyor).
3. render.py son ffmpeg adımına (satır ~992, -c:a aac önce) `-af loudnorm=I=-14:TP=-1.5:LRA=11` ekle. Neden: Piper sesi tepeye göre normalize ediliyor, algılanan ses seviyesi videodan videoya değişebilir; Shorts/Reels/TikTok -14 LUFS'a göre ayarlıyor (kaynak: shortsfast.com, dev.to LUFS -14 rehberi).
