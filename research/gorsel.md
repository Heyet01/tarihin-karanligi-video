# Görüntü Direktörü Raporu — 7 Aralık 2026
Kaynak: render.py + prompts.py (GitHub main), Metricool IG Reels 23 Kas–7 Ara (20 Reels), bugünkü youtube/instagram/tiktok.md, 3 web araması. Videoların kendisi izlenemedi; değerlendirme kod ve kurallar üzerinden, hangi videonun hangi görünümle (arsiv/sinema/belge, V2) çıktığı bilinmiyor.

## Veri (IG ilk 3 sn sonrası izleme oranı, IGRE28)
- Yüksek: Bamsı Beyrek %49,6 (1.599), Zümrüdüanka %46,7 (337), Kanuni %44,4 (315), Truva %44,3, Rasputin %44,3 (ama 81 izl.)
- Düşük: Moctezuma %22,7, Hasan Sabbah %25,7, Tutankamon %29,5, Yavuz %30,0, Napolyon %30,5. 20 Reels ort. ≈ %38.
- Yorum: düşük olanların çoğu çöl/kum/kale/taş gibi tek tonlu sahneler (WARM sarı-kahve) olabilir; görmeden kesin değil, sadece hipotez.

## Mevcut sistemin güçlü yanları
- Her 3-5 sn görüntü değişiyor + her sahnenin ortasında 2. çekim (yakın plan/kuş bakışı/alt açı): ritim iyi.
- Karaoke altyazı: en fazla 3 kelime, Oswald Bold 74px, siyah kontur 7px, konuşulan kelime sarı; ekran ortasının biraz altında (H*0,585), platform arayüzünün üstünde. Okunurluk kurallara uygun.
- 2 kelimelik dev kapak yazısı (168px) + arkasında karartma; yer/dönem kartı 2. sahnede; ilerleme çizgisi.
- Yüzsüz buzlu cam siluet kuralı: gerçek yüz/telif riski yok, kanala özgü imza.

## Zayıf yanlar
- V2 kapalıyken 1. sahne SİYAHTAN açılıyor (ilk ~0,25 sn parlaklık %15'ten başlıyor) ve kapak karartması üstüne vinyet+parşömen+%82 doygunluk geliyor: ilk kare akışta karanlık/soluk görünür. İlk 3 sn kaybının en olası görsel sebebi.
- Eski STYLE promptu "red classified stamp mark" istiyor ama aynı promptta "no text" diyor; yapay zekâ bozuk sahte yazı üretebilir, üstelik render zaten GİZLİ damgasını kendisi basıyor (çift damga).
- Görseller 768x1344 (Horde yedeğinde 576x1024) üretilip büyütülüyor; Horde'a düşen videolarda bulanıklık olası.
- Altyazı + kapak + damga + rozet + bilgi kartı ilk 3 sn'de üst üste: kalabalık.

## Rakip/trend kalıpları (web, genel rehberler)
- İlk kare tek, net, yüksek kontrastlı bir nesne/siluet; açılışta siyah ekran veya fade yok, ilk karede hareket.
- Altyazıda 2-3 kelime, kalın sans-serif, vurgulu kelime renkli; alt %20 ve sağ kenar (butonlar) boş bırakılmalı.
- Tarih Shorts'larında harita/el yazması/nesne yakın çekimi araya serpiştirmek karışıklığı azaltıyor (prompts.py zaten istiyor).

## Öneriler (hepsi ücretsiz, kullanıcı onayı gerekir)
1. İlk kareyi aydınlat — render.py, frame döngüsü (begin = 1 - ease(lt/0.25) satırı): si==0 için begin=0 yap (V2'deki gibi tam parlaklıkla başla), kapak karartmasını 0,55'ten ~0,40'a indir. Neden: ilk karenin siyah/soluk olması kaydırmaya davetiye. Beklenen etki: IG ilk 3 sn oranı %38 ortalamadan %42+ bandına.
2. Sahte damgayı prompttan çıkar — render.py STYLE: "red classified stamp mark partially visible at the frame edge" ifadesini sil, "subtle aged parchment texture" kalsın. Neden: "no text" ile çelişiyor, bozuk yazı + çift damga riski. Etki: daha temiz, daha az "yapay zekâ" görünen kare.
3. İlk sahnede renk kontrastı kuralı — prompts.py SYS kural 8'e ekle: "İlk sahne color_mode COLD veya karanlık arka planda tek parlak nesne (meşale, altın, kılıç, mühür) olsun; düz kum/taş tonlu geniş plan kullanma." Neden: düşük oranlı videoların çoğu tek tonlu sıcak sahne şüphesi; kontrastlı tek odak akışta göz durdurur. Etki: 1 hafta dene, IGRE28'i önceki haftayla karşılaştır.
