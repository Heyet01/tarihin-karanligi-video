# Görüntü Direktörü Raporu — 14 Aralık 2026
Kaynak: render.py + prompts.py (GitHub, 14 Ara), research/*.md, Metricool IG Reels 30.11–14.12 (21 Reels), 3 web araması. Video dosyalarına erişim YOK: görüntü yorumları koddan çıkarıldı, kareler görülmedi.

## Mevcut sistem — güçlü yanlar
- Her sahnede 2 görsel (ALT_SHOTS) + 4 kamera hareketi + ortada tek karede değişim: ~10 farklı kare, durağan değil.
- Karaoke altyazı (Oswald Bold 74px, 7px siyah kontur, konuşulan kelime sarı, en çok 3 kelime) ekranın %58,5'inde: platform UI'sinin dışında, önerilen "~%60 merkez" bandında.
- 3 görünüm (arsiv/sinema/belge) dönüşümlü: şablon tekrarı azaltılıyor. Yer/dönem kartı 2. sahnede.

## Zayıf yanlar (kod kanıtlı)
- İLK KARE KARANLIK: V2 kapalıysa 1. sahne `begin = 1 - ease(lt/0.25)` ile kararmış başlar (t=0'da parlaklık %15) + kapak scrim'i ortayı %55 daha karartır. Akış içinde ilk kare neredeyse siyah görünür. (V2 açıksa sorun yok; hangi modun yayında olduğu koddan anlaşılmıyor.)
- prompts.py 1. sahneye "ortada karanlık sade boşluk" istiyor; bu, en çarpıcı kareyi boş/karanlık bir merkeze dönüştürüyor (kapak yazısı zaten scrim'le okunuyor).
- STYLE metni hem "red classified stamp mark… parchment" hem "no text, no letters" istiyor: model sahte yazı/damga üretebilir; damga zaten render'da ekleniyor (çift damga riski).
- Tüm insanlar "buzlu cam silüet": her videoda aynı görsel imza → YouTube'un Ekim 2026 özgünlük vurgusu ve izleyici yorgunluğu açısından risk.
- Çıkış 720x1280; kaynak görseller 768x1344 (Pollinations) / 576x1024 (Horde). 1080p değil, telefonda yumuşak görünebilir.
- Video sonu başa bağlanmıyor (son kare ≠ ilk kare); döngü/tekrar izleme fırsatı kaçıyor.

## Performans (IG Reels, izlenme / ilk 3 sn sonrası izleme %)
- Yüksek: Zümrüdüanka 1252/%52,0 · Bamsı Beyrek 1603/%49,6 · Babür 135/%46,6 · Truva 164/%44,7
- Düşük: Moctezuma 142/%22,5 · Alamut 137/%26,4 · Yavuz 160/%29,6 · Napolyon 185/%30,3 · Herculaneum 34/%32,3
- Sonuç: 1000+ alan iki video %49,6+ ilk 3 sn; ortalama ~%39. İlk 3 sn sorunu yaygın → ilk kare/kanca en büyük kaldıraç. Hit'ler mitolojik figür/yaratık (tek net özne); düşükler kale/çöl/parşömen gibi geniş sahneler. Görselleri göremediğim için bu ilişki varsayımdır.

## Rakiplerde/trendde tutan görsel kalıplar (web)
- İlk kare bağlamsız anlaşılmalı: "sonucu göster, hazırlığı değil" — tek şaşırtıcı nesne/figür, hareket halinde (vidIQ).
- Döngü: son kare ilk kareye akarsa izleyici farkında olmadan 2-3 kez izliyor; Shorts izlenme süresini ödüllendiriyor.
- Altyazı: kelime kelime vurgulu kalın sans-serif standart; alt %15 ve sağ %10 kaçınılmalı (bizim yerleşim uygun).
- Ücretsiz araç: Pollinations artık anahtar istiyor (gen.pollinations.ai); anonim uç büyük ölçüde kapalı — Horde yedeği kritik.

## Öneriler (hepsi ücretsiz, kullanıcı onayıyla)
1. İlk kareyi aydınlat — render.py, frame döngüsü: `si == 0` için `begin = 0` (kararmadan başla), kapak scrim'ini 0.55→0.35 yap. Neden: kaydırma akışında ilk kare siyaha yakın. Beklenen etki: IG ilk 3 sn oranı %39 ortalamadan %45+'ya.
2. Kanca görselini tek net özneye çevir — prompts.py USR son cümlesi: "ortasında karanlık sade boşluk" yerine "tek, yakın, net özne (figür/yaratık/nesne) üst-orta bölgede, alt yarı sade"; render.py STYLE'dan "red classified stamp mark… parchment texture" çıkar (damga render'da var). Neden: hit'ler tek özneli mitolojik sahneler; sahte yazı riski. Beklenen etki: daha net kapak, daha az görsel bozukluk.
3. Döngü kapanışı — render.py: son sahnenin son ~0,4 sn'sinde 1. sahne görselini (imgs[0]) aynı kamera açısıyla göster. Neden: son kare ilk kareye bağlanınca tekrar izleme artar; prompts.py zaten son soruyu ilk cümleye bağlıyor. Beklenen etki: ort. izleme süresi ve YouTube'da tekrar izleme artışı.
