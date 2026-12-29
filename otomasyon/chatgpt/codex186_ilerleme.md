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

22.10–22.13. Oluştur/sil için değişmeyen FSInfo yazımları ayrıldı.
Yeniden derlenen ARM kaynağı 15 çift ölçülen geçici kaynakla bire bir
aynı. hiz174 ve hizos186 geçti. Taban beş ölçüde, yalnız bu son düzeltme
geri alınınca 56 yazma ve 32 flush ile kırmızı. 488 baytlık karşılaştırma
bozması konaktan iki ayrı yolla sayılan boş kümelerde 1 farkla yakalandı.
Dört bozma da geçici kopyadaydı, nesneleri kaldırıldı. Derleyici kusuru
gözlenmedi.

## 4. Kalan fark ve kapanış

15 çift KVM ve konak Linux medyanları, sayaçlar, sınırlar ve ayırıcı
gerektiren tasarımlar docs/drivers/codex186_bulgular.md içinde.
Kök ve belgeler altında elle yazılmış yeni metin yok. Bu nedenle belge
envanterinde yalnız başlık var. Görevde ayrıca bir ek havuz listelenmiyor.

22.14–22.33. Yüzey haritası 415 → 416. Seçiciye üç ek desenin
çakışması giderildikten sonra 26 hedefli test_secili yeniden koştu.
Ağ, iki derleyici, ARM ve HIZOS186 geçti. SMP paralel ölçümü CPU=1,00
altında 1,389 ile yine OLCULEMEDI. Başarısız dört alt kapıyı ayırdım.

22.32–22.39. Ek geri alma deneyi üç ayrı birleşik imajda yalnız ilgili
sayacı bozdu. Eski boru 8 423 925 komut, eski temizleme 7 240 325 komut,
penceresiz okuma 967 ve 181 istek. FSInfo öncesi imajla birlikte dört
bağımsız geri alma da kırmızı. Toplam disk komutunda +%4,31 maliyet var.

- Hedef131 ham hizos173/is.kem için mt_ayir ve mt_iade tanımlarını
  almıyordu. Normal koşucunun eklediği kitaplığı yalnız bu dosya için
  ekledim. 245 birim ve 98 863 işlev/simge/imza geçti.
- Kabuk116 süreç çıkışıyla ARM TCP kapanışını eşzamanlı sayıyordu.
  Dinleyici ve FD hemen bırakılıyor. Tek kabul edilmiş akışa son ACK
  ve TIME_WAIT için süre tanındı. Tüm tablo yine sıfır olmalı.
  ARM64 ve x86_64 bir ve dört vCPU, 152 komut eşit.
- Masa135 ve Masa139 için iki şablonda eksik hasar parametresi eklendi.
  İlk düzeltmede tut olayı 0 glif çıktı. Toplu çizim yolu sayaçtan
  geçmiyordu. Bağlamdaki sayaca bağlandı ve 41 glif doğrulandı. Bütçe
  değişmedi. 36 sahne, 22 olay ve 144 kare geçti.
- Kapsam, bütçe ve taşınabilirlik geçti. Geniş koşum kaydı bulunmadığı
  uyarısı alındı. Çizim sayacı değişince bayatlayan 158 envanteri yalnız
  araçla yenilendi. 846 kayıt, 121 çözülemedi, 0 hata.
