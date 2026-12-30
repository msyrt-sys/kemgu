# Dalga 203 — Seri giriş ve süreçler arası gidiş dönüş

Taban `57b20decd`, ARM64 üretim imajı SHA-256 başlangıcı `23e496ad6b71`.
Son imaj `806ec4981a4e`. Aynı yerel AArch64 konakta QEMU virt ve PC
kullanıldı. Bu ölçümler fiziksel UART gecikmesini göstermez.

## 1. PL011 ve GIC

BSP, DTB'deki PL011 adresini ve düzeye duyarlı SPI'yi denetler. GIC
kapasitesi, yapılandırma, BSP hedefi, GICv3 grubu, etkin bit ve UARTIMSC
geri okunur. GICv2 ve v3'te QEMU INTID 33 verdi. Hat sürekli açık kalır.
WFI için geçici açılan VirtIO hatları ayrı yönetilir. İkinci seri uç varsa,
kesme tanımsızsa veya kurulum doğrulanamazsa görev eski yoklamayı kullanır.

`arm_seri_kesme` RT'yi ICR üzerinden temizler, RX düzeyini FIFO'dan
en çok 16 bayt okuyarak indirir. DSB ve GIC EOI ile döner. RX ve RT
maskesi 0x50. QEMU'da kısa girdi ve sürekli aktarım sınandı. Ayrı bir RT
kesmesinin tek başına üretildiği ölçülmedi.

## 2. Halka, geri basınç ve Ctrl+C

Kesme kipinde 4.096 baytlık halkanın sonuna yalnız BSP kesmesi yazar.
Başını BSP kabuk ve FD yolu ilerletir. AP'ler dokunmaz. Görev baş, adet
ve incelenmemiş son eki değiştirirken yerel IRQ kapalıdır. Ctrl+C'yi
görev ön planı ve ham kipi bilerek yorumlar. İlk Ctrl+C sonrasındaki
baytlar korunur. Dolunca RX/RT maskelenir, ilk okumada yeniden açılır.
Hiç okuma olmazsa önceki iki saniyelik `sure` dolduğunda taşma hatası
verilip fazla baytlar atılabilir. Bu, dolu halkada Ctrl+C'ye erişmek için
var olan istisnadır.

1 ve 4 vCPU ile hesap, boru, kabul, ön plan çocuğu, işlem hattı,
arka planın ilerlemesi, istem öncesi girdi ve ham kip sınandı. 20.000
baytın uzunluğu ve özeti (910444) doğrulandı. ELF 143, istem 130,
ham kipte bayt 3 ve çıkış 7. Dolu halkada 6.000 bayt ve Ctrl+C tek
yazımda gönderildi.

`gecikme.py` her ölçüm için seri yazımından isteme kadar konak
monoton saatini kullanır. Tek vCPU, KVM, GICv3, 11 dönüşümlü çiftin
ortancası aşağıdadır. Ham uygulamanın 50 ms beklemesi, dolu halkada
aktarım ve geri basınç, her satırda konak zamanlaması dahildir.

| Durum | Taban ms | Son ms |
|---|---:|---:|
| Hesap | 9,069 | 2,912 |
| Boru | 4,871 | 3,646 |
| Ham | 51,817 | 51,486 |
| Dolu | 2.546,971 | 2.157,914 |

## 3. PC ve USB

x86_64 TCG, UEFI, bir vCPU ve USB klavye. İlk seri komuttan sonra
QEMU `serial_read` ve `usb_xhci_*_read` kayıtlarının artışı ölçüldü.
Açılışta her iki iz de pozitif. Tabanda 100 tıkta 100 seri ve 0 xHCI,
son imajda 101 tıkta 0 seri ve 0 xHCI okuması görüldü. Bu ölçüm
xHCI yazmaçlarını kapsar, bellek içindeki olay halkasını kapsamaz.
USB yolu değişmedi. Sonraki seri komut vektör 78 sayacını artırdı,
USB üzerinden ayrı komut işlendi.

ISA COM1/COM2 (IRQ4/3) için IOAPIC BSP'ye yöneltilir. Kayıt türü 10.
Bir kesmede en çok 16 bayt gelir. Kesme ve görev aynı BSP'de, okuma
sırasında IF kapalıdır. Dolu halka IER'i kapatır, yer açan okuyucu
yeniden açar. Denenen uç COM1. PCI seri, standart dışı port ve
kurulamayan hatlar eski yoklamayı kullanır.

## 4. Komut haritası ve uyandırma

TCG, tek vCPU ve Dalga 200'ün 24 saat sınırı. Aşağıdaki sayılar
tam pencerenin yaklaşık konuk komutlarıdır. Geçiş borunun iki uçtan
birine düşen payıdır. Ayrı bir bağlam değiştirme deneyi değildir.

| İş | Taban | Yalnız kesme | Son |
|---|---:|---:|---:|
| PID × 8.192 | 1.146.884 | 1.146.884 | 1.025.266 |
| Boru × 64 | 646.542 | 646.200 | 321.806 |
| Geçiş başına | 5.051,11 | 5.048,44 | 2.514,11 |
| UDP çifti × 64 | 497.487 | 497.359 | 141.903 |

Kernelin 0x40080000'den başlayan ilk 4 MiB'ında çeviri bloğunun
komutları başlangıç adresindeki simgeye yazılır. Kesilen bloklar,
içe açılan işlevler ve zamanlayıcı yüzünden yaklaşık dağılımdır.

| İş | Yalnız kesmeyle ilk üç | Son durumda ilk üç |
|---|---|---|
| Boru | smp_heap_ayir 66.816, ael_dilimler 60.672, kak_sureli_al 58.368 | ael_adim 54.472, afd_boru_bayt 33.440, afd_ilet 29.312 |
| UDP | kv_abi_ag 111.104, kdl.al 68.224, kdl.yaz 66.176 | afd_aralik 18.560, ael_adim 16.896, afd_ilet 16.640 |
| PID | kap_es_sync 376.832, kap_es_yukle 344.064, ael_istisna 188.416 | kap_es_sync 376.832, kap_es_yukle 344.148, kap_istisna 204.832 |

* Yerel UDP ve ELF borusunda geçici bölge ve büyük disk/ağ yapı
  kopyaları kaldırıldı. Sahiplik, FD türü, kilit ve kullanıcı adres
  denetimleri korunur. Genel dosya yolu diğer türleri işlemeye devam eder.
* Bekleyen ELF yuvaları uçta +48 bit kümesinde, uç adresi ELF
  başlığında +264'te tutulur. BSP veri, yer veya kapanış gelince
  karşı uçtakileri uyandırır. Sinyal ve iade kaydı çözer. Bir turda
  çocuklardan sonra ebeveynin sırası gelir. Uyanan ebeveyn o turda,
  dilimini almış çocuk sonraki turda çalışır. Tek çekirdek ve tek adayda
  genel tarama kalktı. SMP işçi seçimi ve dilim sınırı korundu.
* İlk ara sürümde PID 50,852 ns'den 61,941 ns'ye çıktı. Son sürümde
  yalnız doğrulanmış SVC 11 doğrudan PID döndürüyor. Diğer istisnalar
  ve yazmaç kurtarma aynı. İkinci 11 turluk seride 52,719 → 48,088 ns.

## 5. Bekleme

KVM'de 100 konuk tıkında tabanda ve sonda 100 WFI dönüşü sayıldı.
Konak saniyesi başına 100,00 → 99,41. PL011 okuması 200 → 0.
Zamanlayıcı sürüyor. Son okumayla WFI arasına giren RX olayı
maskeli son kontrolde görülür. Uykudan sonra gönderilen 32 komut
eksiksiz döndü, seri uyanış sayacı 34 oldu. Hesap işinde 50 tıkta
uyku sayısı sıfırdı.

## 6. KVM ve Linux

Son karşılaştırma 21 tur. Çift numaralı turda taban, son, Linux,
tek numaralı turda tersi. KVM vCPU iş parçacığı ve Linux C süreci
CPU 12'de. Aynı kullanıcı ELF'i, Dalga 200 sonuç ve resim denetimleri,
konuk CNTVCT_EL0 / CNTFRQ_EL0 ve Linux CLOCK_MONOTONIC_RAW.
Sayılar iş başına ns ortancasıdır. Oran son ortancanın Linux
ortancasına bölümüdür. 1,3 sınırı boru ve UDP içindir.

| İş | Taban | Son | Linux | Oran |
|---|---:|---:|---:|---:|
| PID | 52,715 | 48,365 | 109,465 | 0,442 |
| Sayfa | 4.745,375 | 1.201,000 | 2.791,250 | 0,430 |
| Süreç | 78.172 | 68.538 | 499.078 | 0,137 |
| Boru | 14.369,250 | 2.156,500 | 4.418,500 | 0,488 |
| Boru akışı | 457.184 | 185.248 | 271.248 | 0,683 |
| Ayır | 4,125 | 4,125 | 16,250 | 0,254 |
| İade | 1,250 | 1,250 | 16,500 | 0,076 |
| Bileşik | 1.925,500 | 1.928,000 | 1.161,000 | 1,661 |
| Yazı | 481,250 | 480,500 | 409,250 | 1,174 |
| Kaydır | 2.301,250 | 2.297,750 | 748,500 | 3,070 |
| Sabit | 1.782,500 | 1.782,000 | 2.533,000 | 0,704 |
| UDP çifti | 8.857,000 | 893,000 | 2.301,250 | 0,388 |
| Geçiş | 7.184,625 | 1.078,250 | 2.209,250 | 0,488 |

İlk 11 turda yalnız kesme ile boru 14.302,25 → 3.616 ns, UDP
8.865,75 → 1.886,50 ns. İkinci 11 turda son imajda boru 2.151,50 ns,
UDP 892 ns. Son 21 turda bileşik çizim +2,50 ns (%0,13), ilk 11
turluk son imaj ölçümünde +0,50 ns. İki imajda da bu işin TCG
örneği 1.680.965 komut. Paylaşımlı makinede her satır için sıfır
gerileme kesinleşmedi. Ayır, yazı ve kaydırdaki küçük ilk artışlar
21 turda tekrarlanmadı.

`pay.py` ayrı bir ölçüm imajında yedi kez çalıştı. Boru ve UDP'de
yoklama sayısı ve süresi sıfır. FD vekili ortancaları tam pencerede
36.784 ve 23.376 ns. Bu ek sayaçlı imaj hız tablosunda kullanılmadı.

## 7. Kapı ve üretim bozmaları

`calistir_kesme203` hazır çekirdeklerle ARM ve PC dahil 22,7 sn
sürdü. Soğuk önkoşul derlemeleri bu süreye dahil değil. TCG tavanları
PID 1.100.000, boru 400.000, UDP 200.000 ve boru akışı 1.850.000.
KVM süreleri kapı eşiği olarak kullanılmaz.

Eklenti her iki yönde bellek erişimini kaydeder ve yazmaları ayıklar.
Yalnız okuma kancasının ilk denemesi tabanda da sıfır gösterdiği
için kullanılmadı. 0x09000000 PL011 sayfası tabanda boruda 192,
UDP'de 128 kez okundu. Son imajda 12 pencerenin tamamı sıfır.
Pencere dışındaki pozitif kontrole ek olarak yalnız PL011
`interrupts` özelliği kaldırılmış DTB ile aynı ELF'te 192 ve 128
yeniden görüldü. Bu denetim boş girişli işlere aittir. Gerçek RX
kesmesi sırasında FIFO okunur.

GICv3 ile sekiz ayrı çalıştırmada 64'er boru gidiş dönüşü ve UDP
çifti tamamlanır. Her bozmada yalnız geçici üretim imajının tek
komutu değiştirilir. Adresler ELF simgesi ve ayrıştırılmış komuttan
bulunur, özgün sözcük sınanır. Derleyici başka kod üretirse eşlemenin
yeniden incelenmesi gerekir.

| Bozma | Gözlenen ayırt edici sonuç |
|---|---|
| PL011 dalında EOI kaldırıldı | İlk bayt geldi, INTID 33 etkin kaldı, ikinci gelmedi |
| Halka yazım indisi sıfırlandı | İlk yankı doğru, ikinci bayt yanlış yuvaya yazıldı |
| Okuyucunun bekleme adresini silen yazma kaldırıldı | Veri varken aynı okuyucu dört tık boyunca bekledi |
| Kesmesiz DTB yolunda FR sürekli boş gösterildi | IRQ kapalı kaldı ve gönderilen bayt yankılanmadı |

## Tekrar

Kök dizinden, önceden derlenmiş iki imajın yanında aynı adlı
`.elf` dosyaları varken çalıştırılır. `TABAN` yerel taban imajıdır.

```sh
export PYTHONPATH=tests/qemu:tests/drivers/uart:tests/drivers/disk:tests/drivers/ag:tools:tools/codex:tests/hizos186:tests/onbellek197:tests/cekirdek200:tests/onbellek193:tests/cekirdek203
TABAN=build/d203/base/kem_os.img
python3 -B tests/cekirdek203/kiyas.py --tur 21 "$TABAN" build/kem_os.img
python3 -B tests/cekirdek203/olc203.py "$TABAN" build/kem_os.img
python3 -B tests/cekirdek203/bosta.py "$TABAN" build/kem_os.img
python3 -B tests/cekirdek203/gecikme.py "$TABAN" build/kem_os.img
python3 -B tests/cekirdek200/pay.py
unset PYTHONPATH
make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_kesme203
```

## Kapanışta kalan hatalar

* `smp105.py:50` iki imajda da doluluk maskesi 255 iken 48 baytlık
  eski FD adımıyla sıfır sayıyor. Gerçek `AFD_YUVA` 88 ile QMP'de
  iki kez de sekiz açık kayıt görüldü.
* `ag105.py:81` 15 doğru yanıt ve IADE sonrasında başvurulu TCP
  kaydı kalmamasını istiyor. Taban örneğinde 7, sonda 10 kayıt kaldı.
  Hepsinde AV_FD sıfır, AV_KAPANIS dolu. `av_ag_birak` FD'yi hemen
  bırakıp son ACK ve TIME_WAIT için TCP kaydını tutuyor.
* `calistir_kem_os_arm_ag` ağ, kabuk ve masaüstü aşamalarını geçti.
  `dalga56_arm.py:41` LLVM ön ucunu IR aracının 0x54114000
  sınırıyla denetliyor. Salt okunur bölüm sonu 0x541163de, RW sonu
  0x54117058. Ön ucun kendi sınırı 0x54120000. Taban kaynakları ve aynı
  girdi nesnesi ile yeniden derlenen ELF bayt bayt aynı ve aynı satırda
  reddedildi. Kullanıcı adresi denetimleri ve bu üç sınama değiştirilmedi.
