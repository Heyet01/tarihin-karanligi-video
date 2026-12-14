# Ses Direktörü — 14 Aralık 2026
Yöntem: Ses dosyalarını DİNLEMEDİM (bu ortamdan videoların sesine erişim yok). Yakın konulardaki ifadeleri voicefix.py + render.speakable zincirinden geçirdim, çıkan metni Piper'ın kullandığı espeak-ng (tr) fonem çıktısıyla kontrol ettim. Aşağıdaki hatalar duyulmadı, fonem çıktısında görüldü.
Son videonun anlatım metni state/tiktok.json'da yok (sadece başlık/açıklama), o yüzden Karakoncolos metni kontrol edilemedi.
Performans (Metricool IG Reels, 30 Kas–14 Ara, 21 Reels): ort. izlenme süresi ~7,0 sn (medyan ~5,9). Hit'ler: Viking 19,2 · Bamsı Beyrek 14,9 · Zümrüdüanka 8,1. En düşük: Deli Dumrul 4,2 · Fatih 4,3 · Karakoncolos 4,7. Seste konuya göre değişen bir ayar yok; farkın sesten mi konudan mı geldiği bu veriden ayrılamıyor.

## Risk taşıyan kelimeler (yazılan → doğru okunuş)
- "II. Abdülhamid" cümle başında → "Ikinci" oluyor, espeak "ıkinci" (ɯkɪndʒɪ) okuyor → **İkinci Abdülhamid** (7 Aralık'ta da bildirildi, hâlâ düzeltilmemiş; topics.txt'te sırada)
- "II.Mehmed / II. Bayezid" cümle başında → aynı hata → **İkinci ...**
- "1914-1918" → "on dört-bin" birleşik okunuyor → **bin dokuz yüz on dört ile bin dokuz yüz on sekiz**
- "100. yıl" / 60 ve üstü sıra sayısı → "yüz" (sıra değil) → **yüzüncü**
- "Ahmed III", "Louis XIV" (sonda Romen rakamı) → harf harf okunur → **Üçüncü Ahmed / On Dördüncü Lui**
- "CIA" → "cıa" (dʒɯa) → **Si Ay Ey**; "Louis" → "Lo-u-is" → **Lui**
- "Kailasa" (Ellora konusu) → "Ka-i-lasa" → **Kaylasa**
- "hâlâ" → "hala" (ince l kayboluyor) — küçük risk, öncelik değil
Doğru çıkanlar: Tutankhamun, Moctezuma, Machu Picchu, da Vinci, Herculaneum, L'Anse aux Meadows, Codex Gigas, Dyatlov, Lusitania, Hindenburg, Pripyat, Lalibela, Bayezid, Kiros, Göbeklitepe, MÖ/M.Ö., 1071'de, 734'te, 12.000, %40, 1,57 m, IX./XIV./13. yüzyıl.

## Mevcut düzeltmelerin kapsamadığı durumlar
- render.speakable içindeki roman() ve dotted(): cümle başında w[:1].upper() kullanıyor; Python "i".upper() = "I" (Türkçe İ değil).
- Yıl aralığındaki tire ("-", "–") ele alınmıyor; sıra sayısı sadece 1–59.
- Ada ARDINDAN gelen Romen rakamı yakalanmıyor (sadece "III. Ahmed" biçimi).
- _ABBR2'de CIA/FBI yok; PRON'da Louis/Kailasa yok.
- Müzik: drone tepe ≈0,08 → sesin (0,89) ~21 dB altında, kaynaklardaki 18–24 dB aralığında: değişiklik gerekmiyor. Açılıştaki 58 Hz "boom" (0,32) kanca cümlesinin altında ama telefon hoparlöründe çok az duyulur; risk düşük.
- Tempo: PIPER_SPEED 0.92 (~%8 hızlı) + sahne arası 0,25 sn; belgesel anlatımı için önerilen ~135–165 kelime/dk aralığıyla uyumlu görünüyor (süre ölçülemedi). Değişiklik önermiyorum.

## Öneriler (ücretsiz; uygulama kullanıcı onayına bağlı)
1. render.py speakable → roman() ve dotted(): `w[:1].upper()` yerine `("İ" if w[0] == "i" else w[0].upper())`. Neden: "II. Abdülhamid" konusu sırada; aksi halde "Ikinci" yanlış okunacak.
2. voicefix.py voice_prep / _ABBR2: `(\d{3,4})\s?[-–]\s?(\d{3,4})` → `\1 ile \2`; sonda Romen rakamı için `\b(Ahmed|Mehmed|Murad|Selim|Bayezid|Mustafa|Osman|Louis)\s+([IVX]{1,4})\b` → sıra sayısı + ad; PRON'a "Louis": "Lui", "Kailasa": "Kaylasa", _ABBR2'ye CIA→"Si Ay Ey", FBI→"Ef Bi Ay". Neden: yakın konulardaki tek kalan okunuş hataları.
3. voicefix.py install(): seslendirmeden önce q/w/x içeren veya th/sh/ch/ph/gh barındıran kelimeleri log'a "okunuş kontrol:" diye yaz (sadece log, ses değişmez). Neden: yeni yabancı isimler PRON'a eklenmeden yayına çıkmasın; Gemini düzeltmesi isimlere dokunmuyor.
