# Dalga 186 · ARM64 KEMGU-OS ve Linux

## İlk ölçüm

Taban `7ce4aa100`, 29 Aralık 2026. Dokuz ayrı açılışın medyanı.
Birim ns/iş, son sütun KEMGU süresinin Linux süresine oranı. İlk beş satır
en büyük farklar. Kalıcı silme satırı aynı KEMGU işinin ek karşılaştırması.

| İş | KEMGU | Linux | Kat |
|---|---:|---:|---:|
| Boş dosya oluştur, kapat, sil | 12 520 864 | 24 444 | 512,23 |
| 4 KiB tekrar | 298 384 | 752 | 396,79 |
| 1 MiB tekrar | 40 240 320 | 153 376 | 262,36 |
| 16 ad listele | 1 198 632 | 13 122 | 91,35 |
| TCP 32 KiB ve son onay | 4 737 840 | 99 792 | 47,48 |
| 1 MiB ilk | 40 679 200 | 1 948 096 | 20,88 |
| TCP 1 bayt yankı | 280 940 | 27 190 | 10,33 |
| Boru 256 KiB ve son onay | 1 030 448 | 271 888 | 3,79 |
| Süreç geçişi, boru turu / 2 | 7 847 | 2 188 | 3,59 |
| İki boruda 1 bayt yankı | 15 695 | 4 375 | 3,59 |
| Oluştur ve sil, iki dizin fsync ile | 12 520 864 | 6 291 900 | 1,99 |
| ELF başlat, çık, bekle | 1 181 126 | 613 590 | 1,92 |
| Yeni 4 KiB sayfayı oku ve yaz | 4 709 | 2 483 | 1,90 |
| 4 KiB ilk | 364 224 | 263 408 | 1,38 |
| PID al | 50,6 | 109,5 | 0,46 |

İlk istem QEMU başlatmadan PL011 istemine 148,12 ms. Linux'ta mevcut
açılışta `systemctl show -p ActiveEnterTimestampMonotonic getty.target`
16 020 625 µs. Bu hedef konsol hizmetini gösterir. Kullanıcı kabuğunun
ilk istem zamanı kaydedilmediğinden açılışa oran vermedim.

## Deney sınırları

- Konuk QEMU virt, KVM, GICv3, tek vCPU. Linux 7.0.0-1028-nvidia
  konak, /boot/vmlinuz* okunamıyor. vCPU ve konak istemcisi CPU 12'de.
  Konuk CNTVCT, frekans 1 GHz. Linux CLOCK_MONOTONIC_RAW. Paylaşımlı
  konakta kuyruk ve saat frekansı değişiyor. Süreler kabul eşiği değil.
- Boş çağrı yerine her iki yanda gerçek PID çağrısı, 8192 dönüş kontrolü.
  Geçiş tahmini 64 turda iki zorunlu devir ve boru çağrılarını içerir.
  Çocuk başlatma ARM'de küçük statik ELF, Linux'ta posix_spawn ile
  deneyin kendisi ve dinamik yükleyici. Sayfa işinde 128 ilk temas var.
  Linux ilk okuma ve yazmada ayrı hata alabilir.
- Konuk FAT32/virtio-blk, konak ext4. Aynı örüntü, en çok 16 KiB'lık
  okumalar. Önce dokunulmuş hedefe oku, süre dışında her baytı karşılaştır.
  İlk okuma öncesi yalnız deney imajı veya dosyasında fsync ve
  POSIX_FADV_DONTNEED. Bu bir tahliye isteği, donanımın soğukluk garantisi
  yok. Tekrar aynı dosyayı yeniden açar. Normal Linux silmesinde kalıcılık
  beklenmez. Ek satırda her ad değişiminden sonra üst dizin eşitlenir.
- TCP aynı 127.0.0.1 sunucusuna gider. Konuk virtio-net ve QEMU kullanıcı
  ağı geçidini kullanır. Linux doğrudan geri döngüde TCP_NODELAY kullanır.
  İlk yankı hariç, bağlantı kurulumu ve kapama dışarıda. Aktarımda
  4 KiB parçalar ve son bir bayt onay var. İlk hızlar TCP 6,60 / 313,15
  MiB/s, boru 242,61 / 919,50 MiB/s.

## İşi yeniden ölçme

Depo kökünde çalıştır. KVM ölçümü Linux ARM64 ve okunabilir /dev/kvm
ister. CPU numarasını izin verilen işlemci kümesinden seç. Süreye göre
başarı veya başarısızlık kararı verilmez.

```sh
make -j1 -f Makefile -f tests/drivers/mk/186-hizos.mk calistir_hizos186
python3 -Bu -X utf8 tools/kapi/konak.py yalniz:aarch64 tests/qemu tests/drivers/uart tests/drivers/disk tests/drivers/ag tools tools/codex -- tests/hizos186/olc.py --cpu 12 --tekrar 9
```

İlk komut TCG'de Dalga 115 eklentisiyle tek vCPU'nun çevrilen bloklarındaki
komutları simgeye göre toplar. QMP'den d0 sayacını aynı seri kabuk komutu
öncesi ve sonrası okur. Bunlar program yükleme ve kabuğa dönüşü içerir.
KVM tablosu ise yalnız ELF içindeki işi ölçer. İkinci komuta
`--taban build/taban186.img` eklenirse önceden saklanan imajla yeni imaj
her turda yer değiştirir. `--profil` ayrı koşulmalı. İlk KVM örneğinde
CPU, disk, dizin ve ağda sırasıyla 1, 7, 5 ve 7 örnek vardı. Diskte beşi
ael_adim, ağda beşi kbk_bekle içindeydi. Kısa işlerin maliyetini ayırmak
için bu seyrek örneklerin yanında TCG ve QMP sayıları kullanıldı.

## Nedenler ve değişiklikler

1. Oluşturma ve silme için her FAT planı yeniden okunuyor. Kirli BPB,
   değişiklik aşamaları ve temiz BPB sırasındaki kalıcılaştırma baskın.
   Zaman karşılaştırmasında Linux'un varsayılanını ve iki eşitlemeli
   ölçümünü ayrı tuttum. İlk önbellek deneyinde yazma ve flush sayıları değişmedi.
2. Her FD okuması yol, dizin ve zincir sektörlerini yeniden istiyor.
   1 MiB dosya için 64 ayrı 16 KiB çağrı var. Bağlı disk başına 128 adet
   512 bayt yuva ve 3072 bayt etiket ayrıldı. LBA, yazma sayacı ve aygıt
   yapılandırma nesli tutarsa tek sektörü yeni bir diziye kopyalıyoruz.
   Çok sektörlü istek, ham blok ve RAM katmanı bu yolu kullanmıyor.
   Her kuyruk kurulumu ve aygıta giden her yazma, tamamlanmadan önce eski
   kayıtları geçersiz kılıyor. Kısa DMA, kilit, kapasite, bölüm ve izin
   kontrolleri korunuyor. Aygıtın tek yazarı konuk, istekleri BSP sıralıyor.
   Dışarıdan değiştirilen ortak bir diskte veya eşzamanlı birden fazla
   blok kuyruğunda bu varsayım geçerli olmaz.
3. Boru aktarımı her bayt için halka konumunu hesaplıyordu. Şimdi halka
   sonunda iki parçaya bölünüyor. İki adres de hizalıysa tam sekiz baytlık
   gruplar kopyalanıyor. Kuyruk sonu ve hizasız parçalar bayt yolunda.
   İzin denetimi yine tüm istek için ve ilk kopyadan önce yapılıyor.
4. ARM sayfa temizliğinde 4096 bayt için 512 yazma korunup döngü 64
   adıma indi. Kısa kayıtların artığı için eski sözcük döngüsü var.
   128 sayfalık ilk temas işinde her PID yeniden sıfır okur.

## Sayaç kanıtı ve bozma

| TCG veya QMP ölçüsü | Taban | Son | Kabul |
|---|---:|---:|---:|
| ael_sayfa ve ael_ayir komutu | 7 240 325 | 2 297 040 | 1–3 999 999 |
| afd_boru_bayt komutu | 8 423 962 | 3 191 112 | 1–3 999 999 |
| Dört dosya okuması ve kabuk komutu, okuma isteği | 967 | 151 | 1–200 |
| Dizin ve oluştur/sil, okuma isteği | 181 | 59 | 1–80 |
| Aynı işte yazma / flush | 56 / 32 | 40 / 24 | 40 / 24 |

Kapıdaki ek sınır ELF'i iki tarafta da aynı FAT yerleşimiyle kullanıldı.
Konukta her dosyanın içeriği de doğrulanır. Disk komutundaki toplam
TCG sayısı 100 024 062 → 104 339 773 (+%4,31). Kazanç QEMU'ya daha az
istek gönderilmesinde. Okuma süresini veya toplam TCG komutunu tek
başına kabul koşulu yapmadım.

- Değişiklikler öncesi imajla aynı kapı beş ayrı sınırda kırmızı.
  Önceki imajı `kapi.py --imaj build/taban186.img` ile aynı başlatıcıya ver.
- Tek tek geri alma deneyinde yalnız eski boru 8 423 925 komut,
  yalnız eski temizleme 7 240 325 komut, yalnız önbelleksiz okuma
  967 ve 181 istekle reddedildi. FSInfo düzeltmesi öncesindeki
  imaj yalnız 56 yazma ve 32 flush nedeniyle reddedildi.
- Birleşik kaynağın ayrı geçici kopyalarında yazma öncesi nesil artışını
  kaldırmak oluştur/sil işinde 15, hizalı kopyada ikinci baytın düşük
  bitini değiştirmek sınır işinde 46 verdi.
- Son 8 baytın tümü 186 iken sayfa sonundaki temizliği atlayan geçici
  imajda sonraki süreç 41 verdi. İki PID de normalde 16 tam sayfada
  her baytı sıfır görüp 186 yazar. Sekiz farklı hizalamada 4097 baytlık
  istek, kısmi kabul, iki parçalı sarma ve EOF ayrıca sınanır.
- Üç bozuk imaj da derlendi. Kaynak ve nesneler deney diziniyle silindi.
  Üretim dosyası üzerinde geçici bozma yapılmadı.

İkinci deneyde FAT32 yazma planındaki üçüncü aşama ayrılmış sektörü
planın salt okunur girdisiyle 512 bayt boyunca karşılaştırıyor. Sektör
planda bir kez yer alıyorsa ve içeriği aynıysa tekrar yazılmıyor. Ana ve
yedek FSInfo ayrı değerlendiriliyor. Bu yolla yalnız yazılacak sektörü
kalmayan aşamanın flush çağrısı düşüyor. Kirli ve temiz BPB yazımları,
veri yazım sırası, tüm planın ön denetimi ve kurtarma yolunun tamamı
korundu. Kurtarma önceki sektör listesi almıyor.

Bir oluşturma veya silmede iki kirli BPB, bir dizin ve iki temiz BPB
yazımı kaldı. Dört çiftte 40 yazma ve 24 flush. Gerçek küme tahsis
eden dosya için kapı QEMU kapandıktan sonra imajı konaktan açar. İki
FAT kopyasını, iki temiz durum bitini, dosya içeriğini, iki FSInfo boş
küme sayısını ve ipucunun boş bir kümeyi gösterdiğini denetler.
Karşılaştırmayı 488. bayttan önce durduran derlenmiş bozmada ana
FSInfo 126 853 gösterdi, FAT'tan bağımsız sayım 126 852 çıktı.

## Son karşılaştırma ve kalan farklar

15 turda taban ve son imaj sırayla ilk çalıştırıldı. İki imaj için aynı
ELF'ler ve aynı turdaki Linux ölçümü kullanıldı. Sayılar ns/iş medyanı.

| İş | Önce | Sonra | Linux | Son / Linux |
|---|---:|---:|---:|---:|
| Oluştur/sil | 13 168 192 | 11 855 488 | 24 256 | 488,77 |
| Aynı iş, Linux iki fsync | 13 168 192 | 11 855 488 | 7 187 216 | 1,65 |
| 4 KiB tekrar | 307 296 | 235 376 | 768 | 306,48 |
| 1 MiB tekrar | 37 284 064 | 27 155 680 | 137 328 | 197,74 |
| Dizin | 1 377 708 | 721 800 | 12 048 | 59,91 |
| 1 MiB ilk | 56 251 888 | 40 556 368 | 1 751 648 | 23,15 |
| TCP 32 KiB | 5 267 424 | 6 031 600 | 371 840 | 16,22 |
| Boru 256 KiB | 1 018 528 | 572 464 | 276 352 | 2,07 |
| Boru turu | 14 290 | 14 670 | 4 500 | 3,26 |
| Geçiş tahmini | 7 145 | 7 335 | 2 250 | 3,26 |
| Sayfa | 4 871 | 4 685 | 2 848 | 1,64 |
| Süreç | 883 502 | 649 430 | 629 206 | 1,03 |
| 4 KiB ilk | 338 464 | 238 768 | 258 896 | 0,92 |
| PID | 50,6 | 53,1 | 109,2 | 0,49 |
| TCP turu | 767 607 | 319 443 | 931 045 | 0,34 |
| QEMU başlangıcı → istem | 209 489 386 | 214 232 048 | — | — |

Boru aktarımı 245,45 → 436,71 MiB/s, Linux 904,64 MiB/s. TCP
5,93 → 5,18 MiB/s, Linux 84,04 MiB/s. TCP süresi özellikle değişken.
Önceki 15 çiftte Linux yankı medyanı 30 635 ns idi. Son setteki Linux
gecikmesiyle görünen avantajı TCP üstünlüğü olarak yorumlamıyorum.
PID maliyeti her iki sette de daha düşük. İlk 4 KiB sonucunda tahliye
isteğinin ve depolama kuyruğunun etkisi ayrıştırılamadı.

- Sıcak okumada Linux sayfa önbelleğine karşılık KEMGU'da büyük veri
  istekleri aygıta gider. Disk işinde ab_pencereli_oku yaklaşık 40 milyon,
  afd_oku 25,3 milyon komut. Aynı baytlar DMA'dan diziye ve oradan
  kullanıcıya taşınıyor. Sonraki tasarım, değişiklik nesliyle bağlı
  sayfa önbelleği, izin denetiminden sonra toplu kopya ve baskı altında
  sayfa iadesi gerektirir. Bellek ayırıcı entegrasyonun alanında.
- Dizin çözümü yeni çağrıda yeniden yapılır. Bölüm, nesil ve küme
  anahtarlı çözülmüş ad önbelleği, silme ve yeniden bağlamada geçersiz
  kılınmalı. Küçük dosya işinde kalıcılaştırmayı azaltmanın sonraki yolu
  kurtarılabilir işlem günlüğü ile grup onayıdır. Onaydan önce kalıcılık
  sağlanmalı.
- Boru turunda çağrı, uyandırma ve iki adres alanı geçişi sürüyor.
  Hazır okuyucuya doğrudan devir veya sayfa aktarımı, süreç sonlanması
  ve izin değişimiyle birlikte ele alınmalı. Sayfa hatasında temizliğe
  ek olarak çerçeve seçimi, eşleme ve TLB yayını var. Önceden temizlenen
  bir havuz ve salt okunur ELF paylaşımı için ayırıcıda sahiplik,
  referans sayımı ve güvenli geri alma gerekiyor.
- TCP işinde 32 KiB için yığın kopyaları, sağlama hesabı ve tek uçuşlu
  virtio-net bildirimi var. Ayrı ölçümde arm_ag_gonder 669 116 komut,
  ag_be16 625 410 komut kullandı. Sonraki deney birden fazla TX
  tanımlayıcısını birlikte bildirmeli. ACK, sıra, zaman aşımı ve yeniden
  gönderme davranışı korunmalı. Konak geri döngüsüyle sanal NIC'i ayırmak
  için aynı KVM makinesinde okunabilir Linux imajı gerekiyor.
- İsteme kadar QEMU kurulum süresi de sayıldı. Aynı Linux konuğu ve
  ortak seri istem işareti olmadan açılış farkının kaynağı belirlenemez.
