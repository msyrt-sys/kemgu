# Dalga 199 · ARM TCP kuyruğu ve iki yönlü kıyas

**H0 / H1.6 açık.** 4 MiB gönderim 43,518 ms sürdü. Dalga 196
raporundaki 229,049 ms'nin beşte biri olan 45,810 ms sınırı geçildi.
Aynı oturumda yeniden ölçülen taban 77,248 ms olduğundan eşleştirilmiş
kıyasta hızlanma 1,78 kat. İki boyda da yalın konuğa göre 1,5 kat
süre koşulu sağlanmadı.

## 1 · Aynı sanal ağda ölçüm

30 Aralık 2026. `/boot/vmlinuz*` dosyaları yalnız kök kullanıcı
tarafından okunabiliyordu. Görevdeki ikinci yöntem kullanıldı.
**Linux konuğu ölçülmedi.** Karşılaştırma için `tests/ag199/yalin.c`
ARM64'e doğrudan bağlanan, tek bağlantılı, yoklamalı bir TCP gönderici
ve alıcıdır. Kayıpsız yol için yazılmıştır. Zamanlayıcı, sistem çağrısı
ve yeniden iletim maliyeti yoktur. Aynı anda en çok 32 çerçeve yayımlar.
Uygulama verisini doğrudan DMA tamponunda üretir veya orada doğrular.

QEMU virt, KVM, bir vCPU, CPU 12, modern virtio-net ve virtio-blk,
kullanıcı ağı, geçici diskler yalnız `build/` altında. Her turda aynı
yöndeki üç konuğa da aynı sunucu kodu hizmet verdi. Yalın konukta boş
disk ve QMP ile başlatma, KEMGU'da kullanıcı ELF'li disk ve kabuk var.
Konuk sanal geçidi 10.0.2.2 üzerinden yalnız 127.0.0.1'deki geçici
porta bağlanır. Her yönde 11 tur, sıra her tur ters çevrildi. Tabloda
CNTVCT farkının CNTFRQ ile bölünmesinden gelen medyanlar var. Birim ms.

| Yön ve boy | Yalın | 196 tabanı | 199 | 199 / yalın | Taban / 199 |
|---|---:|---:|---:|---:|---:|
| Gönderim 32 KiB | 0,238368 | 0,664944 | 0,370176 | 1,55 | 1,80 |
| Gönderim 4 MiB | 16,422368 | 77,248464 | 43,518336 | 2,65 | 1,78 |
| Alış 32 KiB | 0,229808 | 0,442112 | 0,366208 | 1,59 | 1,21 |
| Alış 4 MiB | 5,573776 | 53,692000 | 27,187408 | 4,88 | 1,97 |

Açılış, bağlantı ve 17 tek baytlık yankı sürenin dışında. Aynı bağda
önce 32 KiB, ardından 4 MiB. Gönderimde 196 sunucusu bütün baytları
karşılaştırır ve 255 döner. Süre bu uygulama yanıtını içerir. Alışta
istemci 42 gönderir, her baytı `(i + i // 239) & 255` ile karşılaştırır
ve süreyi okuduktan sonra 255 gönderir. Alış süresinde doğrulama
maliyeti vardır. Paylaşımlı makinede ana QEMU iş parçacığı ve sunucu
serbestçe zamanlanır. Tek bir duvar saati örneği kabul ölçüsü değildir.

## 2 · Değişiklikten önce 4 MiB zaman çizgisi

`iz199.py` tabanın birleşik kaynağı ve TCP modülünden geçici bir
çekirdek üretir. İlk büyük yazıdan uygulama yanıtına kadar konuk
sayacı, QMP ile durdurulmuş imajdan alınır. Üç koşumda da 1024
grup bildirimi kaydedildi. Gönderilecek veri varken çıkış vermeyen
pompa örneklerinde pencere ve cwnd sınırına takılma sayıları sıfırdı.
Örnekleme, bu koşullarda geçen sürenin tam sıfır olduğunu kanıtlamaz.

| Konukta ms | 1 | 2 | 3 |
|---|---:|---:|---:|
| Toplam | 177,924 | 337,856 | 196,238 |
| İlk engellenen yazıdan iade gözlemine | 104,257 | 289,854 | 126,592 |
| WFI, diğer satırlarla örtüşebilir | 60,518 | 227,857 | 69,365 |
| Eşzamanlı gönderim bekleyişi | 3,556 | 0,939 | 0,023 |
| Toplu bildirim MMIO süresi | 14,010 | 17,532 | 24,614 |

Ortadaki toplam süreye sahip üçüncü koşumda iade beklemesi %64,5.
İade, eşzamanlı gönderim ve MMIO sürelerini çıkarınca 45,010 ms kalır.
Bu artık süre konuk işlemiyle birlikte kesmeleri ve konak gecikmesini
de kapsar. WFI ikinci kez çıkarılmadı. Sunucudaki sayaç penceresi ilk
uygulama onayından büyük işin son veri baytına kadar 197,778 ms idi.
Bu aralıkta sunucu iş parçacığı 28,823 ms CPU kullandı. QEMU ana iş
parçacığı 81,554 ms, vCPU 75,389 ms kullandı. Kaynaklar sırasıyla
`thread_time_ns` ve QEMU iş parçacıklarının `schedstat` sayaçları.
Bu süreler eşzamanlıdır. Saf konuk CPU süresi ve KVM çıkışlarının
ayrı maliyetleri ölçülmedi.

## 3 · Kuyruk, sahiplik ve geçiş

- ARM ELF istemcisi komşu çözümünden sonra VirtIO TX QueueNumMax
  değerini okur. Desteklenen boy 256–32768 ve ikinin kuvvetidir.
  QEMU 1024 sundu. Zincir başına dört tanımlayıcı ayrılır. Bu imajda
  256 bağımsız zincir aynı anda aygıtta kalabilir. Küçük kuyrukta
  veya yetersiz bellekte eski taşıyıcı korunur.
- Her zincirin başlığı, sahibi ve gerektiğinde denetim paketi ayrıdır.
  Kullanıcı sayfaları aygıta açılmaz. Ağ alanı tek üreticili BSP'de
  bir kez `tekkez` ile devralınır. Alan çekirdek ömrü boyunca ayrıdır.
  Eski ve yeni taşıyıcı aynı anda aygıtı kullanmaz.
- ACK halka başını ilerletse de ilk uçuş anındaki doluluk ve sonraki
  yazılar son iadeye kadar ayrılmış sayılır. Sadece bu aralığın dışında
  kalan boşluğa yazılır. Bağ başına sayaç son iadede sıfırlanır.
  Aralıkları tek tek serbest bırakmamak bazı yazıları geciktirebilir.
  RST, kapanış, zaman aşımı ve sıfırlama isteği sahipliği kaldırmaz.
  Yabancı iade veya onaysız sıfırlama kuyruğu durdurur. İade gelmezse
  bellek yeniden kullanılmaz.
- Nagle açıkken ardışık tam yazılar 16 KiB'ye kadar birikir. Bekleyen
  gönderim için bir sonraki tur programlanır. Okuma, bekleme, kapama,
  acil ACK ve yeniden iletim gönderimi öne alır. Yedi çiftlik ayrı
  deneyde 32 KiB grup 48,284 ms, 16 KiB grup 42,970 ms verdi.
- Kabuğa dönüşte uçuşun ve ödünç tamponların bitmesi, ardından
  sıfırlama onayı gerekir. Arka planda açık soket varken boş kabuk
  turu aygıtı sıfırlamaz. Ad çözümü ve ping için taşıyıcı geçişi
  gerekirse meşgul durumda çağrı tekrar denenebilir.

## 4 · Segment ve sağlama yardımı

HOST_TSO4 ile CSUM, GUEST_TSO4 ile GUEST_CSUM birlikte seçilir.
Büyük yeni veride tıkanıklık penceresi, eş penceresi, başlıklar ve
IPv4 boyu korunur. Seçeneksiz üst sınır 65495 bayttır. Kayıpta bir
MSS yeniden iletilir. Alışta GSO türü, boy, kesit boyu, IPv4 parçaları
ve kısmi sağlama konumu doğrulanır. RX partisini boşaltırken kesme
bastırılır, yeniden açınca used indeksi tekrar okunur.

Buradaki QEMU kullanıcı ağı alt sözcüğü `0x30bf8024`. Yardım bitleri
sunulmadı, seçilen değer 65568 oldu. **TSO ve büyük RX modeli geçti,
canlı QEMU deneyi yazılım yolunu ölçtü.** Yazılım yolunda aynı TCP
durumu ve sarmış 4096 bayt için üç zincirin başlıkları, yük adresleri,
boyları ve içerikleri 196 ile karşılaştırıldı. Gruplandırma değişince
ayrı yazıların kesit sınırları değişebilir.

## 5 · Alış

Sıralı yükü taşıyan RX tanımlayıcısı sokette son bayt okununcaya kadar
tutulur. Kısmi okumada yalnız kalan adres ve uzunluk ilerler. Hedef
aralığı doğrulandıktan sonra DMA'dan kullanıcıya tek kopya yapılır.
Kapanışta bekleyenler iade edilir. Normalinde 256 tampon, büyük
çerçeve pazarlığında 16 büyük tampon kullanılır. En çok yarısı ödünç
verilir. Sıra dışı veya örtüşen veri, kabul bekleyen bağlantı ve
ödünç sınırında klasik halka yolu ek kopya yapabilir. Tek kopya
sonucu ölçülen sıralı akış içindir.

## 6 · E1000 ve I219

x86 TCP yolu zaten `ag_tx_toplu` ve `ag_tx_yayim` kullanıyor.
Üretim yazmaçları değişmedi. Model gerçek gönderim gövdesini alır,
DD, DMA bariyeri ve TDT (0x3818) sırasını iki aygıtta da sınar.
31, 1 ve 3 paketlik yayınlar, boş yer, tekrar yayın ve sarma denetlendi.
E1000 ve E1000e QEMU ile, I219 yalnız modelle sınandı.

## 7 · Sayım, doğruluk ve yeniden üretim

Bağımsız `calistir_ag199` derleme ve 196 önkoşulu dahil 55,531 sn.
TCG süreleri kıyas için kullanılmaz. PCAP veri kesitleri yankı ve
kontrol paketlerini içermez. QMP sayaçları ise 17 yankı, açılış ve
kapanış dahil tüm oturumu, uzun koşumda önceki kısa işi de kapsar.
QMP, ELF simgelerinin bulunduğu fiziksel aralığı tek duruşta okur.

| İş | Ağ komutu | Tüm komutlar | PCAP veri | TX zinciri | TX bildirimi |
|---|---:|---:|---:|---:|---:|
| TX 32 KiB | 284570 | 571855 | 24 | 62 | 40 |
| TX 4 MiB | 34600845 | 45726128 | 3071 | 3136 | 299 |
| RX 32 KiB | — | 1211783 | — | 41 | 41 |
| RX 4 MiB | — | 157490655 | — | 504 | 502 |

TX'te 196'nın ağ simgesi kümesi ve sunucu ölçüm aralığı korundu.
Yanıt gönderilmeden önceki sayaç ile son veri baytındaki sayaç
arasındaki fark alınır. RX'te sunucu 42'yi aldıktan sonra başlar
ve 255'i aldığında biter. İlk pencere önceki yanıtın alınmasını,
ikinci pencere kullanıcı doğrulamasını da içerir. RX geri verme
bildirimi NO_NOTIFY nedeniyle sıfırdı. Uzun alışta 4 227 089 bayt
tek kopya, sıfır bekleyen RX ve sıfır kuyruk arızası görüldü.
İki bağımsız sokette 81 920'şer baytın tamamı karşılaştırıldı.
Ters sıradaki iki yanıt doğru sokete ulaştı.

| Kapı sınırı | 32 KiB | 4 MiB |
|---|---:|---:|
| TX ağ komutu | 1–600000 | 1–50000000 |
| Veri kesiti | 23–25 | 2873–3200 |
| TX işinde tüm zincirler | ≤72 | ≤3300 |
| TX işinde TX bildirimi | 1–48 | 1–600 |
| RX işinde tüm komutlar | 1–2500000 | 1–230000000 |
| RX işinde TX zinciri ve bildirim | 1–72 | 1–3200 |

Sıfır ve sınır dışı sayaçlarla olumsuz denetimler var. Bozmalar
yalnız geçici kopyada derlenir. Derleme hatası veya başka bir çıkış
kodu başarılı bozma sayılmaz. 196'nın 16 bozmasına ek olarak 5 TSO,
8 ömür ve eşdeğerlik, 3 ödünç, 6 kuyruk, 5 Intel bozması var. İki
bağda 64 zincir, 16 bit indeks sarması, doluluk, ters iade, erken ACK,
yabancı kimlik, sıfırlama engeli, sarmış yük yoldayken RTO ve RST,
kısmi okuma, kapatma ve fazladan kopya sınanır.

### Çalıştırma

Taban için üretim değişikliklerinden önce `codex/dalga196` derlemesinin
`kem_os.img`, `kem_os.elf`, `kem_os_comb.kem` ve `drivers/ag/tcp.kem`
dosyaları kendi adlarıyla `build/ilk199/` altında saklandı.
İz ölçümü bu arşive, kapı yalnız güncel kaynaklara ihtiyaç duyar.
KVM örneklerinde CPU 12 süreç izin kümesinde olmalıdır.

```bash
make -j1 -f Makefile -f tests/drivers/mk/199-ag.mk calistir_ag199
olc199() {
  python3 -Bu -X utf8 tools/kapi/konak.py yalniz:aarch64 \
    tests/qemu tests/drivers/uart tests/drivers/disk tests/drivers/ag \
    tools tools/codex tests/hizos186 tests/ag196 -- "$@"
}
olc199 tests/ag199/iz199.py
olc199 tests/ag199/kiyas.py --tekrar 11 --cpu 12 build/ilk199/kem_os.img build/kem_os.img
olc199 tests/ag199/kiyas.py --ters --tekrar 11 --cpu 12 build/ilk199/kem_os.img build/kem_os.img
```

### Kapsam dışı bulgu

**C199-001** · Üretim dosyaları değişmeden önce de
`make -j1 test_secili TABAN=codex/dalga196` içinde
`calistir_kesirli132_qemu` başarısız oldu. `tests/qemu/uygulama132.py`
tarafından oluşturulan kullanıcı ELF'inde `kdl_metin_tam_gecerli`
dış sembolü kaldı. `tests/qemu/surec_elf.py` kullanıcı imajını reddetti.
Kök neden derleyici ya da bağlama aşaması olarak ayrıştırılmadı.
Derleyici ve kullanıcı çalışma zamanı değiştirilmedi.
