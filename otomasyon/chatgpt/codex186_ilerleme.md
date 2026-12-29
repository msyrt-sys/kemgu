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

22.39–23.01. Test yardımcıları ve envanter ile seçim 32 hedefe çıktı.
İlk geçişte yüzey haritası yeniden bayattı. Dalga 173 kaynağını her
ELF kapısının okuduğunu varsayan 159 kapılı eşleşmeyi ayırdım. Gerçek
kullanıcılar için konak ve seri x86 seçiliyor. Yüzey haritasında yalnız
415 → 416 kaldı. 65 üretilen dosya güncel.

23.01–23.25. Hazır ARM imajında calistir_hizos186 4 saniyede geçti.
Son `make -j2 -k test_secili TABAN=7ce4aa100` 23.02.07–23.25.12,
32 hedef, çıkış 0. Bu süre seçili hedeflerin toplamıdır. Yeni kapı
süre eşiği kullanmıyor.

- Doğrudan veya seçili şemsiyelerde calistir_hizos186, calistir_hiz174,
  calistir_hiz176, calistir_hiz179, calistir_onarim181, calistir_arm_smp,
  calistir_kem_os_arm ve calistir_kem_os_arm_ag geçti.
- calistir_sabotaj158, calistir_kapi_kayit (993 kapı), calistir_kapi178,
  calistir_uretilenler, calistir_belge_baglari, calistir_belge154,
  calistir_kapi_secici ve calistir_chatgpt_kopru (kart + 322 test) geçti.
- calistir_kapi_kapsam, calistir_kapi_butcesi, calistir_tarif_tasinabilir
  ve `make -j1 -f tests/drivers/Makefile.drivers lint` geçti.
  Koşucu birimlerinde 58 testin biri shellcheck bulunmadığından atlandı.
- Son seçimde 10 düşük RAM açılışında üst bellek adımı ve normal kullanıcı
  için tarih satırı atlandı. Dört süreçli paralellik ek ölçümü tek başına
  CPU=0,99 altında 1,015, son seçimde CPU=1,00 altında 1,722 verdi.
  İkisi de OLCULEMEDI. Eşik değişmedi, SMP hızlanması çıkarılmadı.
- Kapsam denetimi 7ce4aa100 üzerinden yapıldı. 25 dosya izinli. Üretilen
  yüzey haritası ve 158 envanteri son ayrı commit'te. Yalnız yerel
  commitler var. Tam, geniş ve dayanıklılık koşumları entegrasyona kaldı.
