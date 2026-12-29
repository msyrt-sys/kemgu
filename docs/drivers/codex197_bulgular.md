# Dosya önbelleği, başlatma ve soğuk okuma

30 Aralık 2026, Dalga 197. Taban ecf9e3cc4. Ölçülen çekirdek
değişiklikleri 273327136, 14096ef94, abf4228a4 ve 5a9e63067.

## Başlatma

Dalga 193 öncesi 52d851d77 ile bu dalganın dokuz çiftinde, küçük çocuk
süreci başına ortanca **480 028 ns → 132 874 ns**. Azalma %72,3.
Her örnekte sekiz kez başlat ve bekle çalıştı. Karşılaştırmanın Linux
ortancası 535 112 ns idi. Aşağıdaki ana tabloda taban Dalga 193'tür.

[Önceki rapordaki](codex193_bulgular.md) %17 yavaşlamayı yeniden
üretemedim. Başlangıçta iki eski imajla yapılan dokuz çiftte
804 748 → 738 882 ns ölçüldü. Deneyler arasında konak yükü ve disk
beklemesi değişiyor. Eski farkın tamamını tek bir nedene bağlayacak
kanıt yok. Tekrarlanabilen maliyet küçük ELF'nin her açılışta yeniden
okunmasıydı. 193 sürümünde 64 KiB ve altı dosyalar sayfa havuzunu
atlıyor, FAT bilgisi de tekrar çözülüyordu. Aynı 9 240 baytlık ELF'nin
ikinci açılışında QMP 1 istek ve 9 728 bayt, TCG 950 979 komut saydı.
Yeni çekirdekte 0 istek ve 545 113 komut ölçüldü. x86 UEFI kabuğunun
küçük çalıştırılabilir dosya kopyası zaten ikinci açılıştaki disk erişimini önlüyordu.

### ARM64 aşama ölçümü

Geçici ölçüm çekirdeğinde ilk kullanıcı yönergesi sayacı okur. Aşama
saatleri üretim çekirdeğine girmez. Bir ilk açılıştan sonra 16 açılışın
ortancaları, ns. Eşleme sütunu ELF çözümü, sayfaların hazırlanması
ve kopya dışındaki yükleme işini içerir. Son geçiş ilk yönergeye kadar
geçen süredir. Toplamın ortancası ayrı hesaplandı.

| İmaj | Bilgi | Okuma | Kopya | Eşleme | Son geçiş | Toplam |
|---|---:|---:|---:|---:|---:|---:|
| 193 öncesi | 117 456 | 775 928 | 1 000 | 44 776 | 13 608 | 960 496 |
| 193 | 119 296 | 687 104 | 896 | 43 368 | 8 240 | 857 264 |
| 197 ilk ölçüm | birlikte | 28 800 | 144 | 43 232 | 8 320 | 80 368 |

İlk 197 ölçümünde sıcak isabette FAT bilgisi çağrılmadığı için ad
araması okuma sütununa dahildir. Kopya yalnız dosyada bulunan
segment baytlarını taşır. BSS sıfırlama, ELF sınırları ve sayfa
izinleri her açılışta korunur.

## Aynı işlerin ortanca süreleri

Süreler iş başına ns. ARM64 virt KVM, 128 MiB ve yerel Linux için
dokuz çift, x86_64 Q35 OVMF TCG, 256 MiB ve USB FAT32 için üç çift.
Bir vCPU, işlemci 12, dönüşümlü imaj sırası. Linux aynı ARM64 konakta
yerel çalışır. x86_64 sütunları emülasyon içerir. Mimari içindeki
değişimi karşılaştırın. TSC frekansı çekirdeğin PIT ölçümünden
1 GHz okundu. İlk istem QEMU açılışından kabuk hazır olana kadardır.

| İş | Linux | ARM64 193 | ARM64 197 | x86_64 taban | x86_64 197 |
|---|---:|---:|---:|---:|---:|
| PID | 109,5 | 57,0 | 49,7 | 4 514,1 | 4 616,8 |
| 128 sayfada ilk temas | 2 655,0 | 4 747,9 | 4 949,8 | 623,4 | 638,9 |
| Süreç başlatma | 798 494 | 348 682 | 142 104 | 19 063 458 | 17 837 483 |
| Geçiş tahmini | 2 177,5 | 7 387,8 | 7 183,0 | 79 476,0 | 89 162,1 |
| Boru turu | 4 355,0 | 14 775,5 | 14 366,0 | 158 951,9 | 178 324,3 |
| Boru aktarımı | 296 272 | 579 136 | 563 072 | 19 121 363 | 19 163 278 |
| 4 KiB ilk | 255 152 | 214 896 | 337 792 | 3 695 384 | 4 352 066 |
| 4 KiB tekrar | 864 | 752 | 784 | 2 201 617 | 203 619 |
| 1 MiB ilk | 1 600 512 | 27 476 416 | 21 920 400 | 580 738 298 | 534 866 340 |
| 1 MiB tekrar | 159 536 | 99 952 | 91 728 | 567 804 053 | 2 613 998 |
| Dizin, ilk tur dahil | 15 410 | 87 206 | 59 512 | 4 344 632 | 1 223 340 |
| Başka dosyaya yazarken 4 KiB | 4 804 | 229 736 | 2 124 | 1 867 849 | 33 150 |
| Oluştur ve sil | 27 196 | 11 201 744 | 10 648 028 | 25 702 011 | 33 895 291 |
| Üst dizini eşitleyerek | 5 931 076 | 11 201 744 | 10 648 028 | 25 702 011 | 33 895 291 |
| TCP turu | 54 028 | 107 634 | 180 051 | 9 982 213 | 9 986 900 |
| TCP aktarımı | 86 528 | 1 069 920 | 1 278 224 | 119 476 872 | 119 593 604 |
| İlk istem | — | 126 534 481 | 126 667 892 | 5 541 926 328 | 5 986 382 994 |

Dalga 186 iş sayıları ve doğrulamaları korundu. Dizin satırı bir ilk ve
yedi sıcak turun ortalamasıdır. İlk okuma öncesi fsync ve
POSIX_FADV_DONTNEED istendi. Aygıtın fiziksel önbelleği ölçülmedi.
Okuma saati açmadan sonra başlar, doğrulama öncesi durur. Yazma
satırında bir ısınma sonrası dört kez başka dosyanın bir baytını
değiştirip 4 KiB okuduk. Linux'ta değişikliği fsync izler. Her okunan
bayt denetlenir. Bu satır ardışık yazma ve okuma arasındaki önbellek
etkisini ölçer. Süreçler arası görünürlük ayrıca sınandı. TCP eşleri
yalnız konağın 127.0.0.1 sunucusunu kullanır.

İlk 4 KiB iki mimaride de uzadı. x86 oluşturma ve silme ortancası da
yükseldi. ARM64'te dizinin sekiz turluk ortalaması Linux'un 3,86 katı.
Küçük örneklem, TCG ve paylaşımlı makine nedeniyle zamanları kabul
eşiği olarak kullanmıyoruz. Aynı yükün gerçek disk isteklerini ve
TCG komutlarını ayrıca sınırlıyoruz.

## Fiziksel okuma ve yazma

QMP query-blockstats ile yalnız ilgili diskler sayıldı. ARM ölçümünde
çalıştırılabilir dosya önce ısıtıldı. PC deneyinde ilk boş çalıştırmada
USB'den 5 istek, ikincide 0 geldi. Dosya yükleri her baytı, dizin yükü 16 kaydın
uzunluğunu, baş harflerini ve satır sonlarını doğrular. Her hücre ilk ve tekrar istek sayısını gösterir.

| Disk | 4 KiB önce | 4 KiB sonra | 1 MiB önce | 1 MiB sonra | Dizin önce | Dizin sonra |
|---|---:|---:|---:|---:|---:|---:|
| VirtIO ARM | 3 / 0 | 3 / 0 | 88 / 0 | 65 / 0 | 3 / 0 | 1 / 0 |
| SATA | 6 / 1 | 6 / 0 | 79 / 64 | 65 / 0 | 3 / 0 | 1 / 0 |
| NVMe | 6 / 1 | 6 / 0 | 79 / 64 | 65 / 0 | 3 / 0 | 1 / 0 |
| USB | 3 / 1 | 3 / 0 | 79 / 64 | 65 / 0 | 3 / 0 | 1 / 0 |

Büyük okuma 64 adet 16 KiB veri isteği ve bir 16 KiB FAT penceresi,
toplam 1 064 960 bayt. Eski PC 1 056 256 bayt okuyordu. Daha az
istek karşılığında 8 704 bayt ek okuma var. ARM eski toplamı 1 089 536
bayttı. Dizin zinciri doğrulandıktan sonra 3 sektör tek 1 536 baytlık
istekte alındı. Çoklu okumada hata gelirse istenen tek sektör denenir.

Tek bayt değiştirmede QMP yazma / flush sayıları ARM 12 / 6, SATA
20 / 9, USB 20 / 9 ve NVMe 20 / 0. Aynı PC imaj düzeninde eski
çekirdek de aynı sayıları verdi. NVMe'de sıfır QMP flush bağımsız
bir kalıcılık garantisi sağlamaz. Yazma planı ve flush sırası korunur.

## Yerleşim ve geçersiz kılma

* Büyük havuz 1 352 848 bayttır. 64 ad, 304 ortak veri sayfası,
  16 küçük ELF sayfası ve tek FAT penceresi içerir. 32 sayfalık
  küçük havuzun boyutu değişmedi. ARM tarafında ek 4 384 bayt
  dizin ve son yol için ayrıdır.
* UEFI ayırıcısı 331 ardışık çerçeve ayırdı. Son imajda başlangıç
  0x13c000, öbek aralığı 0x239b000–0x3f9b000. Tam çerçeve aralığı
  açılışta öbek ve KG_USER_MIN ile karşılaştırılır. Geçersiz aralık
  iade edilir. Şifreli, sanal, kimliği belirsiz ve kopuk aygıtlar
  eski dosya yolunu kullanır. SATA ve NVMe mevcut bd_ic_yazma,
  USB bd_usb_yazma ve bağlantı nesli ile doğrulanır.
* Dosya vekilinin tek sahipliği altında yalnız başarılı değiştirme
  ve tek sürüm adımı için dosya ile üst dizin kimlikleri silinir.
  Sayfalar kimlikle etiketlidir. ASCII harf eşleri birlikte düşer.
  ASCII dışı olası eşlerde ortak önekten sonra ihtiyatlı davranılır.
  Bu durumda bazı ilgisiz adlar da düşebilir. Bağ, kullanıcı, yazım
  sayacı veya ortam nesli uyuşmazlığında tümü geçersizdir. FAT
  penceresi tekil yazımda da temizlenir.
* x86 kabuk ve dosya çağrı dağıtıcıları kapsam dışındaki
  test/ornekler altındadır. Ayrı **onbellek197_pc** hedefi, UEFI_KAYNAK
  üzerinden build altında aynı kabuk birimini yeni dosya vekiliyle
  bağlar. Çağrı kalıplarının her biri tam bir kez aranır. Varsayılan
  kem_os_pc_img ve PVH imajları bu vekili otomatik açmaz.

## Doğrulama ve tekrar

Dalga 197 kapısı iki mimaride aynı 16 kuralı birer kez bozup beklenen
hata kodunu arar. ARM EL0'da ayrıca oluşturma, yazma, kesme, taşıma,
silme, aynı adla yeniden oluşturma ve süreçler arası okuma bozuk
imajda 14, 15, 17, 20, 21, 34 ve 32 ile yakalandı. Dolu disk için iki
FAT kopyası ve her küme kontrol edilir. Ebeveyn açık tanıtıcıyla A
okur, çocuk B yazar, ebeveyn aynı tanıtıcıyla B okur. Konuğa kapanış
yaptırmadan QEMU kesilir. Yeniden bağlamada B ve aynı porta takılan
yeni USB ortamında C beklenir. ARM ayırma ve yapılandırma değişimi
193 kapısında, ara kesintiler Dalga 49 ve 80 kâhinlerinde ölçülür.

Kök Makefile son sürücü parçalarını doğrudan içermez. Depo kökünden
aşağıdaki hedefleri tek tek çağırın. İlk derlemeler ayrı önkoşullardır.

```sh
make -j1 -f Makefile -f tests/drivers/Makefile.drivers onbellek197_pc
make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_onbellek197
make -j1 -f Makefile -f tests/drivers/Makefile.drivers onbellek197_kenar
```

Ölçüm için önceki ARM imajı ve x86 UEFI derleme dizini saklanır.
UEFI dizininde k.elf ve esp/EFI/BOOT/BOOTX64.EFI bulunmalıdır.
Aşağıdaki eski girdiler bu koşumdaki yerel adlardır. ARM imajları
52d851d77 ve ecf9e3cc4 sürümlerinde calistir_kem_os_arm çıktısıdır.
PC tabanı ecf9e3cc4 kabuğunun UEFI_YALNIZ_DERLE=1,
KEMGU_TAHLIYE=1 ile hazırlanmış dizinidir. Aşama deneyi yalnız ARM
süreç, FD ve VFS dosyalarını seçili sürümden alır. Geçici derleme
birimindeki sayaçlar yalnız QMP için görünür tutulur.

```sh
export PYTHONPATH=tests/onbellek193:tests/qemu:tests/drivers/uart:tests/drivers/disk:tests/drivers/ag:tools:tools/codex:tests/hizos186
python3 -B tests/onbellek197/asama.py 52d851d77
python3 -B tests/onbellek197/asama.py ecf9e3cc4
python3 -B tests/onbellek197/asama.py
python3 -B tests/onbellek197/olc197.py build/d197/base/kem_os.img build/kem_os.img --cpu 12 --tekrar 9
python3 -B tests/onbellek197/olc197.py build/d197/xbase build/onbellek197_pc --cpu 12 --tekrar 3
python3 -B tests/onbellek193/tutarlilik.py
```
