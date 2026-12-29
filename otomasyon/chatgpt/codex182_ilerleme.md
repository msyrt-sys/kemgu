# Dalga 182 · yerel koşum

Başlangıç 29 Aralık 2026 20.04 TRT, ARM64. Sabit taban `fde3b687e` (görev), ebeveyn `af92eeb50`. Hareketli entegrasyon dalıyla değil görevin commit'iyle karşılaştırılıyor. Paralel koşum eki uyarınca tam, geniş ve dayanıklılık takımlarını çalıştırmıyorum. Seçici önce yürütmesiz inceleniyor.

1. Döküm ve ölçüm. 1.518 tarif, 3.681,60 sn duvar, iki hata. İlk 40 farklı hedef en uzun tek tarif sırasıyla seçildi. İki okuyucu testi ile kapı kaydı geçti. Yalıtık kopyada ters zaman aralığını kabul ettim, `test_bozuk` rc=1. Yerel ölçümün ayrı tarif ve bağımsız make günlükleri `build/182/once` altında. Sonuç tablosu bulgu belgesinde. İlk seçimin 11 hedefi arasında ARM imajını aynı yola yazan alt yapımlar var. Ölçümle çakıştırılmadı.

Tabanda seri şemsiyenin iki kâhini T010 verdi. `kare135.kem.in` ve `cizim135.kem.in` sekiz argüman gönderirken üretim kodu hasar bilgisini dokuzuncu argümanla birlikte istiyor. İkinci argüman olarak eksik `&h` eklendi. Derleyici tanısı doğru. İlk seçici ön denetimi envanter TSV'sini eşleyemeyip tam takımı seçtiği için çalıştırılmadı.

2. Linux'ta UART ve QMP dosya bildirimleri süreç çıkışında da uyanıyor. D84'ün sınanmış ARM imajını seri ve kabuk alt yapımlarına geçirdim. 4 test geçti. Yalıtık kopyada pidfd açılmasını kapatma rc=1, alt make'e D84_ARM_HAZIR=0 verme rc=2. İlk bozma düzeneğinde Makefile yoktu, ekleyip beklenen hata yolunu ayrıca doğruladım. Seçici 19 kapı istedi. Paylaşılan ARM ürünü nedeniyle uzun ölçümlerle çakıştırılmadı.

3. Seri QMP'de donanım, sürüm143'te kurtarma ile prova, masa141'de dört ayrı komut Make önkoşulu oldu. 5 test ve kapı kaydı geçti. `KEMGU_TARIF_EK=D141_PARCA=masa141_masa` bozmasında kapsam testi 1 != 4 ile rc=1. Kurulum 585,22 sn ve rc=0. Temiz klonun ürettiği derleyici imajların, imajlar da kılavuz oturumlarının önkoşulu olduğu için bu zincir korunuyor.

4. Ölçümlü Linux yapımında bellek ve CPU aynı flock altında ayrılıyor. Dört hassas kapı 12 payın tamamını istiyor. İlk sınama, sekiz sabit iş yedeğiyle 16 GiB'de 6.144 MiB kaldığını ve 12.288 MiB'lik matrisin başlayamadığını yakaladı. Matris sınırları korunarak 1.024 MiB iş yedeği kabul anına taşındı. 9 yerel test, kayıt ve bütçe geçti. 58 koşucu testinde bir atlama. CPU ve bellek koşulları ayrı ayrı devreden çıkarıldı, iki kez "kota aşıldı" ile rc=1. İlk hedef kümesi denetimi 308/308. Şablon onarımından sonra GOP135 36 sahne, GOP139 144 kare ve 68 piksel bozması geçti.

2 ve 4 ek ölçümü. Linux döküm yardımcısını yalnız beklenen panik süreçlerinde bir baytlık çekirdek dökümü sınırıyla devre dışı bıraktım. Dinleyici kapısını borudan okudum. Dizi 134,10 → 8,39 sn, bellek 133,34 → 30,70 sn (son dinleyici kontrolü 30,45). Yalıtık kopyalarda panik yerine başarılı çıkış iki kez rc=1. Bellek üstüne 1.100 MiB ek pay ve eşdeğerlik için üç CPU payı. Seri şemsiye paylaşılan ARM imajıyla 604,14 sn, rc=0.

5. ARM HTTP 152 bağlantı, son dosyada 2.212 kesit, yineleme 0. Oturum 19,46 sn, SMP 19,38 sn ve sessiz PPI kaydı. x86 beş açılış medyanları 460,8/395,4 ms. Çekişme 3 olduğu için rc=0 olsa da süre OLCULEMEDI. 13 test ve açılış karar kapısı geçti. Dört ayrı kopyada yinelenen kesiti kabul etme, yaz/oku eşitliğini kaldırma, alt sınırı 74'e çekme ve konuk süresini sıfırlama ilgili testi ayrı ayrı rc=1 yaptı. Tarihsel iki arıza yerel tabanda üremedi, nedensellik veya G6 sonucu iddia etmiyorum.

4 ek kontrolü. Yerel tek derleyicinin MBR, GPT, PC21 ve NIC matrisleri sırayla tek konuk açıyor. Bellek tablosunun iki derleyici sınırlarını aynen tutup yerel rezervasyonu bir konuğun bütün belleğine ve 1.024 MiB iş yedeğine göre hesapladım. Ayrı test güncel make, kabuk ve Python yürütme biçimini denetliyor. Matris belleğini bir MiB sayma ve 16 GiB havuz tavanını kaldırma rc=1. CPU ve bellek bozmaları yeni sürümde de rc=1. İki konuklu ağ deneyinin rezervasyonu tam.

Konak ölçümünde 131, 173'ün is.kem programını mt_ayir ve mt_iade kitaplığı olmadan oluşturduğu için T002 verdi. Gerçek tarifle aynı birleştirmeden sonra 245 birim, 98.912 denetim ve HEDEF131 BOZMA OK. Konak şemsiyesi 250,65 sn rc=0. Disk deneyi 513,23 sn, 21 gerçek kesinti, tohum 23015. Ölçüm dizinindeki Python başlatıcısı yalnız guckes_kahin.py işçi sayısını bire indirdi.

6. Benzetim ilk geçişi 4/6/8 işte 56,05 / 38,01 / 34,61 dk. 18 test geçti. Kapanış ön kontrolünde belge envanterine iki kapsam dışı satır yazdığımı gördüm. Denetim yalnız kök ve belgeler/ altını kapsıyor. Önceki dalgalar gibi yalnız başlığı bıraktım. Bağ ve 154 yeniden geçti. 158 envanteri ve iki üretilen harita bayat, kapanışta birlikte yenilenecek.
