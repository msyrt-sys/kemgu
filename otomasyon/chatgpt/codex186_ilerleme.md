# Dalga 186 · yerel ilerleme

Taban `7ce4aa100` (paket 117 üzerine görev). 29 Aralık 2026, TSİ.
Paylaşımlı koşumda tam, geniş ve dayanıklılık takımları çalıştırılmadı.

## 1. Ölçüm

21.45–21.56. KVM açılışı ve dokuz çift ölçüm geçti. İlk tabloda en büyük
farklar oluştur/sil, iki sıcak okuma, listeleme ve TCP aktarımında.
Linux konak. İlk sunucu denemesinde süreli recv tek parça dönmedi.
Tam boyu döngüyle toplayıp bütün baytları denetledim. TCP_NODELAY ile
Linux'ta gecikmeli ACK kaynaklı yaklaşık 40 ms bekleme ayrıldı.

`make -j1 test_secili TABAN=7ce4aa100` altı hedef seçti. ARM şemsiyesi
ve belge kontrollerinden sonra üç konuk kaynağı kök grafında görünmedi.
Birleştirilen girdileri .kem.in şablonlarına taşıdım. Kayıt, üretilenler
(65 güncel) ve seçici tekrar geçti. Beş düşük RAM açılışında üst bellek
alt deneyi atlandı. İlk ölçümde süre kabul eşiği kullanılmadı.

## 2. Maliyeti ayırma ve iyileştirme

22.00–22.03. Ayrı imajda denenen tek sektör önbelleği, 64 baytlık
temizleme döngüsü ve iki parçalı boru kopyası üretim çekirdeğine alındı.
ARM imajı ve hiz174 geçti. KVM'de profil, TCG'de komut ve QMP'de iş
sayıları ayrı toplandı. İlk 15 çifte göre yalnız okuma önbelleğiyle
oluştur/sil 12,47 → 13,52 ms. Bu iş için FSInfo aşamasını ayrıca ölçtüm.

## 3. Geri alma ve değişmezler

22.03–22.08. Taban imajında QMP okuma sayıları 967 ve 181, TCG sayfa
ve boru işlevleri 7 240 325 ve 8 423 925 komut. Kapı dördünü de reddetti.
Ayrı derlenen üç bozuk çekirdekte sırasıyla yazma nesli 15, boru bit
bozması 46, eski sürecin son sözcüğü 41 çıkışıyla yakalandı. Sıcak
imajla HIZOS186 OK. Yeni kapı ARM alt yapımına bağlı.

`make -j1 test_secili TABAN=7ce4aa100` 26 hedef seçti. 22.03–22.10.
HIZOS186 ve ARM işlev denetimleri geçti. Dört süreçte 1,22 hızlanma,
CPU=1,00 altında OLCULEMEDI. Üretilen yüzey haritası yeni kapı nedeniyle
bayat olduğundan seçim burada durdu. Tablo yenilemesi son ayrı commit'e
bırakıldı.
