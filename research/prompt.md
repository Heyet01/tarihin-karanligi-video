# Prompt Direktörü Raporu — 7 Aralık 2026
Okunanlar (hepsi bugün tarihli): prompts.py, hikaye.md, gorsel.md, ses.md, youtube.md, instagram.md, tiktok.md. Eksik dosya yok.
İlke: küçük ve tek tek ölçülebilir değişiklik. 1 ve 2 aynı anda ilk 3 sn'yi etkilediği için ARALARINDA 1 HAFTA bırakılmalı (önce 1, sonra 2); 3 her an eklenebilir.

## Değişiklik 1 — Konuşulan kancada iddia cümlesi öncelikli (Hikaye)
Yer: SYS kural 3, şu cümlenin YERİNE: İlk cümle ya şok edici bir soru ya da inanılmaz bir iddia olsun; mümkünse sonucu veya çelişkiyi en başta söyle.
Yeni metin: İlk cümle tercihen tek bir kişi ve onun saklanan, kaybettiği veya yasakladığı somut bir şey üzerine kurulu inanılmaz bir iddia cümlesi olsun (örn. Kanuni'nin kalbi Zigetvar'da gömüldü.); Nasıl, Nereye gibi süreç soruları yalnızca ikinci tercihtir; mümkünse sonucu veya çelişkiyi en başta söyle.
Not: Sadece sesli ilk cümle değişir; başlık kuralına (USR title) dokunulmaz, çünkü YouTube'da soru/nasıl başlıkları iyi gitti (Yavuz 454).
Beklenen etki: IG ilk 3 sn oranı (IGRE28) 20 Reels ort. %38 → %40+ (iddia kalıbı %41,5, soru kalıbı %32,1).
Ölçüm: 7 gün (14 video) IGRE28 ortalaması önceki 7 günle; ikincil: IG ort. izlenme sn.

## Değişiklik 2 — İlk sahnede kontrastlı tek odak (Görüntü)
Yer: SYS kural 8, İlk sahne en çarpıcı görüntü olsun. cümlesinin SONRASINA.
Yeni metin: İlk sahne karanlık bir arka plan önünde tek bir parlak, net odak nesnesi göstersin (meşale, altın mühür, kılıç, kandil, taç gibi) ve color_mode COLD olsun; ilk sahnede düz kum, taş veya çöl tonlu geniş plan kullanma.
Beklenen etki: akışta ilk karenin soluk görünmesini azaltmak; IGRE28 +2-3 puan (hipotez: düşük oranlı videolar tek tonlu sıcak sahneler).
Ölçüm: Değişiklik 1'den 1 hafta SONRA başlat; 7 gün IGRE28 ortalaması bir önceki haftayla. Düşüş olursa geri al.

## Değişiklik 3 — Sıra numarası ve kısaltma yazımı (Ses)
Yer: SYS kural 7, Rakamları ve yılları yazıyla yaz (örn. on altıncı yüzyıl). cümlesinin SONRASINA.
Yeni metin: Hükümdar sıra numaralarını Roma rakamıyla değil yazıyla ve büyük harfle yaz (örn. Dördüncü Murad, İkinci Abdülhamid); FBI, CIA gibi kısaltmaları kullanma, kurumun adını Türkçe açık yaz; yıl aralığında tire kullanma, iki yılı ile bağlacıyla yaz.
Ek: aynı kuraldaki örnek senaryoda IV. Murad yazımı Dördüncü Murad olarak güncellenmeli (örnek, kuralla çelişmesin).
Beklenen etki: espeak'in Ikinci, fbı, bitişik yıl aralığı hatalarını kaynağında önlemek; voicefix kod değişikliğine gerek kalmadan.
Ölçüm: 7 gün boyunca üretilen senaryolarda Roma rakamı/kısaltma/tire sayısı = 0 (scenes text kontrolü); izlenme metriği beklenmez.

## Elenen öneriler
- Görüntü 1-2 (ilk kare siyahtan açılış, sahte damga): render.py kodu, prompt dışı; ayrı kod önerisi olarak kalsın, etkisi büyük olabilir.
- Ses 1-3 (voicefix/loudnorm): kod değişikliği; 3 numaralı değişiklik prompt tarafını kısmen kapsıyor.
- Hikaye 2 (2. sahneyi bedel/risk sahnesi yapmak): akış yapısında büyük değişiklik, eski kanca bloğu dersi nedeniyle ertelendi; Değişiklik 1 ölçüldükten sonra değerlendirilsin.
- Hikaye 3 ve TikTok 3 (kişisel iki seçenekli kapanış): kural 5 zaten kapsıyor (Sen olsan... örneği var).
- YouTube 2 (başlıkta soru) ile Hikaye 1 çelişkisi: başlık serbest bırakılıp yalnız sesli kanca değiştirilerek çözüldü.
- Instagram 1 (son 2 sn ekran yazısıyla gönder çağrısı): render tarafı, prompt değil.
- Instagram 2, TikTok/YouTube konu listeleri: konu SYS'te değil brief'te seçiliyor.
- Instagram 3 ve TikTok 2 (niş hashtag, açıklamada aranabilir kelime): USR açıklama kuralı; bu hafta SYS değişiklikleriyle karışmasın diye ertelendi.
- YouTube 1/3, TikTok 1 (yayın saati, 0 izlenme kontrolü, aylık limit): operasyon, prompt değil.
