# Dalga 88 bulguları

## 24 Aralık · A

Kaynak kg93, run-xusyynct, yerel make.log. Günlüğün gösterdiği son durumlar aşağıda.
Kök sınıfları ölçümün hangi koşulda düştüğünü gösterir. Tek bir kayıttan
konuk ürününün her zaman doğru olduğu sonucu çıkmaz.

| Kapı | Kırmızıya karar veren koşul |
|---|---|
| bm_x86_smp_kilit | Konak 480 sn, sekiz işlemcide tamamlanan 62.998. QMP artık kritik bölüm sayacının ileri hareketini izler. |
| arm_zaman_orani | Konuk CNTVCT içinde 50 kesme, 65,58 Hz. Taban artık vCPU kuyruk süresi ve konuk boşluğunu birlikte ölçüyor. |
| arm_mcs_ilerleme | KVM tur 93 konak süresi 20 sn. Sayaç 7.044'ten 8.122'ye gelmiş. |
| bm_x86_ag_iki | Kâhin dinleme kaydını gözlemeden istemciyi başlattı. -111 reddi. İlk SYN anı geçmiş kayıttan doğrulanamıyor. |
| tcp_coklu | Konak accept sonrası ilk konuk sayaç okuması 7. Slirp kabulü konukta 8 etkin bağlantı kanıtı vermiyor. |
| dhcp_kira | İlk seri bayttan önce 45 sn duvar sınırı. DHCP alışverişi henüz sınanmadı. |
| x86_surucu_ag | Alt make TCP ve DHCP hatalarını taşıyor. |

G50 eski 132/131 farkı için tabanda pcap kapanıştan sonra okunuyor.
G56 eski “Tüketilen tuş d” 8 sn konak sınırı. G76 “surec dosya esitleme
hatasi” kökü bu günlükten belirlenemiyor. ACPI S5 TCG yolu zaten HLT
bekliyor. G90 “ARM SMP TIK HATA” konukta tüm çekirdeklerin ortak 2 sn
penceresi. Şimdi 25 kesme sayısı korunup her çekirdekte 2 sn ilerlememe
denetleniyor.

### Kayıttan tam satırlar

```text
AssertionError: 7
AssertionError: Açılışta seri çıktı YOK (firmware/EFI evresi; ilk bayt gelmedi): dalga12_kahin.py:226 Console.__init__.<locals>.kabuk_hazir: 45 sn sınırı, süreç rc=None, son durum=False
bekle.BeklemeAsimi: bütün çekirdeklerin bilet stresi: 480 sn sınırı, süreç rc=None, son durum=(b'ET 259485696 56\nACPI_TABLO MCFG 259481600 60\nACPI_TABLO WAET 259477504 40\nACPI_TABLO BGRT 259473408 56\nFADT_DURUM 3 2 33957\nFADT_RESET 1 3321 15\nFADT_GAS 8 0 0\nFADT_PM 1544 0 0\nACPI_DSDT 259497984 8990 9\nACPI_S5 259497984 0 0\nACPI_S3 259903488 8448 1\nAPIC_LAPIC 4276092928 0 327700\nAPIC_IO 4273995776 0 24\nAPIC_ISO 0 2 0\nAPIC_ISO 5 5 13\nAPIC_ISO 9 9 13\nAPIC_ISO 10 10 13\nAPIC_ISO 11 11 13\nAPIC_YOL 0 2 32\nAPIC_YOL 1 1 65569\nAPIC_YOL 12 12 65580\nAPIC_REF 59033637 1000000 624951\nAPIC_YOL 0 2 65568\nAPIC_KAL 10 3689315 624951\nSMP_CPU 0 0 0\nSMP_CPU 1 1 0\nSMP_CPU 2 2 0\nSMP_CPU 3 3 0\nSMP_CPU 4 4 0\nSMP_CPU 5 5 0\nSMP_CPU 6 6 0\nSMP_CPU 7 7 0\nSMP_SAYFA 4096 242331648 33878016\nSMP_AP 1 1 13447\nSMP_AP 2 2 13234\nSMP_AP 3 3 13681\nSMP_AP 4 4 11858\nSMP_AP 5 5 13598\nSMP_AP 6 6 12646\nSMP_AP 7 7 11045\nAPIC_HAZIR\n', ((63006, 63001), (62998, 1, 1, 0)))
make: *** [Makefile:5643: calistir_x86_surucu_ag] Error 2
AssertionError: ('nc -z 10000 192.0.2.1 9121 < iz.bin', b'nc: baglanti -111\nKABUK_HAZIR\n')
AssertionError: (65.5778821605119, 1000000000, 762452192, 50)
{"tur": 93, "ok": false, "iz": [{"sn": 2.0063, "pc": [1073742616, 1073742616], "wfe_kvm": [1972, 614], "toplam": 2159, "isler": [0, 0], "kuyruk": 1073786944, "dugumler": [[0, 1073786944], [1, 0]]}, {"sn": 4.0032, "pc": [1073742616, 1073742616], "wfe_kvm": [2527, 2492], "toplam": 2715, "isler": [0, 0], "kuyruk": 1073786944, "dugumler": [[0, 1073786944], [1, 0]]}, {"sn": 8.0053, "pc": [1073742616, 1073742616], "wfe_kvm": [6303, 3863], "toplam": 4088, "isler": [0, 0], "kuyruk": 1073787200, "dugumler": [[1, 0], [0, 1073787200]]}, {"sn": 16.0063, "pc": [1073742616, 1073742616], "wfe_kvm": [9258, 9055], "toplam": 7044, "isler": [0, 0], "kuyruk": 1073787200, "dugumler": [[1, 0], [0, 1073787200]]}, {"sn": 20.0055, "pc": [1073742616, 1073742616], "wfe_kvm": [10335, 11375], "toplam": 8122, "isler": [0, 0], "kuyruk": 1073787200, "dugumler": [[1, 0], [0, 1073787200]]}], "son": ["SMP MCS BASLA", "CPU_ON conduit=HVC ret=0x0"]}
MCS 99/100
```

## B · C84-001

İlk yazı kurulum işareti (LBA 34). Sıradan bölüm izni bunu reddetmeye
devam ediyor. USB veya ağ kurucusu hedefin iç disk olduğunu, bağlı
olmadığını ve onay verildiğini doğruluyor. Yeni kurulumda uçlar dahil
tüm sektörlerin sıfır olması gerekiyor. Var olan yarım kurulumda aynı
kaynak kimliği ve geometriye bağlı geçerli işaret ile iki uçtaki diğer
sektörler denetleniyor. İşaret, kesinti sonrasındaki devam yoluna ait.

Kurulum planı BAR, port, kapasite ve yazılabilir aralıklarla yalnız
yerel aygıt kopyasında taşınıyor. İlk yazı veya FLUSH başarısız olsa
da aygıt tablosuna geri koymadan önce izin siliniyor. LBA 0 yeniden
açıksa değişmez ihlali. Şifreli kurulumdan sonra açılışta ayrıca iki GPT
kopyası, kurulum geometrisi, parola ve FAT kontrol ediliyor. Normal
yazma izni o veri bölümünün fiziksel sınırlarında kalıyor.

Dalga 46'nın dolu hedefte SIL onayıyla silme beklentisi, madde 7 ile
çelişiyor. Artık onaydan sonra da dolu hedefin özeti korunuyor. Aynı
oturumun ardından boş hedefte SIL ile gerçek kurulum ve yeniden açılış
beklentisi var. Boşluk denetimi atlanan ayrı imajda yabancı veriye
rağmen KUR TAMAM geldi ve kâhin düştü. İade kaldırılınca çekirdek
KUR YETKI IADE ile durdu ve kâhin yine düştü.

## C · Sabit sayıda yoklama taraması

- VirtIO ağ TX ve blok used.idx için 100.000.000 tur vardı. ARM'de
  CNTVCT/CNTFRQ, x86'da kalibre TSC ile iki saniye, her turda YIELD
  veya PAUSE uygulanıyor. Son okumadan sonra tamamlanmamış kuyruğun
  DMA alanı tekrar kullanılamıyor. TX zaman aşımında vnet_tx_asim bir
  artıyor ve çağıran -4 alıyor. RX'teki 100 tur yerine en çok bir
  mikrosaniye sonra olay döngüsüne dönülüyor.
- NVMe ve AHCI kapı zili 2 sn TSC yanında 50 milyon tur sayıyordu.
  Artık yalnız değişmeyen saat okununca sayılıyor. AHCI bağlantısı
  12 ms, panik AHCI ve xHCI 100 ms. I219 maske beklemesi TSC ile
  sınırlandı. PS/2 ve 8042 giriş ve yanıtları 500 ms, LED 10 ms.
- drivers/{nvme,ahci,usb} durum makineleri Bekle(1000) ile süre
  istiyor. Gerçek yürütücüde bm_gc_bekle artık yalnız durmuş TSC için
  tur sayıyor. G/Ç kalibrasyonundaki PIT kanal 2, microvm kanal 0 ve
  LAPIC ilk PIT IRQ korumasında henüz kalibre saat yok. kem_elf,
  kem_gorev_cekirdek ve kem_zaman içindeki guard sınamaları görev ve
  zamanlayıcı açılışına ait. Bunlar değişmedi.
- ARM KVM 0xa003f00 istisnasında PC 0x401ce904 arm_ag_hedef içindeki
  `ldr w8, [x0], #-0x100` idi. Sabit adresli kgic_oku32 ile iki
  kapasite okuması da düzeliyor. x86 microvm'de PIT kanal 2 yerine
  henüz IRQ0 kurulmadan 11932 darbeyle kanal 0 kullanıldı.
- x86 kâhini kem_uart_bayt içinde outb ve inb bekliyor. İlk ikili
  kem_uart_ham_yaz'a atlıyordu. COM1 ve PCI UART içinde 100.000 turluk
  iki THRE beklemesi daha bulundu. Hazır vericide doğrudan yazılıyor.
  Verici meşgulse kalibrasyon sonrası 2 ms TSC ve PAUSE, erken panikte
  veya TSC durduğunda sonlu tur koruması var. Önceki süre aşımı davranışı
  korundu. COM1 son yazıyı deniyor, PCI UART baytı atlıyor. Kök tarifi
  değiştirmeden iki G/Ç komutu da artık istenen işlevde görülüyor.

## D · C84-002

Yalnız ölçüm imajı TSC okuyor. GUNLUK.TXT açma, eski kaydı okuma ve
önceki kapanışı değerlendirme ilk sütunda. Günlük metnini üretme ve
kayıt birleştirme ikinci sütunda. FAT planının tüm sektör istekleri
üçüncü sütunda. Yazma ve FLUSH sütunları tanı yolundaki ham çağrıları
ölçüyor. Bunlar tek tek medyanlar, toplam açılış süresini vermez.
Örneğin cihaz taraması ve /ev/donanim.txt kopyası bu aralıkların dışında.

| Yedi çift, tanı açık | Açma ms | Biriktirme ms | FAT ms | Yazma ms | FLUSH ms | Yazma sayısı | FLUSH sayısı |
|---|---:|---:|---:|---:|---:|---:|---:|
| Önce | 21,564 | 3,963 | 52,421 | 101,513 | 106,971 | 143 | 55 |
| Bitişik sektörler | 24,429 | 4,855 | 62,885 | 68,522 | 123,489 | 87 | 55 |
| Ortak kalıcılık noktası | 22,855 | 4,395 | 72,048 | 78,423 | 103,965 | 87 | 50 |

Her açılışta ara sürücü kayıtları, donanım raporu ve son aşama ayrı
kalıyor. Başlatma sırasında güç kesilirse SURUCU_BEKLENIYOR kaydı
bir sonraki güvenli kip kararını belirliyor. Birleştirme yalnız aynı
aşamada aynı türde bitişik sektörlerde, en çok 64 KiB. Yeni dosya
zincirine henüz hiçbir dizin başvurmuyor. Bu nedenle yeni veri ve
günlük gövdesi ilk ortak FLUSH ile kalıcı olabiliyor.

Kirli BPB ve yedek kopya işlemden önce, yeniden oynatılabilir başlık
gövde kalıcı olduktan sonra yazılmalı. FAT kopyaları, dizin ve eski
zincirin serbest bırakılması aşama sırasını koruyor. Günlüğü boşaltma
meta verinin kalıcı olmasını, temiz durum ise işlemin tamamlanmasını
bekliyor. Bu sınırları silmek kesinti anında yarım bir zinciri
yayımlayabilir veya tamamlanmamış işlemi temiz gösterebilir.

Son ölçümde son yazı etkisi %0,979. Ortak EFI öncesi 4688,834 ms ile
eş çift etkisi %10,123. Ham eş çift farkı %1,183. Farklı koşulardaki
oynaklık nedeniyle %5 kabulü sağlanmış sayılmadı.

## Ek 2 · G73

`KEMGU_KESINTI_SAYAC=1 make -j1 calistir_x86_bolum_kesinti` iki kere
geçti. Her birinde bir FLUSH sırası ve iki tohumla 20 kesinti ve 20
kurtarma var. ARM64 konakta x86 QMP query-kvm 82 kez False döndürdü.
İlk koşu 83,50 sn, aynı çekirdek önbellekten gelince 64,93 sn.
Farkın tamamı derlemeye atfedilemez. İki işçinin süreleri örtüşüyor.

| Ölçüm (ms) | Derlendi | Önbellekten |
|---|---:|---:|
| Kesinti öncesi açılış medyanı | 554,19 | 565,98 |
| Kurtarma açılışı medyanı | 610,93 | 615,27 |
| Komuttan NBD kilidine medyan | 539,85 | 510,22 |
| Kilitten bildirime medyan | 0,053 | 0,059 |
| Sıra deneyinde 19 yazmanın QMP toplamı | 2,643 | 2,259 |
| Kilit bırakıldıktan sync sonuna | 566,74 | 75,33 |

Sıra deneyinde komuttan kilide 495,12 ve 498,28 ms geçti. Tamamlanan
disk yazmaları bunun yaklaşık %0,5'i. QMP'de bekletilen FLUSH tamamlanmış
görünmedi. Dalga 83 ölçümünde TCG'de 21,22 sn ve ilk açılış medyanı
569 ms idi. Bu koşumda yavaşlık x86 KVM olmadan da ortaya çıktı.
Bu konakta x86 KVM etkinleştirilemediği için eski 83/13 farkının
hızlandırıcıya bağlı kısmını ayırmak mümkün olmadı.

### A · Rota kâhininde komutun değişmesi

Yükte ağ turu 10'da TCP ve DHCP geçti. rota_qmp.py:56 satırında
`AssertionError: b'HATA ping argumanlari\n[ping.elf pid=2 cikis=2]\n'`
geldi. Seri günlükte girilen komut yoktu. Aynı imajda ilk 9 tuşunun
bırakmasından önce kâhini 1,35 sn durdurunca ekran aynasındaki komut
`ping 199999999999999999998.51.100.7 1 0 1000` oldu. Aynı hata ve
çıkış kodu oluştu. Bu, ilk hatayı üretebilen ölçülmüş bir yol.
Özgün turda hangi tuşun değiştiği belirlenemedi.

Yalın USB karakterlerinde QEMU sanal saati basma ve bırakmayı birlikte
planlıyor. 2 ms tuş süresi başarı ölçütü değil. İki raporu ve önceki
duruma dönüşü yine konuk belirliyor. Aynı 1,35 sn konak durmasıyla
/32 ve /24 ARP çıkışları ve ping geçti. Yanıtı işlevle doğrulayan
komutlarda da hata halinde komut-ayna.bin saklanıyor.

### D · Birleşik sürümde yeniden ölçüm

Yedi çiftte tanı açık aşama medyanları açma 20,056 ms, biriktirme
3,515 ms, FAT 44,857 ms, yazma 68,429 ms, FLUSH 90,945 ms.
81 yazı ve 50 FLUSH. Ölçülen imaj da değiştiği için önceki 87 yazıyla
aradaki altı çağrı ek bir optimizasyon olarak sayılamaz. Ham eş çift
etkisi %8,203, ortak EFI öncesi ile %7,591, son günlük %0,981.
[Dalga 87'nin ayrı ölçümü](codex87_bulgular.md#ek-havuz--esp-tanısı-ve-ilk-istem)
de açılışın 11–13 kayıtları ve donanım raporunun maliyetini ayırıyor.
Bu kayıtları son isteme ertelemek güç kesilince son başlatılan
sürücünün bilinmesini engeller.
