# Dalga 88 · H5 ve H7

24 Aralık 23.17, başlangıç f3246262 + görev ff03d78d. Paralel koşum ekine
göre en çok iki QEMU, bu dalda tam takım yok. A seçicisi f3246262'den
`test_tumu` seçti. Seçicinin çalıştırıcısı ayrıca -j10 sabitliyor.
Bu nedenle seçimi yazdırıp bölüm kapılarını doğrudan çağırdım.

## A · Yük altındaki ölçümler

- `taskset -c 14` ile meşgul döngü ve QEMU aynı CPU'da. Boşta sütunu
  harici yük eklenmeyen ortak konak. 20 yüklü + 5 serbest ARM zaman
  kâhini çağrısı geçti. Her çağrıda TCG GICv2/v3 ve KVM GICv3.
  Ayrı taban koşusunda KVM ham 95,49 ve etkin 99,55 Hz.
- DHCP yüklü koşuda 24,088 sn duvar, 5,330 sn vCPU. TCP çoklu 8 eş
  akış ve 9 FIN çifti. Süre ve PPI birim sınamaları 6 + 2 geçti.
- Olumsuz girdilerde CNTV boşluğunun veya kuyruk kanıtının sıfırlanması
  65,79 Hz ile, 132/131 pcap ve yanlış LISTEN portu da ayrı ayrı reddedildi.
  Bunlar kâhin sınamaları. Gerçek konuk sabotajı ayrı sayılır.
- Kapsam kapısı 631 kalıpta 631 giriş saydı. Dalga 83 dış döngüyü
  zaten teke indirmiş. kemgu ve codegen 1.838.920 bayt, aynı SHA-256
  `6ebcbda02cd4a4b3b26bcc2a5344e11ac54da1bcf375d47438723738ef1cc405`.
  Make ve ag_arm_derle ile ARM çıktıları 33.039.168 bayt, aynı SHA-256
  `1061d786dba110c36114110a790d01a289a338a9a3e16fafc29aaf8c67271c13`.
  İki bağlama da sürüyor. 71 sn ikinci derleme tasarrufa dahil değil.
  Yalnız aynı imajın ağ, kabuk ve masaüstü koşuları tekleniyor.

## B · Kurulum

Seçici 666cdc5e tabanında blok, HDA, log, PCI16, UEFI PC, kabul provası
ve kısa dayanım önerdi. Paralel koşum ekine göre kendi kapılarımı
`make -j1 -f Makefile -f tests/drivers/Makefile.drivers` ile koştum.
x86 TCG'de dalga41-kur, dalga41-kur-saglamlik, dalga41-ag-kur,
dalga41-yayinci-esp, dalga44-cift-disk, dalga46-kur-onay ve dalga54-m2
geçti. İlk şifreli yeniden açılışta /ev salt okunurdu. GPT ve FAT
doğrulamasından sonra veri bölümüne izin verince dalga41-sifreli-kur
127 sn içinde geçti. İki ayrı sabotaj da rc=1 verdi.

Ek kapı ilk koşuda aynı şifreli bağlama hatasında durdu. Düzeltmeden
sonra 272 sn içinde ağ, kanal, şifreli kurulum ve yedek geçti. Böylece
C84-001 listesindeki dokuz hedef de geçti.

## C · Aygıt saati ve tamamlanma

982497fb tabanındaki seçici eşlenmeyen çalışma zamanı dosyaları
nedeniyle tam takım seçti. Kendi kapılarımı çalıştırdım. ARM KVM'de
aynı çekirdekte yapılan ilk 40 PSK açılışı 99 sn, tekrar edilebilir
`--psk --acilis 40` koşusu 112 sn sürdü. İkisinde de 40/40 başarılı.
TX bildirimi çıkarılan deney imajında en az iki saniye, -4, sayaç 1
ve ikinci çağrıda yine -4 ile değişmeyen sayaç denetlendi. ASIM OK
çıktıktan sonra bekleme döngüsündeki QEMU'yu 8 sn dış sınır kapattı.

`calistir_kem_os_arm` GICv3 KVM'de MMIO istisnası verdi. Sabit adres
okumasıyla TCG, EL2 ve KVM geçti. RX yolunu tek okumaya çevirdikten
sonra kapı yine geçti. x86 UEFI'de dalga41-kur geçti. microvm'de
ilk denemede -4 dönen disk, kanal 0 kalibrasyonundan sonra DISK RW,
FS RW ve FS SYSCALL kontrollerini geçti. `calistir_kem_os_x86`
kök tarifindeki UART disassembly beklentisi ilk koşuda kırmızı.

`calistir_mmio_volatile` her çağıranın döngüsünde aygıt okuması arıyor.
Bu nedenle used.idx döngüleri ait oldukları işlevlerde kaldı. RX için
son sınır 1 µs. Dokuz bekleme için ham IR, O2 ve objdump geçti. ARM OS
kapısı bu düzenle de geçti. Sabitlemesiz _dalga39-psk-qemu x86 ve ARM
geçti.

## D · ESP

b53ff038 tabanında seçici tam takım önerdi. Paralel ek gereği
`dalga46-acilis-olcum` ve `dalga46-esp-gunluk` ile sınadım.
Yedişer eş çiftte açılış etkisi %8,162 / %5,661 / %10,123.
Son günlük yazısının etkisi %1,378 / %0,830 / %0,979.
%5 sınırı korundu, üç ölçümün üçü de kırmızı. Son sürümde EFI
devrinden isteme 616,719 → 1029,349 ms. Tanı kapalıyken beş
aşamanın tamamı sıfır. Açıkken yazma 143 → 87, FLUSH 55 → 50.
Ara sürümde ESP günlüğü, rotasyon, hata, işaretsiz ve salt okunur
denemeleri geçti.

## A ve C · Ek doğrulama

PS/2 ve güç kapıları 245 sn, son ESP günlüğü kapısı 63 sn içinde geçti.
Son VirtIO döngüleriyle aynı çekirdekte 40/40 HTTPS açılışı 113 sn.
İlk ARM SMP çalışmasında KVM'nin üç satırı ölçülememişti. Şimdi
tam OS imajı her işlemcide CNTVCT ve zamanlayıcı vadesini kaydediyor.
KVM'de yalnız aynı vCPU'nun schedstat kuyruğuyla doğrulanan gecikme
düşülüyor. İkinci örnek de 50 gerçek PPI bekliyor. TCG'de çekişme
olursa komut saatiyle yapılan tekrarda da iki oran sınanıyor.
GICv2/v3 TCG ve GICv3 KVM'de 1/2/4/8 işlemci matrisi 42 sn içinde geçti.
KVM 8 son çekirdek ham 38,9 Hz, etkin 100 Hz. Yük birim sınamaları 29/29.

## A · Olumsuz ölçümler ve tekrar maliyeti

Ayrı kaynak, ELF ve diskler yalnız build/d88 altında. Kurulum dışındaki
bozmalar için de geçiş ölçütü beklenen koşulun reddedilmesi.

| Kapı | Bozma | Gözlem |
|---|---|---|
| arm_zaman_orani | Zamanlayıcı 50 Hz | 62.544.832 sayaç biriminde 50 tık, alt sınır reddetti |
| arm_smp | İkinci işlemcide 50 Hz | PPI periyodu CNTFRQ / 100 eşitliğini bozdu |
| arm_mcs_ilerleme | Kritik bölüm +2 | İşler 5.000 ve 5.000, sayaç 20.000, ret |
| bm_x86_smp_kilit | Kritik bölüm +2 | Dört işlemci 8.000.000, beklenen 4.000.000, ret |
| tcp_coklu | Bayt adımı 37 yerine 38 | Akış 0 tam 8.193 bayt, içerik reddedildi |
| dhcp_kira | Bağlı durumda T1 yenilemesi yok | İlk adres kaldı, unicast ACK bekleyişi reddetti |
| x86_surucu_ag | TCP ve DHCP alt kapılarında yukarıdaki iki bozma | İki alt kâhin de rc=1 |
| bm_x86_tcp_kayip | Konukta her yeniden iletimi iki kez say | Kısa aktarımda konuk 10, kapalı pcap 5, ret |
| bm_x86_ag_iki | Sunucu nc 9122, beklenen 9121 | İki konukta LISTEN bekleyişi reddetti |
| usb_yuk | Yazılan dizide çarpan 31 yerine 32 | 67.108.864 bayt doğru, SHA-256 yanlış, ret |
| x86_usb_cikar_tak | Yeni fd yerine eski fd ile oku | EIO -5, USB FD YENI OK gelmedi, ret |

Ayrı ARM ağ tekrarı 6,2 sn sürdü. Aynı baytlar için kaldırılan bu tek
tekrar ölçüldü. Kabuk, masaüstü ve iki konuk için süre ekstrapolasyonu
yapılmadı. Birleşim sonrası her iki derleyici 1.904.648 bayt ve SHA-256
`ea46595cf01f775ae970de5e8e76eca7a3e842e21cfbb37694d14d4709e9a251`.

## E · Birleşim ve ek havuz

İlk birleşimler main 147b8ada ve dalga86 5ecd319d. ARM OS yeniden
üretildi ve geçti. Kayıt denetiminde 822 kapı ve gerekçeli 103 istisna,
kapsamda 631/631. Kayıt denetiminin saydığı 437 geniş ve 9 uzun kapı
çalıştırılmadı. G75 için codex84_disarida.tsv içindeki 132 yeşil
calistir_* hedefini Make'in genişlettiği D84_TEMEL, D84_MASA,
D84_UYGULAMA ve D84_BIRIM birleşiminden çıkardığımda açıkta 0 ad kaldı.
Bu 132 ölçüm dalga 84'e ait. Yeni bağ veya kaldırılacak eski tarif yok.

Köprü 124 sn içinde dil kartı ve 319/319 testi geçti. USB yükünün ilk
turunda doğrulama başarılı olsa da dış yük betiği çıkışta hata verdi.
Bu tur matriste geçiş olarak sayılmadı.


### C · Seri port doğrulaması

COM1 ve PCI verici beklemesi değişince `make -j1 calistir_kem_os_x86`
26 sn içinde geçti. Altıncı kanıtın iki komutu, ring3'ten UART satır
okuması, istisna ve panik yolları da çalıştı. Kök tarife dokunulmadı.

G73 x86 TCG'de 41 + 41 açılış başarılı. İki işçi ve iki tohumla
83,50 ve 64,93 sn. KVM karşılaştırmasının sınırı bulgularda.

Yük deneyi CPU 14 ve 15 kullanıyor. Aynı işlemcide meşgul döngü
ve QEMU var. MCS ve bilet kilidinde döngü işlemciyi sched_yield ile
düzenli bırakıyor. MCS'nin ilk KVM grubunun başında bırakmayan döngü
ile 8–12 sn görüldü. İşlemciyi bırakınca örnekler 0,17–0,33 sn.
x86 MTTCG'de ana iş parçacığı ve vCPU 0 ile meşgul döngü aynı
işlemcide. Diğer sanal işlemciler 14 ve 15 dışında çalışıyor.
İlk dört işlemcili çalışmada tümünü tek işlemcide tutunca sayaç
211.890'dan 217.573'e yaklaşık 6 sn içinde geldi. Yardımcı işlemciler
ayrılınca tam 4 milyon ve 8 milyon kontrolleri geçti. İki konuk
gerektiren deneyler sırasında diğer QEMU kapıları bekliyor. Sürelere
bu bekleme ve gerekiyorsa derleme de dahil.

### A · Birleşim sonrası klavye deneyi

Ağ turu 10'un rota hatasından sonra geçiş sayısı sıfırdan tutuluyor.
QMP istemcisi 1,35 sn bekletilen deneyde bırakmayı konak yapınca
rc=1, QEMU sanal saatiyle bırakınca rc=0. Yeni sürüm aynı gecikmeyle
23 sn içinde geçti. Birim sınaması tek QMP çağrısını ve ikinci HID
raporunun beklenmesini doğruluyor. Yük birim takımı 30/30 geçti.

### E · 25 Aralık birleşimi

02.03'te main 2b0a4ccd ve dalga87 b8e975b3 alındı. Dalga86
5ecd319d zaten ataydı. Main'in görev tablosu ve 87'nin ortak GPT
yolu korunuyor. Tabloya 88'in görev özeti ve mevcut sürücü kapsamı
eklendi. Görev dosyası ilk commit ile aynı. Kapsam denetiminde 89 yol
var. İki kart belgesi dalga 87'nin B.8 işiyle geldi ve aynı kaldı.

Birleşim sonrası 827 kayıt, 104 gerekçeli istisna, 631/631 çağrı
kalıbı, 3/3 yoğun konak kâhini, dil kartı ve 320/320 test geçti.
Son kurulum denemeleri x86 TCG'de gerçekleşti.

| Kapı | sn | Sonuç |
|---|---:|---|
| calistir_ortak_kur | 123 | Geçti |
| dalga41-kur | 54 | Geçti |
| dalga46-kur-onay | 21 | Geçti |
| dalga41-sifreli-kur | 82 | Geçti |
| dalga46-esp-gunluk | 53 | Geçti |
| dalga46-acilis-olcum | 118 | %7,591 > %5 |

Yedi çiftte EFI devir medyanı 567,112 → 966,964 ms. Son günlük etkisi
%0,981. İki izin yolunun birlikte çalıştığı, şifreli yeniden açılış,
onay, iptal ve günlük kalıcılığı doğrulandı. Süre hedefi açık kaldı.

## A · Kabul matrisi, 25 Aralık 03.52

Sayımlar ayrı koşum günlüklerinden alındı. Her turda sıfır çıkış kodu,
atlama olmaması ve aşağıdaki sonuçlar birlikte denetlendi. Boşta
sütununda meşgul döngü eklenmedi. Paylaşılan konağın diğer işleri
devam etti. Birleşim ve düzeltmeler boyunca devam eden deneylerde
matris aynı Git nesnesinin 25 tekrarı değildir.

| calistir_ ile başlayan kapı | Yüklü | Boşta | Doğrulanan sonuç |
|---|---:|---:|---|
| arm_zaman_orani | 20/20 | 5/5 | TCG GICv2/v3, KVM GICv3, CNTV ve kesme sayısı |
| arm_smp | 20/20 | 5/5 | GIC ve PPI, iki oran örneği, ölçülemeyen tur yok |
| arm_mcs_ilerleme | 20/20 | 5/5 | Her turda 4 × 100 tam sayım, toplam 10.000 açılış |
| bm_x86_smp_kilit | 20/20 | 5/5 | Her turda 4 ve 8 milyon, bilet farkı 3, kısmi sonuç yok |
| bm_x86_ag_iki | 20/20 | 5/5 | HTTP, nc, TFTP, x86 ↔ ARM 1 MiB ve ARP kapalı deneyi |
| tcp_coklu | 20/20 | 5/5 | 8 eşzamanlı akış, 9 FIN çifti, 0 etkin yuva |
| dhcp_kira | 20/20 | 5/5 | 8 sn kira, unicast T1 ve yeni adres |
| x86_surucu_ag | 20/20 | 5/5 | TCP, DHCP, kalıcı HTTP ve iki ARP geçidi |
| bm_x86_tcp_kayip | 20/20 | 5/5 | 4 MiB × 2, 25 turda toplam 3.462/3.462 yeniden iletim |
| x86_usb_cikar_tak | 20/20 | 5/5 | Hub, eski fd EIO ve yeni fd başarılı |
| usb_yuk | 20/20 | 5/5 | 64 MiB, fsck ve bağımsız SHA-256 |

TCP ve DHCP satırları ağ üst hedefinin çağırdığı gerçek alt kapılar.
Klavye düzeltmesi öncesi dokuz yeşil, bir kırmızı üst hedef bu
25 sayımın dışında. USB yükünde betik hatası veren ilk turun yerine
ayrı bir yüklü tur yapıldı. İki konuk için 25 bağımsız derlemede
ARM imajları birebir eşit çıktı. Konuk kâhinleri sayılırken hazır ARM
imajının Make önkoşulu yeniden çalıştırılmadı.

Kapanışta origin/main, origin/codex/dalga86 ve origin/codex/dalga87
tekrar birleştirildi. Üçü de günceldi. Tam takım ve iki toplu sürücü
takımı paralel koşum eki gereği entegrasyona kaldı.

### Teslim kapıları

`make -j1 uretilenler_yenile` 60 dosyayı güncel buldu ve 0 dosya
yeniledi. Ayrı bir üretilen dosya değişikliği yok.
`make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_kapi_kayit calistir_uretilenler calistir_chatgpt_kopru lint`
81 sn içinde rc=0 verdi. Atlama yok. Kayıt 827, dil kartı ve 320 test
geçti. `git diff --check origin/main` temiz. 89 yolun ikisi Dalga 87
B.8'in iki kart belgesi. İkisi de b8e975b3 ile aynı. DOKUNMA listesinde
fark yok. Taslakta %5 açılış hedefi ve ölçülemeyen tarihsel nedenler açık.
