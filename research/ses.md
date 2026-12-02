# Ses Direktörü — 2026-12-02
Not: Ses dosyalarını DİNLEMEDİM (bulut ortamı); bulgular kod (voicefix.py, render.py speakable/drone) + topics.txt + Metricool'a dayanır, tahmindir.
Metricool IG 14 gün ort. izlenme: Türkçe isimli konular yüksek (Bamsı Beyrek 14,9 sn; Hunlar 8,2; Gök Tengri 7,3), yabancı isimliler düşük (Endurance 4,0; Tutankamon 4,5; Moctezuma 5,4; Rasputin 6,0). Telaffuzla ilişkisi kanıtlı değil ama yabancı isim okunuşu risk.

## Riskli kelimeler (yakın konular → Piper için yazım)
- Shackleton → Şekıltın | Endurance → Endürıns | Machu Picchu → Maçu Pikçu
- Leonardo da Vinci → Leonardo da Vinçi | Herculaneum → Herkulanyum | Moctezuma → Moktesuma
- D.B. Cooper → Di Bi Kupır | L'Anse aux Meadows → Lans o Medovs | Codex Gigas → Kodeks Gigas
- Arthur → Artur | Lusitania → Lusitanya | Hindenburg → Hindenburg (ok) | Dyatlov → Dyatlof
- Pripyat → Pripyat (ok) | Kailasa, Ellora → ok | Rasputin → Rasputin (başlıkta "Raspotin" yazım hatası vardı)
- Romen Diyojen, Alparslan, Bilge Kağan, Mete Han, Tepegöz, Basat, Azrail, Göbeklitepe → Türkçe, sorun beklenmez
- II. Abdülhamid → "ikinci Abdülhamid": speakable zaten düzeltiyor ✔
- 1071, 1452'de, 1959, 2022'de, 7000 → yazıya çevriliyor, ek korunuyor ✔; M.Ö./M.S./Hz./%50/yy. ✔
- zekâ, kâğıt gibi şapkalılar: espeak tr genelde düzgün; düşük risk

## Mevcut düzeltmelerin kapsamadığı durumlar
1. Noktalı binlik: "7.000 yıl" → fix_numbers "7.sıfır", "1.600 yıllık" → "1.altı yüz" olur (000/600 ayrı sayı sanılıyor). Göbeklitepe/İznik konularında risk.
2. Ondalık: "1,5 milyon" → "1,beş milyon".
3. Noktasız kısaltmalar yok: MÖ, MS, ABD, SSCB, NASA, UNESCO, km, kg → harf harf / bozuk okunabilir.
4. Yabancı isim sözlüğü hiç yok; Gemini proofread sadece yazım düzeltiyor, okunuş değil (ve doğru yazımı değiştirmemeli, çünkü altyazıyı da değiştiriyor).
5. Gemini sayıları sahne metninde yazıya çeviriyor → açıklamaya sızıyor ("iki bin on altıda", "dörtyüz yetmişbeş" bitişik/yanlış). Sayıyı yazıya çevirmek zaten fix_numbers'ın işi.
6. Romen rakamı sadece I/V/X/L; noktasız tek "I" ve C/D/M yok (yakın konularda gerek yok).

## Öneriler (hepsi ücretsiz, onay sonrası)
1. voicefix.py: SADECE sese giden r.speakable zincirine PRON sözlüğü ekle ({"Shackleton":"Şekıltın", "Machu Picchu":"Maçu Pikçu", "D.B.":"Di Bi", ...}, büyük/küçük harf duyarsız, kelime sınırlı). Altyazı/başlık doğru yazımla kalır, ses doğru okur. Yeni yabancı konu eklenince sözlüğe 1 satır.
2. voicefix.py fix_numbers başına: "(\d{1,3})\.(\d{3})" → binlik noktayı sil; "(\d+),(\d+)" → "X virgül Y"; MÖ/MS/ABD/SSCB/km/kg için noktasız kısaltma listesi (milattan önce, Amerika Birleşik Devletleri, Sovyetler Birliği, kilometre, kilogram).
3. voicefix.py proofread istemi: "sayıları yazıya çevir" cümlesini kaldır (sayılar rakamla kalsın; altyazı/açıklama temiz, sese fix_numbers çevirir) ve "yabancı özel isimlerin yazımına dokunma" ekle. Tempo (PIPER_SPEED 0.92) ve müzik (drone ~-25 dB altında, ses peak 0.89) iyi; değiştirme. Yalnız açılış "boom"u (0.32, ilk 1,6 sn) hook'un ilk kelimesini maskeleyebilir → dinleyip gerekirse 0.2'ye düşür (render.py drone).
Kaynaklar: shortsfast.com/blog/mix-background-music-under-narration-without-masking-speech, overseeros.com/blog/background-music-volume-under-voiceover (müzik konuşmanın ~15-25 dB altında), tts.ai/voices/piper-dfki-turkish
