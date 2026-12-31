# Dalga 200 — Çekirdek ve masaüstü hız haritası

Taban `2253ceebc`. [Sayısal harita](codex200_harita.tsv) her işi kendi
birimiyle verir. Sıralama ilk üç açılışın ARM64 KVM / Linux ortanca
oranlarına göre sabitlendi. Geçişi ayrıca sıralamak aynı boru deneyini
iki kez sayardı. Ölçüm aracı sonradan gerçek yüzey modülünü içe alacak
şekilde düzeltildi. Aşağıdaki önce ve sonra değerlerinin **ikisi de**
bu son araçla, aynı makinede üçer kez ölçüldü.

## Ölçümün sınırları

* Tek vCPU, AArch64 konak. KVM vCPU iş parçacığı ve yerel Linux C süreci
  CPU 12'de. KVM'de CNTVCT_EL0 ve okunan CNTFRQ_EL0, Linux'ta
  CLOCK_MONOTONIC_RAW. Aynı makinedeki başka işler süreleri etkileyebilir.
  Linux'un dinamik bağlı ELF'i ile KEMGU'nun küçük ELF'inin yükleme
  maliyetleri farklıdır. KEMGU zamanlarına konuk geçişi ve kesmeler dahil.
* x86_64 TCG'de birim, konuk komutu. RDTSC çifti arasındaki çeviri
  bloklarının komut sayılarını QEMU eklentisi toplar. ARM TCG'deki
  karşılığı MRS CNTVCT_EL0. Sayaç sınırında bloğun kalanını çıkarır.
  Erken kesilen bloklar için yaklaşık sayımdır. Toplam 24 artan sınır
  ve çıktı sırası zorunlu. Kapanış kapısı saat hızını sınamaz.
  TCG sayısını Linux nanosaniyesine bölmek fiziksel bir oran vermez.
* Konuk komutu, seri yankı, derleme, diski hazırlama, sonuç yazımı ve
  görüntü özeti pencere dışında. Üç ortamda aynı boy ve içeriğin
  denetimi var. Girdi olarak depodaki PSF'nin aynı glifleri kullanılır.
  Her yük için ortanca alınır, ardından iş sayısına bölünür. Her iki
  seride de Linux yeniden ölçüldü. Kazanç KVM önce / KVM sonra.

| İş | Pencere içeriği ve birim |
|---|---|
| pid | İlk PID bilinir, 8 192 sistem çağrısının her biri karşılaştırılır. |
| sayfa | 0x54c00000'dan itibaren 128 ayrı 4 KiB sayfada ilk sıfırı oku ve bir bayt yaz. Linux anonim eşlemesi önceden kurulur. |
| surec | Isınmadan sonra sekiz ELF başlatma, başarılı çıkış ve bekleme. |
| boru | İki süreç, iki boru, bir ısınma ve 64 tek bayt gidiş dönüş. |
| gecis | Bir gidiş dönüşün yarısı. Sistem çağrısı ve eşzamanlama dahil, salt yazmaç değiştirme süresi ayrıştırılmadı. |
| boru_akis | Aynı boruda 64 × 4 KiB ve son onay, birim 256 KiB. |
| ayir, iade | Isınmış öbekte 128 × 256 bayt ayırma ve ilk bayt yazımı, sonra ters sırayla iade. Aradaki içerik denetimi hariç. |
| bilesik | 64 kez 128 × 64 doldurma ve 112 × 56 yüzeyi (8,4) konumuna kopyalama. |
| yazi | 128 kez 16 adet 8 × 16 glif, iki sabit renk. İlk tablo kurulumu dahil. |
| kaydir | 64 kez 60 satırı dört satır yukarı, sonra aşağı taşıma. Birim çift yön. |
| sabit | 64 değişmeyen kare, her birinde 128 adet 8 × 8 kutu. Son pikselin değiştiği kutu ayrıca sınanır. |
| cift | İki UDP soketi arasında 127.0.0.1 üzerinde 64 tek bayt gönderme ve alma. Kaynak ve içerik denetlenir. AF_UNIX socketpair değil. |

ARM64'te sayfa hatası `kem_surec_hw.kem` içindeki `ael_buyut` yoluna
girer. PC'de `kxs_esle` öbeğin tamamını eşler, `kxs_bellek_sifirla`
önceden sıfırlar. PC'nin ilk dokunuş sütunu sayfa hatası maliyeti
olarak yorumlanamaz. Sayfa izinleri, bölge ve çekirdek tamponlarının
ömrü aynı kaldı. ARM deneyinde ağ kartı yok. PC'de kart gerektiren
kabuğa dışarıya kapalı E1000 verilir. Trafik konuk içinde kalır.

## İlk beş ve ek ölçümler

| İlk taramadaki sıra ve KVM/Linux | Önce ns | Sonra ns | KVM kazancı | PC komut oranı |
|---|---:|---:|---:|---:|
| Kaydırma 12,575 | 9 189 | 2 301,25 | 3,99× | 3,83× |
| Bileştirme 6,203 | 7 234 | 1 931 | 3,75× | 3,14× |
| UDP çifti 3,519 | 8 911 | 9 058,75 | 0,98× | 1,00× |
| Boru 3,213 | 14 224 | 14 343,25 | 0,99× | 1,00× |
| Yazı 3,166 | 1 307,25 | 481,75 | 2,71× | 3,64× |
| Ek, boru aktarımı | 555 088 | 453 968 | 1,22× | 1,00× |
| Ek, sabit kare | 2 243,75 | 1 787,25 | 1,26× | 1,37× |

İlk taramada 256 KiB aktarımı 2,725 oranıyla altıncıydı. Yeniden ölçümde
Linux referansı 150 224 ve 268 752 ns arasında değişti. Aktarımın ilk
beşe girdiği bu seride de yalnız KVM süreleri arasındaki 1,22× oranını
kazanç saydım. Dokuz dönüşümlü çiftin önceki ölçümü de 559 440 → 454 224
ns verdi. Tabanın 65 kısa tur sonrası hizaları ayrışmış kopyası bayt
başına altı komut kullanıyordu. Sekiz sabit ofset ve hizalı yerde dört
sözcükle ARM TCG 3 372 468 → 1 738 192 komut oldu. 2× süre kazanımı yok.
Birleşik ARM kaynağının iki geçici kopyasında dördüncü sözcük ve sekizinci
bayt bozuldu. Sınır programı sağlam imajda 0, ikisinde de 46 döndürdü.

PID süresi de 48,10 → 52,92 ns çıktı. PID yoluna dokunulmadı. Bu küçük
değişimleri ve PC komut farklarındaki kesme gürültüsünü kazanç saymıyorum.

## Uygulama ve kanıt

* Kaydırmada eski iç döngünün 32 bit piksel yükleme ve yazma çifti
  yerine dört 64 bit sözcük taşıyan grup var. Aynı yüzeyde aşağı
  taşıma sondan başlar. Kırpma, tek genişlik, uygunsuz hizalama ve
  aynı satırda sağa örtüşme genel kopyaya gider.
* Bileştirmede dolgu için 32 bit renk iki yarıya kopyalanır ve bir
  turda sekiz piksel yazılır. Tek son piksel yüzey API'sinde kalır.
  Adımlar açık satır adreslerinin farkından gelir.
* Yazıda her piksel için ayrı bit seçimi yerine 16 olası yarım satır
  açılır. Ön ve arka renk anahtarı değişince tablo kurulur. 272 bayt
  glif tahsisinin içinde, aynı ömürdedir. UTF-8 çözümü ve bulunamayan
  glifin arka planı korunur.
* Değişmeyen tam şerit sunulmaz. İzde tek renk etiketi veya birebir RAM
  karşılaştırması gerekir. Kısmi kareler etiketi geçersiz kılar. Özetler
  yalnız doğrulama amaçlıdır. Eksik bir köşe dahi sıradaki sunumu tetikler.

ARM ölçüm ELF'lerinin dökümünde taban `ciz200` içindeki 0x54202794
`str w2,[x3],#4` ve 0x54202a78 `ldr w0,[x16],#4` ardından 0x54202a84
`str w0,[x17],#4` var. Son ELF'te `masa_doldur` 0x54201ae0 ve
`masa_kopyala` 0x54201984'ten itibaren 0, 8, 16 ve 24 bayt ofsetlerinde
`str x` kullanıyor. Yazıda eski 0x54201a98 `str w1,[x17]` yerine hızlı
dalda 0x54201f10–0x54201f28 dört `str x` var. Adresler bu derlemeye özgü.

Python piksel hesabı, Linux C, eski ve yeni ARM64 ve PC sonuçları sırayla
1784378177, 1386339448, 1637519494 ve 1637519652. Bunlar 128 × 64 pikselde
`v = (257*v + renk) & 0x7fffffff`, başlangıç 1. Ayrıca 256 sınır durumu
ve 2 048 olayda pikseller tek tek karşılaştırıldı. Kopya, dolgu, renk,
tekrar sunum ve son piksel bozmalarının çıkışları 51, 52, 53, 55, 56.
Kapı her komut tavanını, sıfır sayımı ve her özette tek bit farkını da
ayrı ayrı reddeder. Dalga 176 gerçek 1280 × 800 GOP ekranının ilk kare,
tuş, EOF ve fare sonrası SHA-256 özetlerini eski sabitlerle doğruladı.
Ctrl+C sonrası istem de geri geldi.

## İki kısa aktarımda sınır

KVM'de yedi açılışta yalnız deney imajına sayaçlar eklendi. PID çağrısının
boş ilk girdisi ölçüm grubunu seçer. QMP sonuçları pencere dışında okur.
`av_kesme` içinde 0x4019c470'te sayaç, ardından frekans okuması ve
`bl arm_seri_topla` var. 0x40148c4c'deki `ldr w17,[x20,#0x18]` PL011
FR okur, `tbnz w17,#4` RXFE'yi sınar. Boş FIFO da aygıt okuması gerektirir.
Ön plandaki ELF'in her turunda Ctrl+C ve ham girdi bu yoldan izlenir.

| 64 iş, bağımsız ortancalar | Toplam ns | Yoklama | Yoklama ns | FD vekili ns | Yoklama payı aralığı |
|---|---:|---:|---:|---:|---:|
| Boru | 942 448 | 192 | 623 168 | 128 528 | %65,59–67,01 |
| Çift | 588 064 | 128 | 410 768 | 90 800 | %68,79–71,02 |

Bu yoklamaların süresi ve sayısı korunursa geri kalan iş sıfıra inse bile
toplam / yoklama oranı ortancalarda 1,51× ve 1,43×. Yedi turdaki en düşük
paylarla bile sınır 1,53× ve 1,46×. Sayaç okumalarının yükü dahil. Bu,
mevcut KVM düzeninde ve aynı seri hizmetiyle geçerli bir sınırdır.
Yoklamayı seyrekleştirmek Ctrl+C teslimini değiştirir. Tek vCPU'da iki
hazır süreç taramasını atlama deneyi ARM TCG'de boruda 642 654 → 610 398,
çiftte 494 159 → 483 919 komut verdi. Dokuz dönüşümlü KVM çiftinde
14 160 → 14 176 ve 8 842 → 8 851 ns. Bu değişiklik geri alındı.

## Açılış payları

Üç soğuk QEMU süreci. Konak dosya önbelleği temizlenmedi. KEMGU ve Linux
ARM64 için 256 MiB RAM, tek vCPU, KVM, GICv3 ve seri konsol. İlk istemden
sonra komutun yankısı beklendi. Son satır sonu gönderilince ikinci sayaç
başladı, istemci `ISTEMCI200` yazınca durdu. Başarılı çıkış ayrıca
doğrulandı. Toplam her turda iki pencere toplanarak hesaplandı. Ortancalar
ve oranlar bağımsız alındığı için evreler tam toplanmaz.

| ARM64 KEMGU, ardışık seri işaretler | Ortanca ms | Tur içindeki payın ortancası |
|---|---:|---:|
| QEMU başlangıcı → BOOT OK | 91,011 | %92,07 |
| BOOT OK → VIRTIO-BLOK | 0,377 | %0,40 |
| VIRTIO-BLOK → GIC/ZAMANLAYICI | 2,343 | %2,25 |
| GIC/ZAMANLAYICI → VFS | 0,180 | %0,17 |
| VFS → KABUK | 2,385 | %2,29 |
| KABUK → ilk istem | 3,033 | %3,20 |
| Komut sonu → ilk istemci çıktısı | 0,597 | %0,63 |

İlk pencere QEMU kurulumu, imaj yüklemesi ve erken çekirdek işini birlikte
kapsıyor. KEMGU FAT üzerinde çalıştı. Linux 7.0.0-1028-nvidia, statik
BusyBox ve aynı on baytı yazan statik C istemcisiyle bellekteki initramfs
üzerinden açıldı. Linux'ta isteme 424,801 ms, istemciye ek 21,397 ms.
Yerel hazır /bin/sh ile aynı C deneyi 0,417 ms sürdü. Konukta terminalin
girdiyi teslim etmesi de ölçülür. Bu karşılaştırma iki kurulum içindir,
yalıtılmış ELF maliyeti veya genel dağıtım açılış süresi sayılmaz.

PC'de UEFI ve ilk kabuk satırına kadar geçen süre 4 243 ms, komutların
%99,57'si. Seri dosyası yaklaşık 2 ms arayla okunur. İlk satır ve DISK USB
işaretleri aynı okumaya girebildiği için ayrı maliyet yüklenmedi. DISK USB
ile KABUK_HAZIR arası 10,48 ms, komuttan çıktıya 62,23 ms. Toplam 4 312 ms
TCG duvar saati Linux'la oranlanmadı.

Dalga 179 kapısındaki ayrı 173 deneyi gerçek PC masaüstü istemine kadar
1 109 317 284 komut saydı. OVMF/EFI %82,74, çekirdek %0,74, tarama
%3,22, masaüstü %13,31. Bu deneyde `bm_gc_olay_bekle` 15 820 745
komut kullandı. Sabit isteklerin toplamı 150 056 µs, olaya bağlı
isteklerin tavanı 44 000 µs. Bunlar istek değerleridir, geçen süreye
eklenemez. Farklı istemciler sebebiyle bu döküm haritadaki kısa ELF
açılışından ayrı tutuldu.

Beklemeler denetlendi. ARM64 `kgic_bekle` RWP/uyandırma için en çok
1 s, `avm_sifirla` VirtIO durumunun sıfırlanması için en çok 100 ms
bekler. Bit temizlenince ikisi de hemen çıkar. PC `kap_pit_bekle` 50 µs
aralıkla PIT kalibrasyonunu denetler. `rtc_oku` tutarlı iki örnek için en çok
2 000 kez 10 µs bekler. Çok çekirdekte INIT sonrası 10 ms, SIPI arası
200 µs, AP yoklama adımı 10 µs. Tek vCPU ölçümünde AP başlatılmaz.
İstemden önce güvenle kaldırılabilecek sabit bir gecikme bulunmadı.

## Yeniden üretim

Taban ARM imajı değiştirilmeden önce saklandı. Aşağıdaki örnek aynı
tabanı Dalga 197 derleme aracıyla geçici dizinde üretir. PC çekirdeği
iki ölçümde aynıdır. CPU 12 erişilebilir olmalı. Linux açılış deneyi için
yerel ARM64 çekirdek imajı ve statik /usr/bin/busybox gerekir. Deney
hazır imajla yönetici yetkisi istemez. Bu makinede yalnız korumalı yerel çekirdek
dosyasını okumak için yetkili salt okunur kopya kullanıldı.

```sh
make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_cekirdek200
make -j1 -f Makefile -f tests/drivers/Makefile.drivers onbellek197_pc
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH=tests/qemu:tests/drivers/uart:tests/drivers/disk:tests/drivers/ag:tools:tools/codex:tests/hizos186:tests/onbellek197:tests/cekirdek200:tests/onbellek193
mkdir -p build/d200/ilkdir build/d200/sondir build/d200/taban
python3 -B -c 'import asama, pathlib; asama.derle(pathlib.Path("build/d200/taban").resolve(), "2253ceebc", False)'
python3 -B tests/cekirdek200/olc200.py --tur 3 --taban --imaj build/d200/taban/kem_os.img --dokum build/d200/ilkdir --tsv build/d200/ilk.tsv
python3 -B tests/cekirdek200/olc200.py --tur 3 --dokum build/d200/sondir --tsv build/d200/son.tsv
python3 -B tests/cekirdek200/acilis.py --linux-imaj build/d200/konuk/Image > build/d200/bootall.log
python3 -B tests/cekirdek200/harita.py build/d200/ilk.tsv build/d200/son.tsv build/d200/bootall.log
python3 -B tests/cekirdek200/pay.py
python3 -B tests/cekirdek200/boru.py
```

[İki küçültme, komutlar ve öneriler](codex200_yamalar/C200-001-002.md)
C200-001 ve C200-002'nin varsayımlarını verir. Çekirdek derleyicisine,
soket kaynaklarına veya dil özelliklerine müdahale edilmedi.
