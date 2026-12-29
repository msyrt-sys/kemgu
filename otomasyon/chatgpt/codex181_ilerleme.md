# Dalga 181 · H5

Başlangıç 29 Aralık 19.55 TSİ. Görev commit'i `93193aeb0`, paket tabanı `af92eeb50`. En çok -j2, QEMU kapıları seri. Seçici her bölümde `python3 -B tools/kapi/kapi_secici.py --taban 93193aeb0` ile önizlendi. Tam takım veya yasaklı hedef seçilirse paralel koşum eki gereği yalnız ilgili kapılar koşuldu.

## 1. K-1 · 19.59

- 600 ve 500 ms gecikmeli AP'lerde eski ortak sayaç 12, yalnız sayaç onarımı geç AP'de 16, tam onarım 0, geri alma 12. AP yayımı iptal kaydını ezmiyor. Zaman aşımında BSP aynı sayfayı koruyup INIT gönderiyor.
- Seçici tam takıma düştü. `calistir_onarim181 calistir_hiz174 calistir_bm_x86_smp_ap` geçti. Yedi AP modeli 11400 µs. QEMU TCG 2/4/8 CPU ve dört CPU'lu UEFI kabuğu, QMP'de ayrı yığınlar ve CR3 doğrulandı. Atlama yok.

## 2. Y1 · 20.00

- Beş soket, 32 dolu e1000e tanımlayıcısı, VirtIO tek tampon kilidi ve sayaç sarması. Eski kod ve pompa geri alındığında 21. Yeni kodda beşinci soketin sıra ve alarmı sabit, atılan 0, tamamlanınca sekiz kesit.
- Seçici tam takım. `calistir_onarim181 calistir_hiz176` 41 sn, atlama yok. İletim hatası denetimi ve 16 KiB okuma korundu.

## 3. Y2 · 20.07

- Gerçek ABI okuma kolunda önce 32 (RST), erken dönüş kalkınca 34 (EOF), yalnız -11 bekleyince 35 (poll). Son durumda bekleme, sıfır boy, önce veri sonra -104, -110 ve beş kapanış durumu geçti. Geri alma 32.
- Seçici tam takım. `calistir_onarim181 calistir_kem_os_arm_ag` 359 sn. ARM KVM 1 MiB TCP, 1048459 bayt HTTP, kabuk, masaüstü ve 123 IR örneği geçti. Küçük RAM'li konuklarda üst bellek alt deneyi atlandı.

## 4a. K-2 · 20.07

- AP hazırlık anını yayından önce +152'ye koyuyor. BSP edinince +144'e süreyi, +152'ye frekansı yazıyor. 40/25 ms modelinde ikinci süre 10 → 25 ms, geri alma 42 (10 ms). Zaman aşımı bütçesi ayrı kaldı.
- Seçici tam takım. `calistir_onarim181 calistir_hiz174` 3 sn, ARM 313 adım. SMP matrisi orta hata düzeltmesiyle birlikte koşulacak.

## 4b. Disk E-2 · 20.08

- Sahte HBA'nın CAP bitini kapatınca 4 GiB hedefe komut tablosu oluşturuldu (53). Tüm aktarım sınırı eklendi. Son geçerli sektör, sınırı kesen iki sektör ve 64 bit HBA, iki yönde geçti. Geri alma 53.
- Seçici tam takım. `calistir_onarim181 calistir_hiz174 calistir_bm_x86_ahci calistir_qtest` 34 sn, altı qtest kolu, atlama yok.

## 4c. Disk E-3 · 20.12

- İkinci CPU_ON reddinde ilk AP'nin geç IRQ açışı 45 ile kırmızı. RD ve yığınlar önceden hazırlanıyor. BSP tüm hazırlık bitince işlemci sayısını bırakma yazımıyla yayımlıyor, hatada 1 yayımlıyor. AP başarısızlıkta IRQ açmadan başlangıçtaki duruşa dönüyor. Geri alma 45.
- İlk TCG dört CPU deneyi kırmızı. QMP'de AP2 ve AP3'ün yığını 0 idi. Objdump'ta dc cvac içindeki cmp dış karşılaştırmanın bayraklarını eziyordu. Asm'ye eksik cc bildirimi eklenince cmp yeniden dalın önüne geldi. Bu bir kaynak bildirimi eksikliği.
- Seçici tam takım. `calistir_onarim181 calistir_hiz174 calistir_arm_smp calistir_arm_smp_ipi` 87 sn. TCG GICv2/v3 ve KVM GICv3 × 1/2/4/8 CPU, 12 DTB/QMP/seri eşleşmesi. Küçük RAM alt deneyi yukarıdaki gibi.

## 4d. Y3 ve ağ E4 · 20.13

- Eski kapatma 61, ağ çağrısız tur 60. FD bağı hemen çözülüyor. Ortak kabuk ve ön plan adımında pompa 300 ms gecikmeli ACK'lerle sırayla 65536 baytı, FIN'i ve TIME_WAIT'i tamamladı. Yeniden kullanılan fd'nin hazır biti ezilmedi. İlk çözümde kalıcı doluluk kaydı sızdırdı (67). Sahipsiz soket için ilerleme olmadığında sekiz azami RTO (480 s) sınırı ekledim. İlerledikçe yenilenir.
- Geri alma 60, erken silme 61, vade kaldırma 67. Seçici tam takım. `calistir_onarim181` ve hiz176'nın yedi konak deneyi geçti. Hız deneyi yalnız gönderim döngüsünü ayırıyor.

## 4e. Ağ E5 · 20.14

- İlk kabuk komutunda ikinci açılış 112. Aygıt ve halka tanıtıcıları paylaşıldığında kabuk okuması ELF paketini hâlâ tüketti (113). Ortak alımda ELF eşlemesi eklendi. Eşleşmeyen paket kabuğa kalıyor. Alt kabuk da ana aygıtı alıyor.
- İki ayrı geri alma 112 ve 113. Seçici tam takım. `calistir_onarim181` geçti. Model aygıt açılış sayısını ve teslim kararını sınar, canlı eşzamanlı kabuk trafiğinin süresini ölçmez.

## 4f. Ağ E1, E2 ve kısmi örtüşme · 20.19

- Eski ve geri alınmış motor 71 (tam halka FIN), 74 (ölçekli pencere) ve 76 (sarma üzerinde eski ön ek) verdi. FIN konumu, kesik son paket, ilk kopyanın korunması ve yeniden ilan denetlendi.
- Dört TCP sürücü testi geçti. Seçici tam takım. `calistir_onarim181 calistir_tcp_sack calistir_tcp_kayip_pcap` 221 sn. SACK kapalı/açık 64 MiB aynı özet, birer tekrar 1448/300 bayt. İki yönde 4 MiB kayıp deneyinde konuk ve PCAP 140 tekrar, atlama yok.

## 4g. Dar hücreler · 20.19

- ARM IR'da bayt_sifir hücre genişliği 1. Yerleşik döngünün sayacı eski ve geri alınmış kodda 123. 2048 × 1460 bayt, ilk/son sınır ve aynı dizide ileri kopya doğru. AArch64 konakta -O2, dokuz çalıştırma medyanları 5,39 → 2,24 ms, son tekrar 2,25 ms. Süre kapı eşiği değil.
- Seçici tam takım. `calistir_onarim181` ve hiz176 konak deneyleri geçti.

## 4h. Ağ E3 · 20.19

- 100 µs sonra gelen kesmeyi bekleyen işte eski kod ve geri alma 101. Aralık yalnız ilerleyen işe uygulandığında zaman sınırı bildirimi 103. 3 ms için aynı mutlak vade bekleme kaydına ve sayaç biriminde kbk_vade_ver'e gidince geçti. Dilim geçişi ve uyku işlevleri değişmedi.
- Seçici tam takım. `calistir_onarim181` geçti.

## 4ı. Ağ E6 · 20.20

- Başlıkla son alanlara ortak 64 alan ve 8192 bayt sınırı, HTTP alanında HTAB kabulü. Kodlama ve gövde boyunu değiştiren son alanlar yine yasak. Eski ve geri alınmış akış 82, 85, 86. ARM'deki belgeli 1024 sınırı ve 1025 reddini isteyen hız testi korundu.
- Seçici tam takım. `calistir_onarim181` ve `http_test.kem` geçti.

## 4i. Disk E-1 · 20.20

- PIT 1,8 ve HPET 2 GHz modelinde AP açılışı öncesi LAPIC periyodu 90000 yerine 100000. HPET yokken 90000 korunuyor. Önce ve geri almada 91. APIC_REF artık son ölçeği raporluyor.
- Seçici tam takım. `calistir_onarim181 calistir_hiz174` 4 sn, örtüşme modeli yine 48020 µs.

## 4j. Negatif sayfa sayısı · 20.20

- Belleğe yazmadan rep sayacını ölçen modelde -1 doğrudan çağrısı 131. Sıfır ve negatif sayı artık erken dönüyor. Geri alma 131. Üretim çağıranından negatif değer gösterilemedi.
- Seçici tam takım. `calistir_onarim181 calistir_hiz174 hiz174_sifir_qemu` 5 sn. Kirli sayfalarda 1840128 yazım.

## Ek sınamalar · 20.25

- Durdurma INIT'i reddedilirse geç AP gerçek yayım kolunda IRQ açamadı. İptal yazımını veya atomik sahiplenmeyi model girdisinden ayrı ayrı çıkarınca 19. VirtIO doluluk denetimi kaldırılınca 23. Seçici tam takım, onarım kapısının 12 konak modeli 2,01 sn.
- Altı AHCI testi ve ayrı ATAPI komut deneyi geçti. 31/32 blokta DMA, komut uzunluğu ve PRDT doğru, 33 reddedildi. 32 blokta iki baytlık sınır sıfır. Fiziksel köprü davranışına dair kanıt yok.

## Ek E5 · 20.26

- Gerçek Ethernet, IPv4, TCP ve soket tablosuyla kabuk DHCP beklerken kurulu bağlantıya bir bayt yolladım. Önce ve gövde geri alındığında 116. Alım artık yerel adresi de etkin bağdan okuyor. Başka IP'ye aynı portlarla gelen kesit sokete teslim edilmedi. Dinleyicide yeni SYN için arayüz IP'si şartı korundu.
- Seçici tam takım. Onarım kapısının 12 konak modeli geçti. QEMU'da yenilenmiş ARM çekirdeği ayrıca doğrulanacak.

## Ek Y1 · 20.30

- ELF'in doldurduğu e1000e kuyruğunda kabuk taşıyıcısı da ilerledi ve hata döndürdü (25). Dört ARM kabuk gönderim yolu aynı ön denetimi kullanıyor. Dolu turda sayaçlar sabit, yer açılınca bir kesit ve 536 bayt uçuş. Taşıyıcı gövdesini geri alınca 25.
- Seçici tam takım. 12 onarım ve yedi hız176 konak modeli geçti. 47 ağ, altı NVMe konak testi ayrıca geçti.

## Ek ağ sınaması · 20.31

- SACK açıkken sekiz halka başlangıcı, 16 sıra başlangıcı ve dört örtüşme boyu. 512 örnekte tam halkada FIN ve ilk kopya korundu. Taban gövdesi 79, sıra dışı veriyi ezme sabotajı 81. Seçici tam takım. Onarım kapısının 12 modeli 1,97 sn.

## Birleşik ölçüm · 20.40

- `make -j1 -k -f Makefile -f tests/drivers/Makefile.drivers` ile `calistir_onarim181 calistir_hiz174 calistir_arm_smp calistir_kem_os_arm calistir_arm_ag_yalitim calistir_arm_fd calistir_arm_http111 calistir_arm_kesme111 calistir_bm_x86_apic calistir_bm_x86_smp_ap calistir_hiz176 calistir_kem_os_arm_ag` 735 sn, çıkış 0. APIC 10/10, x86 AP 2/4/8 ve dört CPU kabuk, hız176 dört görüntü.
- İlk grubun ARM imajı ek E5 ve Y1 öncesine aitti. Son kaynakla `calistir_onarim181 calistir_arm_ag_yalitim calistir_arm_http111 calistir_arm_fd calistir_arm_kesme111 calistir_kem_os_arm_ag` ve önkoşulu `calistir_kem_os_arm` tekrarlandı. 427 sn, çıkış 0. Birleşik kaynakta iki ek düzeltme de var. 12 model, 152 bağlantı, 1 MiB TCP, 1 048 459 bayt HTTP, 123 ARM örneği. Her grupta 1 GiB ve altı beş açılışta yalnız üst bellek alt deneyi atlandı. Konuktaki “7 atlandi” satırı uygulama sayacı.
- İki incelemenin bütün maddeleri ve sınırlamaları bulgu belgesinde. 154 envanteri yalnız kök README ve belgeler altına baktığı için bu dalganın TSV dosyasında yalnız başlık var. Derleyici kusuru doğrulanmadı.

## Kapanış · 20.46

- Son kaynakla `calistir_hiz174 calistir_hiz176 calistir_arm_smp calistir_tcp_sack calistir_tcp_kayip_pcap` 245 sn, çıkış 0. 12 DTB/QMP/seri eşleşmesi, dört tam görüntü, aynı hız sayaçları, SACK tekrarları 1448 ve 300 bayt. 4 MiB × 2 tekrarı konuk ve PCAP'te 135, veri özeti ilk koşuyla aynı. Küçük RAM'de yine beş üst bellek atlaması.
- `calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_kapi_butcesi calistir_belge_baglari calistir_belge154 calistir_tarif_tasinabilir calistir_chatgpt_kopru` 92 sn, çıkış 0. Kart + 322 test. Koşucu birimlerinde 58 sınamanın biri yerel shellcheck bulunmadığından atlandı.
- Ön denetimde iki türev bayattı. `python3 -B tools/sabotaj/denetle.py --yaz` ve `make -j1 uretilenler_yenile` ile yalnız 158 envanteri ve kapı yüzey haritası yenilendi. Envanterdeki üç yeni aday geçici modelde ayırıcı adını değiştiren satır ile yavaş kopyayı sayan iki satır. Üretim kaynaklarına yazmıyorlar.
- `calistir_onarim181 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari calistir_belge154 calistir_tarif_tasinabilir lint` 31 sn, çıkış 0. 12 model, 989 kapı, 251 bellek kaydı, 65 güncel türev, 844 sabotaj kaydı (120 çözülemeyen aday, sıfır hata). Aynı shellcheck atlaması. Geniş koşum kaydı yok, yerleşim doğrulanmadı uyarısı kaldı.
- Seçici son önizlemede de `test_tumu` verdi. x86 APIC ve ACPI için yalnız ek eşleme var. Paralel koşum eki uyarınca seçicinin tam takım çağrısı, geniş ve dayanıklılık takımları çalıştırılmadı. Görevde ayrıca numaralanmış ek havuz yok. Ek gecikme, teslim reddi, 512 örtüşme, DHCP, kabuk kuyruğu ve sınır deneyleri yukarıda.
- Yaklaşık 51 dakika. `git diff --check 93193aeb0` temiz. Görev commit'inden itibaren 33 dosya, izin dışı 0. Yerel dal korundu. Birleştirme entegrasyona bırakıldı.
