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
