# Dalga 257 · H7

30 Aralık 2026, TSİ. Taban h0/k120 (808494326), görev ffecf6ca3. Paralel koşum eki uyarınca yalnız kendi kapıları ve ortak denetimler, make -j1 ve aynı anda tek QEMU. Tam, geniş ve dayanıklılık takımları entegrasyona bırakıldı. Seçicinin tam takıma düştüğü yerde --calistir kullanılmadı.

1. 20.50–20.54 · Bekleme envanteri. Taban taramasında ilk geçişte 1857 sabit, 1154 dolaylı aday. Kesin sayım aşağıda. Kaynak ayrımı sınaması geçti. 60 → 70 bozulunca kırmızı. Seçici yeni dizini henüz tanımıyor (test_tumu). Taban masa108 iki kipte 116 sn, kilavuz137 iki oturumda 22 sn, ikisi de rc=0 ve atlama yok.

2. 20.54–21.04 · Taban 102 kırmızı (10. turda boş çerçeve 2670 → 2669), 103/127/135/139 yeşil (244/143/38/144 sn). 102'de olay bekleme durumunu ayrıca okuyunca da 3/3 aynı fark. ARM önkoşulunda her çağrıda 5 üst bellek atlaması (RAM ≤ 1 GiB) ve 5 HASHCRACK iç sayacı var. Masaüstü koşumları atlanmadı. ARM ilk UART, RAMFB ve PSF beklemeleri için 7 sınama ve envanter geçti. Yedi ayrı bozma kırmızı (satır ilerlemesi, UART, vCPU, uzun tavan, sıfırıncı satır, SHA alanı, ilk istem). calistir_genis189 11/11. Seçici test_tumu.

3. 21.04–21.06 · Seri sokette her harften sonra o ana kadarki tam yankıyı, Enter'dan sonra istemi bekle. İki kopmalı masa108 iki kip, önce/sonra 352/352 özet satırı, sıcak koşu 59 sn. Kılavuz PS/2 üzerinde QMP send-key ile bırakmayı konuğun sanal saatine bağladı. Set 1 genişletilmiş tuş ve değiştiriciler için iki yönün E0 baytları sayılıyor. kilavuz137 Başlarken 7/7 ve Bağlam 24 sn. Toplam 13 konak testi, 13 ayrı bozma kırmızı. Son beş bozma son harfi yeterli sayma, çoklu satır, eski yankı, önceki özetleri kaybetme ve eksik E0 sayımı. Seçici test_tumu.

4. 21.06–21.17 · CPU 16–19, 12 yük işçisi, her kapı ayrı CPUQuota=60% kapsamında. Yedi günlüğün her birinde cpu.max 60000 100000, dört CPU, çıkışta 12 işçi canlı. arm_masa102 64,25 sn rc=2 (tabanla aynı), kilavuz137 58,83, masa108 83,72, arm_masa103 156,05, gunluk_masa127 101,19, masa135 43,38 ve masa139 143,06 sn rc=0. Koşucu rc=1 ile ilk hatayı korudu. 108'in 352 özet satırında sıfır fark. 127 iki mimaride 30'ar iş ve 806'şar olay, 135'te 36 sahne, 139'da 144 kare ve 68 tek piksel bozması. Seçici test_tumu.

5. 21.17 · Gerçek x86_64 QEMU'da cont ve running doğrulandı, stop sonrası çalışan QMP önünde 150 saniyelik UART beklemesi 15,23 sn sonra BeklemeAsimi verdi (vCPU 0, seri 0, süreç hâlâ açık). İlk keşifte yerel yuk.py, tools/yuk paketini gölgeledi. Koşucu adı yuk_kos.py oldu. Tekrar 14/14. Seçici test_tumu.

6. 21.18–21.21 · make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_bekle257 ile 14/14, 15,488 sn. Dış timeout 60 sn. 15 saniyelik durma penceresini 1 saniyeye indiren bozma gerçek QEMU sınamasında kırmızı. Seçici test_tumu.

C257-001 · ARM ilk kullanımını karma girdiyle hazırladım. Aynı işte heap 330 → 331 sayfa. Ek girdilerle üç bağımsız pencere sınamasında 2671 sabit, 102 yük altında 67,95 sn rc=0. Yalnız hazırlık çağrısını kaldıran bozma 10. turda tekrar 2670 → 2669 rc=1. Yüz tur ve kesin eşitlikler aynı. Ek havuz için ilk turda en uzun üç kapı 103, 139 ve 127.

21.22–21.24 · Girdiler commit edildikten sonra harita eklendi. Seçici artık 25 kapı gösteriyor. Paralel koşum eki uyarınca ek şemsiyeler çağrılmadı. Sayımın ikinci incelemesinde 770 sayısal olmayan join adayı (metin, bayt ve yol birleştirme dahil) çıkarıldı. HLT, tam seri, gözlem ve açık sure= kullanan yardımcılar katıldı. Aynı tarayıcıyla h0/k120 üzerinde ara sayım 1996 sabit ve 394 dolaylı, değişikliklerle 1997 ve 398. İki sayım sınaması geçti. join filtresi, sure= ve HLT konumu bozmaları ayrı ayrı kırmızı.

21.25 · C257-002. İki yerel sokette önceki tam yankının kuyrukta veya iki tampon arasında kaldığı iki örnekte yanlış onay üretildi. Tüketmeden okuma sonrası 6/6 seri birim sınaması, iki ayrı bozma kırmızı. Gerçek 108 yeniden çalıştırılacak.

21.26 · Sıfır saniyelik yoklamalar ve alarm iptali bekleme değil. Sıfır filtresi bozulunca kırmızı. Son sayım tabanda 1993 sabit + 394 dolaylı, dalda 1994 sabit + 398 dolaylı. Yeni sabit nokta kapının 60 sn dış tavanı.

## Ek havuz ve ortak kapılar

VARSAYIM · En gerideki üç kalem ilk yüklü koşumda önkoşullarla birlikte toplam süresi en uzun üç kapıdır. Her kapı tek tek, aynı CPU 16–19, kota 60000/100000 ve 12 işçiyle çalıştı. Üç CPU veya %65 kota verildiğinde koşucu kapıyı başlatmadan reddetti. Bu uzun deney otomatik takıma bağlı değil.

- 21.21–21.29 · Tur 2. 103 156,63 sn, 139 206,87 sn, 127 116,72 sn. Üçü rc=0. Görev yöneticisi seçimi 31,898 sn konak ve 18,280 sn vCPU. Sonlandırma bildirimi 27,843 ve 16,080 sn.
- 21.29–21.38 · Tur 3. 103 165,02 sn, 139 252,74 sn, 127 112,04 sn. Üçü rc=0. Aynı iki bekleme 29,188 / 16,870 ve 27,979 / 16,170 sn. İki ek turda da 127 iki mimaride 30'ar iş ve 806'şar olay, 139 144 kare ve 68 tek piksel bozması.
- 21.26–21.30 · Konak denetimleri ayrı CPU'da. calistir_sabotaj158 23 test, 1159 kayıt, 430 çözülemeyen, 0 hata. Geniş koşum kaydı olmadığı için yerleşim ve yaş doğrulanamadı uyarısı var. calistir_kapi_kayit 1325 canlı satır, calistir_kapi_kapsam 631/631, calistir_tarif_tasinabilir 227 dosya, calistir_kapi178 dört bozma, calistir_genis189 11/11 ve calistir_chatgpt_kopru kart + 323 test geçti. calistir_uretilenler ön denetiminde yalnız belgeler/KAPI_YUZEY_HARITASI.md bayat. Yenileme kapanışa bırakıldı.

- 21.38–21.40 · C257-002 sonrası calistir_masa108 iki kip, her kipte iki kopma, %60 kotada 92,73 sn rc=0. 352 özetin 351'i tabanla aynı. 100. satır canlı CPU yüzdelerini içeren liste, konum ve boy aynı. O karede de bağımsız PSF ve QMP denetimleri geçti. calistir_bekle257 son koşuda 17/17, 15,499 sn. QMP stop sonrası hata 15,24 sn, vCPU 0,01 sn, UART 0 bayt, QEMU açık.

## Kapanış · 21.41

Altı bölüm, iki ek tur ve iki bulgu tamamlandı. Yeni kapı 17 sınama. Bozma ve karşı örneklerin listesi bulgular belgesinde. 102 ve 108 düzeltmelerinden sonra yedi hedef kapının tamamı yükte yeşil. Derleyici kusuru saptanmadı.

İlk calistir_belge_baglari, sürücü raporlarını envantere eklediğim için reddetti. Araç yalnız kökteki ve belgeler/ altındaki Markdown belgelerini sayıyor. Dalga bu kapsama yeni dosya eklemediğinden TSV yalnız başlık içeriyor. Tekrarında 163 belge geçti. make -j1 uretilenler_yenile yalnız belgeler/KAPI_YUZEY_HARITASI.md içinde kayıtlı kapı sayısını 485 → 486 olarak yeniledi. calistir_uretilenler 65/65 güncel. calistir_kapi_secici, calistir_kapi_kayit, calistir_kapi_kapsam ve hem kök hem sürücü alt yapımı ile lint geçti. Sürücü kapılarında -f Makefile -f tests/drivers/Makefile.drivers kullanıldı.

Seçici h0/k120 ile 25 hedef gösterdi. Son paralel koşum talimatı gereği test_secili üzerinden diğer şemsiyeleri, tam, geniş ve dayanıklılık takımlarını başlatmadım. Yerel origin/main ile başlangıç commit'i arasında zaten 2883 dosya farklıydı. Kapsamı başlangıç ffecf6ca3 üzerinden denetledim. 28 yol kapsam içinde. Görev dosyası değişmedi. Üretilen harita ayrı son commit. Birleştirme, dal değişimi, push ve PR yok.
