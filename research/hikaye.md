# Hikaye Direktörü Raporu — 7 Aralık 2026
Kaynak: Metricool IG Reels 23 Kas–7 Ara (20 video: IGRE02/03/23/24/28), prompts.py, research/youtube|instagram|tiktok.md (üçü de bugün tarihli), state/tiktok.json, 2 web araması. Not: konuşulan ilk cümleler veride yok; kanca için başlık + açıklama vekil olarak kullanıldı.

## İlk 3 sn sonrası izleme oranı (IGRE28)
En iyi 3:
- Bamsı Beyrek'in Yıllar Süren Esaret Sırrı — %49,6 | 1.599 izl. | ort. 14,9 sn
- Zümrüdüanka Kuşunun Gizlendiği Kaf Dağı — %46,7 | 337 izl. | 6,5 sn
- Kanuni'nin Zigetvar'da Saklanan Kalbinin Sırrı — %44,4 | 315 izl. | 7,4 sn
En kötü 3:
- Moctezuma'nın Kayıp Hazinesi Nereye Gitti? — %22,7 | 140 izl. | 5,2 sn
- Hasan Sabbah Alamut'u Nasıl Aldı? — %25,7 | 134 izl. | 5,6 sn
- Tutankamon'un Mezarındaki Gizemli Lanet — %29,5 | 89 izl. | 4,4 sn
Fark: iyiler = tek kişi/varlık + saklanan SOMUT bir şey (esaret, kalp, dağ), iddia gibi isim cümlesi, Türk destanı/tarihi. Kötüler = "Nasıl/Nereye" süreç sorusu (strateji, lojistik) veya yıpranmış yabancı klişe (lanet, hazine).
Kalıp ortalaması: soru/"Nasıl" başlıklı 8 video ort. %32,1 (Yavuz 30,0, Napolyon 30,5, Piramit 34,1, Petra 34,7, Deli Dumrul 34,6, Rasputin 44,3 dahil); isim cümlesi/iddia başlıklı 12 video ort. %41,5.
İzlenme süresi: 20 videonun 17'si 4–7 sn ort. izlenmede; yani izleyici çoğunlukla 2. sahnede gidiyor. İstisna Bamsı (14,9 sn): kişisel, duygusal bir kayıp (düğün gecesi esaret).
TikTok'ta 14 günde yorum/paylaşım 0; kapanış sorusu yorum getirmiyor. state/tiktok.json: 6 Ara Sfenks videosu posted:false.

## Mevcut senaryo kuralları
İşe yarayan: kanca ≤6 kelime, yılsız, somut isim zorunluluğu; 5/6/7 sahne ve kelime sınırları (18–27 sn); her sahne tek cümle; ilk sahne en çarpıcı görsel; rivayet/efsane etiketi.
Zayıf: (a) promptun tüm kanca örnekleri soru ("Roanoke kolonisi nereye kayboldu?", "Kahveyi yasaklayan padişah kimdi?", "Bir padişah halkını neden gizlice izledi?") → model soru/"Nasıl" kalıbına kayıyor, veride bu kalıp ~9 puan geride. (b) 2. sahne "kim, nerede, ne zaman" = kuru bilgi; düşüş tam burada. (c) Kapanış "A mı, B mi?" soyut (deha mı cesaret mi) → yorum 0. (d) Başlık kuralı da "merak boşluğu" diyor ama iddia/soru tercihini belirtmiyor.
Web (genel kanca rehberleri): ilk 3 sn'de sonucu/çelişkiyi vermek, izleyiciye kişisel bahis göstermek ve açılan merak döngüsünü videonun ortasında yeniden açmak tutmayı artırıyor.

## 3 öneri (uygulama kullanıcı onayına bağlı)
1. Ne: Kanca ve başlık örneklerini iddia/isim cümlesine çevir; varsayılan kalıp "[Kişi]'nin [saklanan somut şey]i" (ör. "Kanuni'nin kalbi Zigetvar'da gömüldü."); "Nasıl/Nereye/Kim" sorusunu ikinci tercih yap. Neden: iddia başlıklar %41,5, soru başlıklar %32,1. Etki: ilk 3 sn oranı ortalamada %35 → %40+.
2. Ne: 2. sahneyi "kim/nerede/ne zaman" yerine "bedel/kişisel risk" sahnesi yap: özel isim kalsın ama cümle bir kaybı veya tehlikeyi söylesin; 3. sahnede ikinci küçük merak sorusu aç. Neden: ort. izlenme 4–7 sn, kopuş 2. sahnede; tek duygusal anlatı (Bamsı) 14,9 sn aldı. Etki: ort. izlenme süresi 5–6 sn → 8+ sn.
3. Ne: Kapanış sorusunu soyut kavram yerine izleyicinin kendisine yönelt ve tek kelimeyle cevaplanabilir yap ("Sen olsan Beyrek gibi beklerdin, kaçardın? Tek kelime yaz."). Strateji/lojistik konularda bile hikayeyi tek bir insanın kaybı üzerinden kur. Neden: 14 günde TikTok yorum/paylaşım 0; en iyi videolar ölüm/esaret/kayıp temalı. Etki: ilk yorumların gelmesi, döngü ve tamamlama artışı.
