# Dalga 93 · Bulgular

## A · Ölçüm anı

İlk denemede Ayarlar sonrası net çekirdek ölçüleri 7.761.136 ve
7.695.504 bayttı. Fark 65.632 bayt. Bir 64 KiB bölge bloğu (65.584)
ve bölge başlığının (48) toplamına eşit. Kullanıcı sürecinin olay
beklemesi, kabuğun `sistem durum` komutundan çıkmasını garanti etmiyor.
`omur86.olc` artık tek QMP durağında hem kullanıcı beklemesini hem
çekirdekte HLT'yi arıyor. Sonuca göre tekrar yok. Altı uygulamanın
1 ve 4 numaralı kapanışlarında net değer 7.695.504 oldu. Serbest
liste ve küresel bölge eşitliği denetimleri korunuyor.

`kd_dayanim_yokla` kullanıcıya ayrılan sabit sanal aralığı yazıyor.
QEMU'da `masa_dayanim.canli` masaüstü ELF'inin kem_bump ve kem_bos
değerlerinden canlı baytları ölçüyor. Geçici `kabuk_tur_bolge`
bloklarının toplamı `tur_blok`. Aynı duraktaki canlı `cekirdek_qmp`
değerinden bu alanı çıkarınca `cekirdek_net` kalıyor. Ayrı anda alınan
ham seri `cekirdek_heap` da kayıtta ve kararda korunuyor.

## Kararı yineleme

`python3 -B tools/yuk/egilim93.py DOSYA --dakika 480` her dakikanın
sürekliliğini doğrular. İlk 60 örnek yalnız ısınma. Kalan örneklerde
geçen gerçek dakikaya karşı doğrusal eğim ve Dalga 87'nin Newey–West
standart hatasının dört katıyla yaklaşık güven aralığı kullanılır.
Çerçevede azalma, diğerlerinde artış yönünde aralık sıfırı dışlarsa
KIRMIZI (1). Üst sınır dakikada 64 bayt, 64 dakikada bir sayfa veya
saatte bir tanıtıcı artışını dışlamıyorsa ÖLÇÜM YETERSİZ (2).
Kullanıcı ölçümü yoksa da bu karar verilir. Diğer sonuç BÜYÜME
GÖRÜLMEDİ (0). Eksik veya kesintili kayıt reddedilir.

## Seri konsolda iki günlük komut

Hazırlık ve konuk komutları için [Dalga 87](codex87_kabul.md).
1024×768 masaüstü açıkken operatör tek seri konsolu sırasıyla iki kez
24 saat kullanabilir. Aynı dizini yalnız aynı deneye ayırın.

```sh
python3 -B tools/kosucu/seri93.py --seri "${SERI:?}" \
  --ssh "${SSH_KOMUTU:?}" --indir "${HTTPS_KOMUTU:?}" \
  --dizin build/seri93 --dakika 1440
```

İlk aşamada her dakika on adımlı seri masaüstü turu, ikincide ayrıca
SSH, HTTPS ve RAM dosyası sınanır. Seri tanıklar `H6`, `MASA KAYIT ACIK`,
`MASA KUYRUK`, `MASA ISLENDI`, adım başına dört `EKRAN OZET`,
`MASA KAYIT KAPALI`, `DAYANIM t=`, `SAYFA` ve `KAYNAK`. Hizmette
`DALGA41 SSH OK`, `indir tamam 17` ve iki sıfır çıkış aranır.
Kesilirse başlangıç ekranını geri getirip aynı komutu verin. Tamamlanan
aşama yeniden doğrulanır. Kısmi dosya saklanır, kesintisiz süre için
yarım aşama baştan alınır. Seri kipte QMP ve canlı kullanıcı sayacı
yoktur. Bu nedenle tam H4 kanıtı vermez. Fiziksel deneme yapılmadı.

## A · Gerçek kayıtlar

İlk saatten sonraki 420 nokta. Her hücre dakikadaki eğimi ve yaklaşık
güven aralığını gösterir. Kayıtlar [hizmet](codex93_hizmet.jsonl) ve
[ilk masaüstü](codex93_masa_ilk.jsonl).

| Kaynak | Hizmet | İlk masaüstü |
|---|---:|---:|
| Ham çekirdek, bayt | 0,372 [−143,931, 144,675] | −109,126 [−354,332, 136,080] |
| Net çekirdek, bayt | 0 [0, 0] | 0 [0, 0] |
| Kullanıcı, bayt | 0 [0, 0] | 0 [0, 0] |
| Boş çerçeve | 0 [0, 0] | 0 [0, 0] |
| FD | 0 [0, 0] | 0 [0, 0] |
| Soket | 0 [0, 0] | 0 [0, 0] |
| TCP yuvası | 0 [0, 0] | 0 [0, 0] |

Ham sayaçlar için ÖLÇÜM YETERSİZ, diğerleri için BÜYÜME GÖRÜLMEDİ.
İki dosyada da genel karar rc 2. Net çekirdek 1.697.184 ve 7.695.504,
kullanıcı 1.689.232 ve 1.820.608 bayt. Boş çerçeve 106.948 ve 90.547.
Hizmetin eski Dalga 87 kararı yeşil. İlk masaüstü denetimi sekiz saat
sonunda kabuğa döndükten sonra echo örneklerinde durdu. Net hesabı
kullanıcı süreci yokken de HLT anında yapmak bu evreyi eşitledi.

## B · Açılış

`make -j1 acilis93` ile aynı ELF ve EFI, yalnız TANI.AC farklı.
Çiftlerin tek sayılılarında önce kapalı, çift sayılılarında önce açık.
Her denemede temiz bir bölüm kullanılır. Bağımsız FAT okuyucusu
DONANIM.TXT ile GUNLUK.TXT'nin hem varlığını hem yokluğunu denetler.
Dalga 46 kararında her çiftin EFI devri sonrası farkı, kapalı devir
süresi ile ortak OVMF medyanının toplamına bölünür. Sonuç bu yüzdelerin
medyanıdır. Ham çiftler de yazılır. Hedef iki ölçüde de en çok %5.

FLUSH en büyük kalemdi. Aşamalar arasında her sürücünün öncesinde
dosyanın kendi günlük işlemi ve AÇIK başlığının FLUSH'ı tamamlanır.
Yalnız açılışın günlük destekli ESP'sinde 11–13 ile donanım raporu
arasında iki BPB ve günlük durumunu temizleyip yeniden kirletme yok.
14'te temiz kapatma yapılır. Yarım işlemden sonra kesik işareti
kurtarmaya kadar korunur. Tanı dışındaki yazma sırası değişmedi.

USB depolama durum makinesi `drivers/usb/depo.kem` içinde olay halkası
için önce 125 µs, sonra 1 ms yoklama ister. x86 yürütücüsü bu sürede
döngü biti değişirse halkayı yeniden okur. Bu ipucu TRB'yi tüketmez.
İki okuma, aktarım ve SCSI sonuç denetimleri ile zaman aşımı korunur.
`bd_baglanti_bekle` içinde USB 2.0 bağlantı kararlılığının 100 ms
süresi (USB 2.0 §9.1.2, aygıt numaralandırma), `bd_portlari_uyandir` içindeki USB2 U3
uyandırması (xHCI §4.15.2.2, 20 ms ve 10 ms toparlanma) ve hub güç
gecikmesi (`bPwrOn2PwrGood`) aynen kalır. OVMF'in EFI öncesi
beklemesi konuk kaynaklarından değiştirilemez.

Tanı yazısından sonra tüm temiz önbelleği düşürmek FAT ve dizin
sektörlerini her aşamada yeniden okutuyordu. Doğrudan yazma başarılıysa
önbellekteki temiz kopyaları yerinde yeniliyoruz. Hata durumunda temiz
kopyalar geçersiz sayılır. Açılışta sonraki aşama için son tamamlanmış
günlük bellekte kalır, kullanıcı girdisi başlamadan bırakılır.

[Ham çiftler ve kalemler](codex93_acilis.md) aynı kapasite sınıfında
ilk ve son çekirdeklerin yirmişer çiftini içerir. TCG altında maliyet
%6,865 → %4,306. Günlük etkisi %0,858 → %0,550. FLUSH 83,824 → 48,558 ms,
içindeki bekleme 61,936 → 32,401 ms. Tek başına olay yoklamasıyla önceki
serbest yerleşimli deneme %7,025'ti. Karşılaştırmada her iki sürüm için
`acilis_suresi.olcum_yerlesimi` etkin.

### Masaüstü imajı, soğuk açılış

Her sütun kendi soğuk açılışından tek örnek, ms. Konak saatinde
QEMU başlangıcından beri geçen süre ve son çekirdekte evrenin süresi.

| Dönüm noktası | İlk | Son | Son evre |
|---|---:|---:|---:|
| EFI giriş | 3508,93 | 3654,97 | 3654,97 |
| EFI devir | 3698,48 | 3781,20 | 126,23 |
| KABUK_HAZIR | 4173,35 | 4294,99 | 513,78 |
| MASAUSTU HAZIR | 4939,79 | 5023,48 | 728,49 |

Son çekirdekte devir ile kabuk istemi arası konuk TSC farkları sırasıyla
bellek 27,43, ACPI 82,77, PCI 36,00, USB 166,42, diskler 95,81, kabuk
5,98, ses ve rapor 82,68, son kayıt 1,28 ms. Konak seri gözlemi ve
konuk TSC farklı saatler. Masaüstü ELF yüklemesi USB olayını beklerken
aynı erken yoklamayı kullanır. İlk sunuma kadar zorunlu olmayan ayrı
bir uyku bulunmadı. Bu iki örnek toplam soğuk açılışta iyileşme göstermiyor.

## C93-001 · Konuk kemgu.elf bağlantısı

Taban 66ae80ac üzerinde `make -j1 calistir_bm_x86_acilis_suresi`
kullanıcı uygulamalarını derlerken clang 18, x86_64-none, genel
yazmaçlarla `kes_float_yuvarla` için `__unorddf2` istedi. Bağlayıcı
bu simgeyi bulamadı. `origin/main` içindeki 0dec1d4d düzeltmesi
birleştirmeyle alındı. Dalga 93 derleyici değişikliği içermiyor.

## C · İlk sunum ve sayfa tuşları

ARM64 konak, x86_64 QEMU TCG. `make -j1 calistir_x86_akicilik89 ORNEK89=20`.
4 MiB, 65.536 satır, aynı dizinde 399 başka dosya. Süreler konuk TSC
farkından ms. Son sürümde Dalga 46 ile aynı CPU sınıfı seçiliyor.

| Yol | İlk p50 / p95 / en kötü | Son p50 / p95 / en kötü |
|---|---:|---:|
| Belge ilk ekran | 1022,31 / 1307,75 / 1379,15 | 99,43 / 108,50 / 111,50 |
| Page Down / Page Up | 17,53 / 23,90 / 24,93 | 6,84 / 7,72 / 7,72 |
| Klasör | 266,35 / 325,77 / 357,23 | 97,48 / 115,42 / 117,26 |
| Sürükleme | 11,50 / 12,32 / 58,92 | 10,20 / 11,45 / 12,04 |

Önceki sayfa yolu tüm pencereyi çiziyordu. Aynı kapasite sınıfında
yalnız dar çizimi kapatan kontrolün p95'i 12,87 ms, bunun çizim
p95'i 11,77 ms, sunum 0,63 ms. Dar çizim açıkken aynı kopyada
7,15 / 6,27 / 0,19 ms. Bu denetim çizim maliyetini ayırıyor.
Dalga 89'daki 21,76 ms'nin tamamını tek bir değişikliğe bağlamıyor.
Eski pencere gövdesiyle yeni glif, ön ve arka renkler karşılaştırılıp
satırdaki ilk ve son fark arasındaki alan yeniden çiziliyor. Bütün
satırların farklı olduğu belgede kazanç daha düşük olabilir.

Önceki dosya akışı ilk çizimden önce bütün veriyi okuyor ve satırları
dizinliyordu. Şimdi 64 KiB üstünde, boyut kontrolü geçince ilk 16 KiB
içinden UTF-8 sınırında bir önizleme ve Yükleniyor iletisi çiziliyor.
Dizin zincirinin tümü doğrulanıyor. Eksik sektör dönüşlerinde önceki
baytlar yeniden kopyalanmıyor. Büyük dizinde son bileşenin tam adı
bulunduğunda arama duruyor. Kısmi liste önbelleğe girmiyor. Tam ad
yoksa harf katlama için tüm kayıtlar işleniyor.

İkinci geçişte dosya yeniden açılıp tüm içerik denetleniyor. Yeni
girdi bu geçişi bekler. Süre ölçütü ilk görünür kareye aittir.
İlk satırı ve yükleme iletisini pikselden, 65.536 aramasını seçimin
renginden ve Bulundu satırından, başa ve sona gitmeyi görüntüden sınadım.

## D · C92-001 ve kılavuz

`kd_programlar` etkin ESP yuvası ve program dizinlerini bir sorguda bir
kez okuyor. `kd_konu_var` beş takma adı ve masaüstünün özel kaynağını
da denetliyor. Dizini kalıcı önbelleğe almıyorum. Paket kaldırılınca
hem liste hem yardım konusu hem tamamlama yeni içeriği görüyor.
Bir ELF'in bulunması çalıştırma izni veya sağlamlık güvencesi vermez.
Altı komutun kabukta yerleşik sürümü bulunduğundan ELF olmadan da
listelenir. Bilinen eksik program ve konusu için `bu imajda yok`,
bilinmeyen yardım konusu için `yardim konusu bulunamadi` dönüyor.

Kılavuzdan üretilen başvuru ile kabuk yardım kaynağı bayt bayt aynı.
44 harici konu ve beş takma adın envanterinde eksik yok. Ayrı bir
kopyada wc kaydını çıkarınca denetleyici rc 1 verdi. Yalnız masaüstü
ELF'i yüklü kılavuz oturumunda beklenen konu sayısı 130.

Gerçek ELF'lerle dolu OVMF imajında listedeki 178 adın kümesi,
tekilliği ve her `yardim AD` cevabı (satır sonu dahil) kılavuzdaki
HTML kaçışları açılmış karşılığıyla eşleşti. Ayrışan satır sayısı 0.
29 konu gövdesinin araması ve doğrudan konu atlama da geçti.

## C93-002 · ARM64 çekirdek bağlantısı

`kemgu --llvm --mimari arm64` ile üretilen IR'den clang -O2
`arf_arac_kapat` içinde 72 baytlık `a.satir=o.bos.satir` için
`memmove` çağrısı çıkardı. `llvm-objdump -dr` çıktısında
`R_AARCH64_CALL26 memmove` var. Çıplak çekirdekte bu simge
bulunmadığından ld.lld rc 1. Satırı tek elemanlı diziden değer
olarak alınca aynı derleme bağlandı. Derleyici ve ortak yığın kodu
değişmedi. Kod üretimi ile çıplak çalışma zamanı arasındaki bu
uyumsuzluğu ayrıca incelemek gerekiyor.

## Ek havuz · ARM64 RAMFB

`av_masa_yurut` içinde araçların ürettiği diziler aynı oturumun
bölgesinde birikiyordu. Örneğin `arf_masa_ayar_satirlari` her girişte
satırları yeniden oluşturuyor. `arf_masa_dosya_yukle` ve `arf_duvar_oku`
liste ve resim için ayrıca yer ayırıyor. İlk 12 turluk denemede canlı
bayt 10.742.864 → 12.513.632, bölge 258.176 → 1.980.728.

Son araç kapanınca, salt okunur tuş dizisinin başlangıcındaki
`gizli_isaret` noktasına `gizli_birak` ile dönülüyor. Pencere yuvaları
önceden ayrılıyor. Fare tıklaması, başka tahsis, dizin değiştirme,
yazma veya kalıcı komut geri dönüşü iptal ediyor. Bu karma oturumlar
için sabit bellek iddiası yok. Terminalde geri silme başına kalan
48 baytın kaynağı `satir_olay` içindeki `duzenle` kopyasıydı. Yalnız
sondan düzenleyen RAMFB terminali silinen hücreyi yeniden kullanıyor.
Satırın etkin öneki komut verilince geçmişe gidiyor.

`make -j1 calistir_arm_masa_eslik calistir_arm_girdi89` geçti.
12 turda WFI noktasındaki canlı bayt 10.742.864, bölge 260.800,
boş çerçeve 256. Ayrı imajda `gizli_birak(o.bas)` silinince 2 → 3.
turda bölge 533.864 → 670.360 bayt oldu ve denetim durdu.
ARM64 RAMFB arayüzü çekirdek içinde. Bu ölçümde ayrı masaüstü kullanıcı
yığını, FD ve soket serisi yok. Çerçeve tablosu varsa sayaca karşı
256 giriş tek tek sayılıyor.

## Kesintiler ve yeni koşular

14.13 ve 16.03 yeniden başlatmalarında kaydedilen parçalar ayrı
oturumlardır. Dakikalar ardışık oturumlar arasında toplanmadı.

| Kayıt | Son örnek (sn) | Örnek | Isınma sonrası | Karar |
|---|---:|---:|---:|---|
| [İkinci masaüstü](codex93_masa_118.jsonl) | 7082,194 | 118 | 58 | ÖLÇÜM YETERSİZ |
| [Tohum 1625890185](codex93_tohum_10.jsonl) | 601,891 | 10 | 0 | ÖLÇÜM YETERSİZ |
| [Hizmet](codex93_hizmet_1.jsonl) | 60,342 | 1 | 0 | ÖLÇÜM YETERSİZ |

118 dakikalık kaydın son turu 2489. Ham çekirdek eğimi −307,868
[−3413,677, 2797,942] bayt/dk. Net çekirdek, kullanıcı, boş çerçeve,
FD, soket ve TCP yuvasında eğim ve iki sınır da sıfır. Kararı
tekrarlamak için her dosyada `egilim93.py --dakika` değerini
tablodaki örnek sayısına ayarlayın. Bu parçalar kabulü tamamlamıyor.

Yeni koşuların yerel kökü `/home/msyrt/Desktop/kc93/build/93y`.
Kök dizinde çalıştırılacak tek komut aşağıda.

```sh
python3 -B tools/yuk/sonuc93.py build/93y
```

Her kopyada `run.log` ve süreç bittikten sonra `sonuc.rc` var.
`h/build/kabul87` hizmeti, `m/build/kabul89` masaüstünü, sayısal
dizinlerin `build/kabul89` altı tohumları, `a/build/arm93-*.jsonl`
ARM64'ü tutar. Komut her dosyanın yolunu, örnek sayısını ve son
zamanını gösterir. Son örnekten sonra konuk kapanışını da bekleyen
çıkış dosyası olmadan başarı bildirmez. Çıkış 1 kırmızı, 2 eksik
veya yetersiz, 0 altı koşuda da büyüme görülmedi demektir.
Makine yeniden başlarsa geçici systemd birimleri sona erer. Eksik
çıkış dosyasında bekleniyor yazması sürecin yaşadığını kanıtlamaz.
