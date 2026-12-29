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

6 son ölçüm. Dökümde bulunmayan ARM masa eşliği tarifi 2,301 sn. 170 ve 174 ek tariflerini de ölçtüm. Yalnız süreye göre sıralamada kabul bekleyen kabuğun da yuva tuttuğu senaryo 8 işte 37,33 dk. Kaynak payı ağırlığı ve hassas kapıların sona alınmasıyla 4/6/8 işte 56,11 / 39,69 / 34,72 dk. Uygun iş öne geçerse 56,11 / 38,04 / 33,41 dk. Sıra değişiminde 308 kök korundu. Önkoşul, CPU payı, bellek payı, sıra ve üst zaman aralığı bozmaları beş kez rc=1. Gerçek iki işlik küçük alt yapımda kilit devri ve çakışmama geçti. 22 test 1,69 sn. Süreç turu 152'nin 5 testi, ARM masa eşliği, ARM sabotaj104 ve SMP kilit de geçti.

Bütçe sınamasını ikinci kez ölçüm kabuğunun içinden çalıştırdığımda bağımsız alt havuzlara taşınan ortam bayrağı dört hataya yol açtı. Kipi havuz dizinine bağladım. Ayrı çağrıda, ağırlıklı tek işte ve profil açık iki işte 22 + 58 test geçti (58 içinde shellcheck kurulu olmadığı için bir atlama). Profilde yalnız hızlı kapı ve bütçe vardı. Kapsam için yasak takımları çağırmadım.

## Kapanış · 29 Aralık 2026 21.36 TRT

- [x] 1 · 20.09'da okuyucunun iki testi geçti. 21.32'de 40 farklı kapının süre, CPU ve RSS tablosu tamamlandı. Ters aralık kırmızı.
- [x] 2 · 20.13'te ilk dört test geçti. Sessiz çıkış ve ARM paylaşımı bozmaları kırmızı. Panik yerine başarılı çıkış iki kâhinde de kırmızı. 20.45'te dosyasız QMP uyanması eklendi.
- [x] 3 · 20.15'te beş test geçti. Masa parçasını kaldırma kırmızı. 21.25'te gerçek iki işte tek ARM üretimi, iki doğrulama, 259 başarılı zaman satırı. Seri 604,06 → 319,11 sn. Kabuk 78,79 sn tamamen örtüştü. İkili duvar 357,85 sn.
- [x] 4 · 20.20'de dokuz test geçti. CPU payı, toplam bellek, matris ve havuz tavanı bozmaları kırmızı. MBR, GPT, NIC ve PC21 geçti. APIC ve akıcılık yaklaşık %40 ve %36 CPU, E1000e %93. Son ağırlıklar bu ölçümleri içeriyor.
- [x] 5 · 20.33'te 13 test geçti. Dört konuk bozması kırmızı. 21.30'da HTTP 152 bağlantı ve 2.214 kesit, oturum FAT/UTF-8, SMP 12 yapılandırma ve beş x86 açılışında işlevsel sonuçlar başarılı. Son medyanlar 424,6/369,8 ms. Çekişme 3 nedeniyle OLCULEMEDI. 21.35'te de dış çekişme bitmedi. Sessiz süre kararı yok.
- [x] 6 · 20.42'de 18 test geçti. Beş benzetim bozması kırmızı. Son 22 testlik kapı 1,49 sn. Nihai J=4/6/8 hesabı uygun iş öne geçerse 56,11 / 38,05 / 33,69 dk. Bekleyen kabuk yuva tutarsa 56,23 / 39,73 / 34,81 dk. Önceki sayılar ara ağırlıklara aittir.

VARSAYIM · Sıralama ölçütü tek tarifin süresi. Eski üç ARM üretimi için ortalama, tekrarlanan alt tarifler için şemsiye sınırı kullanıldı. Benzetim 16 GiB kullanılabilir bellekle başlıyor. Kurulumdaki temiz klon ve komut sırası korundu. Farklı CPU, dış yük ve önbellek nedeniyle G6 sonucu bu ölçümden çıkarılamaz.

İki yerel ölçüm sırası kullandım. İkinci sıraya devredilen bölümün tekrarına gelmeden ilk make'i durdurdum (sıra rc=143, UEFI kabuk ikinci sırada rc=0). Kabuk14'ün iki konuklu bölümünde ikinci sırayı beklettim. Bu kapıyı ayrıca bir işçiyle ve beş turun hepsiyle kesintisiz ölçtüm, 155,24 sn. İkinci sırada belge15'in önkoşulu bayat haritaları yakaladı. Kapanışta yalnız araçlarla yeniledim. Belge15 tekrarında sekiz kaynak, 178 komut, rc=0. İki başarısız ilk kapının onarımı ve yeniden sonuçları yukarıda.

Paralel koşum eki gereği bölüm aralarında seçiciyi yürütmesiz okudum. Son `--taban fde3b687e` seçiminin 29 hedefini kendi ölçüm, teyit ve kapanış komutlarıyla kapsadım. Toplu test_secili ve yasaklanan tam, geniş ve dayanıklılık takımları çalışmadı. Dış koşucuya bağlanmadım. Kapsam tabana göre 36 dosya, izin dışı 0. Görev metninde ayrı bir ek havuz bulunmuyor.

Kapanışta 12/12 başarılı. `calistir_takim182`, `calistir_sabotaj158`, `calistir_kapi_kayit`, `calistir_kapi178`, `calistir_kapi_kapsam`, `calistir_kapi_butcesi`, `calistir_uretilenler`, `calistir_belge_baglari`, `calistir_belge154`, `calistir_tarif_tasinabilir`, `lint`, `calistir_chatgpt_kopru`. 178 ve 154 için ek olarak `-f Makefile -f tests/drivers/Makefile.drivers` kullanıldı. Köprü kart ve 322 testi geçti. Envanter 841 kayıt, 117 çözülemeyen kayıt, 0 hata. Geniş koşum kaydı olmadığından yaş ve yerleşim doğrulanmadı. Üretilen 65 dosya güncel. Son günlükler `build/182/kapanis182` altında.

Toplam yaklaşık 92 dakika, altı bölüm, 22 yeni test, 19 farklı yerel bozma kontrolü (tekrarlar hariç). Derleyici kusuru bulunmadı. Kapsam dışı kaynak değişikliği, dal değişimi, ağdan indirme, push, PR ve birleştirme yapılmadı.
