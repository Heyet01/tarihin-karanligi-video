# Prompt Direktörü — 14 Aralık 2026
Okunan (hepsi bugün tarihli, GitHub main): prompts.py, research/hikaye.md, gorsel.md, ses.md, youtube.md, instagram.md, tiktok.md. Eksik dosya yok.
İlke: küçük, tek tek ölçülebilir değişiklik. 1 ve 3 aynı metriği (IG ilk 3 sn) etkiler: AYNI ANDA UYGULANMASIN; önce 1 (7 gün), sonra 3. Değişiklik 2 bağımsız, hemen uygulanabilir.

## Değişiklik 1 — Kanca: süreç sorusu yasağı (kaynak: HİKAYE + INSTAGRAM; TIKTOK ile uzlaştırıldı)
Yer: SYS, kural 3, şu cümlenin HEMEN SONRASINA: İlk cümle ya şok edici bir soru ya da inanılmaz bir iddia olsun; mümkünse sonucu veya çelişkiyi en başta söyle.
Eklenecek metin: İlk cümle X, Y'yi nasıl aldı, nasıl geçti veya nereye gitti gibi bir süreç sorusu OLMASIN; soru kullanacaksan bir ölüm, kayboluş veya tuhaf bir durum hakkında olsun, aksi halde konudaki en tuhaf somut durumu isimle birlikte kısa bir iddia olarak söyle (örn. Kaf Dağı'nda bir kuş saklanıyordu.).
Neden: IG en kötü 3 (Moctezuma %22,5, Alamut %26,4, Yavuz-Sina %29,6) süreç sorusu; en iyi 3 (%46-52) isim + tuhaf durum. TikTok'ta iyi giden nasıl öldü soruları serbest bırakıldı. Başlık kuralına dokunulmadı (YouTube'da Yavuz-Sina 2. en iyi; başlıkta çelişki var).
Ölçüm: Metricool IG Reels ilk 3 sn oranı (IGRE28), 7 gün / en az 10 Reels. Taban ~%39 ortalama; hedef %45+. %35 altına düşerse geri al (kanca bloğu dersi).

## Değişiklik 2 — Hükümdar sıra sayıları yazıyla (kaynak: SES)
Yer: SYS, kural 7, şu cümlenin HEMEN SONRASINA: 7) Rakamları ve yılları yazıyla yaz (örn. on altıncı yüzyıl).
Eklenecek metin: Hükümdar sıra sayılarını text alanında Romen rakamıyla değil yazıyla yaz (örn. İkinci Abdülhamid, Dördüncü Murad, Üçüncü Ahmed); yabancı adları Türkçe okunuşuyla yaz (örn. Lui).
Ek düzeltme (aynı değişiklik): kural 2 örneğindeki On yedinci yüzyılda IV. Murad kahveyi yasakladı. cümlesi şununla değişsin: On yedinci yüzyılda Dördüncü Murad kahveyi yasakladı.
Neden: Ses direktörü cümle başında II. -> Ikinci (yanlış ı) hatasını espeak çıktısında gördü; 7 Ara'da da bildirildi, II. Abdülhamid konusu sırada. Şu an SYS'teki örnek bile Romen rakamı kullanıyor. Risk ~0 (ekrandaki altyazı da okunuşla aynı olur). render.py düzeltmesi (İ harfi) yine önerilir ama kod değişikliği; bu prompt tarafı güvence.
Ölçüm: sonraki 6 videonun (3 gün) sahne metinlerinde Romen rakamı sayısı = 0; II. Abdülhamid videosunda İkinci doğru okunuyor mu (kullanıcı 1 dinleme).

## Değişiklik 3 — Kapak karesi tek net özne (kaynak: GÖRÜNTÜ) — Değişiklik 1'in 7 günlük ölçümünden SONRA
Yer: USR, son cümle değişsin: 1. sahnenin görseli kapak olacağı için en çarpıcı kompozisyon olsun ve ortasında yazı için karanlık sade bir boşluk bırakılsın.
Yerine tam metin: 1. sahnenin görseli kapak olacağı için tek, yakın ve net bir özne (figür, yaratık veya nesne) ekranın üst yarısında dursun; yazı için orta ve alt bölge sade ve koyu kalsın; geniş manzara, kale veya çöl panoraması kullanma.
Neden: IG hit'leri tek özneli mitolojik sahneler; düşükler geniş kale/çöl/parşömen sahneleri (direktör görselleri görmedi: varsayım). Şu anki metin en çarpıcı kareyi boş merkeze çeviriyor. Kapak yazısının okunurluğu korunuyor.
Ölçüm: IG ilk 3 sn oranı (IGRE28), değişiklik 1'den sonraki 7 gün; kapak yazısı okunuyor mu ilk 2 videoda gözle kontrol.

## Elenen öneriler
- Kapanışta A mı B mi yerine dönüşümlü kapanış (Hikaye): kural 5 zaten ilk cümleye bağlanmayı istiyor; aynı hafta 3. değişiklik ölçümü karıştırır. Sonraki tura.
- 1. BÖLÜM yerine TEK PARÇA (Hikaye): yüksek etkili ama format brief/kodda seçiliyor, prompts.py değil. Önce 19:00 videosunun 6 Ara'dan beri neden yayınlanmadığı kontrol edilmeli (YouTube + IG aynı bulgu).
- Başlıkta nasıl öldü / Türk hükümdarı + engel + Nasıl formülü (TikTok, YouTube): platformlar çelişiyor, IG'de Nasıl başlıkları en dipte. Bekle.
- Videoda bilmeyen arkadaşına gönder CTA'sı (IG, TikTok): son sahne kuralıyla çakışır, paylaşım tabanı ~0; ayrı test olarak sonra.
- Başlıkta Sır/Sırrı sınırı (Hikaye): düşük etki, kural 10 kısmen kapsıyor.
- render.py / voicefix.py ilk kare parlaklığı, döngü karesi, okunuş düzeltmeleri (Görüntü, Ses): prompts.py dışı kod değişiklikleri; Araştırma Müdürü ayrıca değerlendirsin.
- Fatih Reels 9 izlenme: dağıtım sorunu olabilir, prompt konusu değil.
