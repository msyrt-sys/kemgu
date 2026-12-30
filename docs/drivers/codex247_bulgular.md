# Dalga 247 — 4 KiB disk istekleri ve virtio-blk

- Bekleme dışındaki 4 KiB okuma komutları NVMe'de %17,12, AHCI'de %15,61 ve USB'de %17,90 azaldı.
- İlk milisaniyede NVMe fazı, AHCI komut yuvasını yokluyor. Hata denetimleri tamamlanmadan veri teslim edilmiyor.
- Virtio-blk çift okuma 12 bildirimi 6'ya indirdi. Yazma ve FLUSH tekil kaldı.
- Boş önbellekten FAT32 küçük dosya okuma ortancası %4,17, kök dizin listeleme ortancası %6,35 düştü.
- 100.000 model isteğinde 9.085, ayrıca 100.000 QEMU virtio isteğinde 9.040 FLUSH aynı sırada kaldı. Veri ve son disk imajları eşleşti.

## 1. Dört evrede 4 KiB

Taban `3bddef794`, yeni sürücü ve ölçüm kodu `371399e04`. Her sütun beş ayrı x86_64 QEMU TCG açılışının ortancasıdır. O okuma, Y yazma. Sayılar bir vCPU'da yürütülen konuk komutlarıdır. Son iki sayaç yazmaç okuması ve bekleme turudur. Yüzde, bekleme dışındaki toplamın azalışıdır.

| Aygıt | Hazırlık | Zil | Bekleme | Tamamlama | Bekleme dışı | MMIO okuma | Tur | Azalış |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| NVMe O | 1.651 → 1.651 | 113 → 113 | 46.444 → 14.313 | 6.451 → 5.045 | 8.215 → 6.809 | 2 → 1 | 6 → 4 | %17,12 |
| NVMe Y | 4.953 → 4.953 | 113 → 113 | 40.970 → 29.380 | 1.043 → 1.043 | 6.109 → 6.109 | 2 → 1 | 6 → 5 | %0,00 |
| AHCI O | 2.966 → 2.966 | 113 → 113 | 1.530 → 1.319 | 5.940 → 4.532 | 9.019 → 7.611 | 8 → 7 | 1 → 1 | %15,61 |
| AHCI Y | 6.261 → 6.261 | 113 → 113 | 21.587 → 11.010 | 540 → 540 | 6.914 → 6.914 | 16 → 10 | 5 → 4 | %0,00 |
| USB O | 6.010 → 4.931 | 336 → 336 | 5.758 → 5.802 | 6.718 → 5.459 | 13.064 → 10.726 | 0 → 0 | 1 → 1 | %17,90 |
| USB Y | 9.248 → 8.296 | 336 → 336 | 27.893 → 24.824 | 1.386 → 1.391 | 10.970 → 10.023 | 0 → 0 | 5 → 5 | %8,63 |
| virtio O | 89 → 89 | 13 → 13 | 9.010 → 9.682 | 5.064 → 5.064 | 5.166 → 5.166 | 0 → 0 | 562 → 604 | %0,00 |
| virtio Y | 4.631 → 4.631 | 13 → 13 | 16.498 → 16.866 | 31 → 31 | 4.675 → 4.675 | 0 → 0 | 1.030 → 1.053 | %0,00 |

[80 ham ölçüm](codex247_olcum.tsv) içinde her satırın ham sayısı dört evrenin toplamıdır. Karşılaştırmada her satırdan kendi beklemesini çıkardım. Paylaşılan konakta bekleme turları değişiyor. Bu sayılardan gecikme veya saniyede istek kazancı çıkarmıyorum. %3 altındaki değişiklikleri kazanç saymadım.

- Dalga 207'nin TCG sayacı yalnız ayrı tutulan saat ayracında pencere açıp kapatır. Her pencerede beş ayraç komutu var. Ayracın ve dalların maliyeti toplamda kalır. Dalga 238 tek pencereli olduğu için sayılar o raporla doğrudan karşılaştırılamaz.
- Hazırlık isteği oluşturmadan başlar. NVMe ve AHCI'de zil, SQ kuyruğu veya PxCI yazımının yürütülmesidir. Bekleme, NVMe'de ikinci CQ okumasından, AHCI'de PRDBC okumasından hemen önce biter. Tamamlama doğrulamayı ve veri teslimini içerir.
- USB'de komut (CBW), veri ve durum (CSW) için üçer ayrı aktarım vardır. Her birinde olay çözümü beklemeye, ERDP güncellemesi tamamlamaya dahildir. Aynı evreye ait üç pencere toplanır. Üç zil ve üç ERDP yazımı sayılır.
- Virtio satırları her iki sürümde Dalga 238'in tekil yoludur. Zil, avail girdisi ve indeksinin yayımlanmasını ve bildirimi kapsar. Bekleme turu `pause` çağrısıdır. Bu yolda süreli uyku yoktur. Yeni yolun doğrudan kıyası aşağıdadır.
- Okuma verisi konukta tüm baytlarıyla, yazma ve kalan alanlar konak tarafında tam imajla karşılaştırılır. FLUSH iki aktarım penceresinin dışındadır.

## 2. Yazmaç yoklaması ve veri teslimi

NVMe G/Ç kuyruğunda ilk milisaniye içinde CQ fazını DMA'dan okuyoruz. Faz gelince CFS denetleniyor ve CQ tekrar okunuyor. Kısa beklemeli istekte iki CSTS okuması bire iner. Hemen biten istekte önce de tek okuma vardı. Yönetim kuyruğunun ilk denetimi korunur.

AHCI veri komutunda önce PxCI okunur. Yuva boşalınca TFES ve TFD denetlenir. Yuva bir tur dolu kalırsa toplam yazmaç okuması 8 → 7, dört tur dolu kalırsa 14 → 10 olur. Uzun bekleme ve kurtarma yolu korunur. Kısa yolda takılan aygıtın hata bildirimi ilk milisaniye sınırına kadar gecikebilir. Deneyde 0–7 bekleme, CFS ve TFES sınandı.

Tek parçalı okumalarda boyu doğrulanmış bağımsız DMA görüntüsü doğrudan sonuç olur. USB'de bu teslim başarılı CSW sonrasındadır. Birden fazla parça hâlâ birleştirilir. Özel bir yürütücü kullanılırsa `BellekOku` için mevcut yürütücüler gibi bağımsız bir dizi döndürmesi gerekir.

## 3. Virtio-blk halkası

`drivers/virtio/blk_toplu.kem.in` platformun blok DMA tabanını alır. `halka.py` bunu x86 microvm'de çalışma zamanı ve G/Ç yürütücüsü ile aynı birime koyar. `vt_kur` mevcut modern sekiz girdili kuyruğu kurar. Kurulumdan sonraki tek sahibi, sıfırlamaya kadar aynı `VtKuyruk` üzerinden okur, yazar ve boşaltır. Sistem genelindeki çağrılar eski yolu kullanmaya devam ediyor. Kapsam dışındaki çalışma zamanı değişmedi.

İki bağımsız okuma en çok 16 KiB veri alanını paylaşır. Başlar 0 ve 3, durum baytları 232 ve 233, başlıklar 240 ve 256, veri başlangıcı 272'dir. İki zincir tek indeks güncellemesiyle sırasıyla yayımlanır. EVENT_IDX kapalıyken bellek bariyerinden sonra kullanılan halkanın NO_NOTIFY biti denetlenir. Ters tamamlanma kabul edilir. Geçersiz veya yinelenen baş, kısa sonuç, hatalı durum ve zaman aşımı kuyruğu kilitler. Yazma ve FLUSH sınırları aşılmaz. Yazma koruması ve yazım sayacı mevcut tekil zincirdedir. Bir hata veya zaman aşımında kilitlenen durumu yeniden kullanmak için kuyruk sıfırlanmalıdır.

- QEMU izinde altı çift 4 KiB okumada 12 → 6 bildirim, her iki yolda 12 okuma, bir yazma ve bir FLUSH var. Bu azalma çift yayımlamadan geliyor. NO_NOTIFY dalı sentetik bayrakla sınandı.
- Aynı kaynak dizisinden 4 KiB yazmada ara kopya kalktı. Gönderme ve bekleme simgeleri çıkarıldığında 4.587 → 3.229 komut (%29,61). İki yazma ayrı LBA'lara yapıldı ve tam imaj doğrulandı.
- Yuva 7 → 0 ve 16 bit sayaç sarımı, ters tamamlanma, hata durumları ve dolu kuyruk canlı halkanın dışında sınandı. Gerçek donanımda ölçüm yapılmadı.

## 4. FAT32 uçtan uca

Her işleme NVMe'de sektör 0 ve BPB ile, boş FAT önbelleğinden başlandı. Bağımsız imajda `/belgeler/not.txt` içeriği satır sonuyla 24 bayt, kök dizini üç girdi. `merhıba.txt` adındaki U+0131, UTF-16LE üst baytının korunmasını gerektirir. Geçerli bir uzun ad kaydının iki baytı arada sayıya dönüştürülmeden taşınır. Dizin kaydı, sıra, sağlama ve kod çözme denetimleri korunur.

| İşlem | Komut ortancası | Bekleme turu | MMIO okuma | Eşit turdaki tüm karşılaştırmalar |
|---|---:|---:|---:|---|
| Dosya | 107.119 → 102.648 | 26 → 28 | 10 → 5 | 28 turda 108.583 → 102.648, 30 turda 110.047 → 104.122 |
| Liste | 47.196 → 44.199 | 15 → 16 | 6 → 3 | 15 turda 47.196 → 43.462, 18 turda 49.392 → 45.673 |

Aynı tur sayılarını eşleyince okuma maliyeti %5,38–5,47, listeleme maliyeti %7,53–7,91 azalıyor. Bu karşılaştırmalar NVMe ve FAT32 değişikliklerini birlikte içeriyor.

[20 FAT32 ölçümü](codex247_fat.tsv) yalnız `bm_gc_olay_bekle` içindeki komutları çıkarır. Yoklama durum makinesi tur başına iş yapmaya devam eder. Dosya için beş, liste için üç sektör okunuyor. Sırasıyla 10 ve 6 yazmaç yazımı var. İmaj değişmez.

## 5. Veri, sıra ve kalıcılık

| Yol | İstek | FLUSH | Karşılaştırma |
|---|---:|---:|---|
| NVMe | 40.000 | 3.594 | SQ, DMA, sonuç, imaj |
| AHCI | 30.000 | 2.729 | FIS, DMA, sonuç, imaj |
| USB | 30.000 | 2.762 | CBW, DMA, sonuç, imaj |
| virtio-blk | 100.000 | 9.040 | Tekil ve toplu QEMU izi, konuk okuması ve imaj |

İlk üç satır Dalga 238 modellerinde 100 tohum × 1.000 istek. Çoğu 1–4 sektör, her 251. konum 129 sektör boyunu seçer. `iz.py --taban` eski ve yeni izleri bayt bayt, ayrıca bağımsız sektör modeli ve kayıtlı özetlerle karşılaştırır. Kısa kapı Git geçmişi gerektirmeden modeli ve özetleri denetler.

Virtio için 10 tohum × 10.000 tek sektör isteği iki kipte toplam 20 açılışta koştu. Kontrol sektörü tohum ve kipi taşır, iki imajın veri alanı aynıdır. QEMU'nun okuma ve yazma istek kimlikleri tamamlanmalarla eşlenir. Bekleyen veri isteği yokken başlıksız başarılı tamamlanma FLUSH olarak doğrulanır. Beklenen sırada silinen veya taşınan FLUSH ve kesik disk reddedilir. Bu deney emülatörün bildirdiği tamamlanmayı sınar. Fiziksel ortama ilişkin bir kalıcılık ölçümü yoktur.

## 6. Kapı ve ek turlar

`calistir_aygit247` depolama şemsiyesine `calistir_usb_yuk` üzerinden bağlı. 60 saniye sınırı içinde 14,31 saniyede geçti. Sekiz QEMU açılışında dört aygıt, halka, iki virtio kipi ve FAT32 çalışır. Kapı, 100.000 model isteği ile iki kipte aynı 1.000 virtio isteğini karşılaştırdı. 103 bozma reddedildi. NVMe ilk yazmaç okuması geri konunca kapının kendisi de kırmızıya döndü.

`bozuk_surucu.py` derlenmiş sürücü bozmalarını ayrı çalıştırır. Bir bozma yalnız konuktan beklenen seri hata gelirse kabul edilir. Derleme hatası veya zaman aşımı yeterli sayılmaz. Eski `calistir_aygit238` kapısı 9,13 saniyede 168 bozmayı reddetti. Altı qtest deneyi geçti.

Bekleme dışında en pahalı üç satır USB okuma, USB yazma ve AHCI okumaydı. İkinci turda tek parçanın devri ve USB'de gereksiz dizi ayırmalarının kaldırılmasıyla sırasıyla 13.064 → 11.232, 10.970 → 10.527 ve 9.019 → 7.611 komut ölçüldü. Aynı devir NVMe okumaya da uygulandı. Üçüncü turda SCSI komutunu doğrudan CBW içine yazmak USB'yi 10.726 ve 10.023 komuta indirdi. CBW kopya döngüsünde 17 komutluk denemeyi ve AHCI FIS'teki 7.611 → 7.595 denemesini geri aldım.

Derleyici kusuru saptanmadı. Sonraki araştırma için tekil virtio yolunun sistemdeki çağıranlarını ve gerçek aygıt gecikmesini ayrı değerlendirmek gerekir. [İlerleme ve kapı kayıtları](../../otomasyon/chatgpt/codex247_ilerleme.md).

### Yeniden çalıştırma

Depo kökünde derleme önkoşulları hazırken komutları sırayla çalıştırın. İmajlar `build/` altında geçicidir.

```sh
export KEMGU_208_IS=1
~/sinirli.sh make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_aygit247 calistir_aygit238
for secim in --taban ""; do
    ~/sinirli.sh python3 -B tests/aygit247/evre.py -n 5 $secim
    ~/sinirli.sh python3 -B tests/aygit247/dosya.py $secim
done
~/sinirli.sh python3 -B tests/aygit247/iz.py --taban
~/sinirli.sh python3 -B tests/aygit247/rastgele.py --uzun
~/sinirli.sh python3 -B tests/aygit247/bozuk_surucu.py
```
