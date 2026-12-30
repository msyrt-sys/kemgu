# Dalga 229 — küçük ve dağınık FAT32 yazmaları
- ARM64'te 32 rastgele yazma 21,67 milyondan 16,78 milyon komuta indi (%22,56).
- ARM64'te 16 ekleme %18,69, taşıma %21,78 ve 1 MiB akış %8,04 daha az komut kullandı.
- Rastgele yazma AHCI'de %14,79, NVMe'de %12,33, USB'de %7,65 azaldı. PC akışında belirgin kazanç yok.
- 16 ölçümün her birinde G/Ç sayıları korundu. 100.000 işlemlik iz ve imajlar eşleşti.
- Kısa kapı 15,69 saniyede geçti. C229-001 için sürücüde geçici çözüm var, derleyici değişmedi.

## Aygıt başına konuk komutları

Komut sütunları milyon cinsinden ortanca ve köşeli ayraç içinde en küçük–en büyük değerdir.
Son sütun önce ve sonra aynı kalan QMP okuma isteği / yazma isteği / yazılan sektör / boşaltma sayısıdır.

| Aygıt | İş | Önce | Sonra | Azalma | G/Ç |
|---|---|---:|---:|---:|---:|
| ARM VirtIO | 16 ekleme | 6,687 [6,647–7,110] | 5,437 [5,379–5,487] | %18,69 | 76 / 246 / 1322 / 96 |
| ARM VirtIO | 32 rastgele | 21,666 [21,075–21,831] | 16,778 [16,482–16,794] | %22,56 | 272 / 624 / 4704 / 192 |
| ARM VirtIO | Taşıma | 1,200 [1,182–1,205] | 0,939 [0,938–0,945] | %21,78 | 8 / 27 / 154 / 11 |
| ARM VirtIO | 1 MiB | 18,451 [18,393–18,454] | 16,967 [16,952–17,048] | %8,04 | 37 / 124 / 2138 / 36 |
| AHCI | 16 ekleme | 17,132 [16,734–17,283] | 15,053 [14,852–15,552] | %12,13 | 71 / 387 / 1463 / 114 |
| AHCI | 32 rastgele | 46,335 [45,926–47,108] | 39,484 [39,332–39,839] | %14,79 | 272 / 1046 / 5126 / 228 |
| AHCI | Taşıma | 4,899 [4,828–5,146] | 4,223 [4,201–5,023] | %13,81 | 8 / 47 / 174 / 17 |
| AHCI | 1 MiB | 23,073 [23,021–23,115] | 22,640 [22,463–23,145] | %1,87 | 144 / 93 / 2148 / 52 |
| NVMe | 16 ekleme | 19,894 [19,625–20,194] | 18,348 [17,438–18,852] | %7,77 | 71 / 387 / 1463 / 0 |
| NVMe | 32 rastgele | 53,609 [53,272–53,885] | 47,000 [45,453–47,400] | %12,33 | 272 / 1046 / 5126 / 0 |
| NVMe | Taşıma | 5,329 [4,866–5,465] | 4,621 [4,540–5,197] | %13,28 | 8 / 47 / 174 / 0 |
| NVMe | 1 MiB | 24,702 [24,447–25,076] | 24,593 [23,732–24,953] | %0,44 | 144 / 93 / 2148 / 0 |
| USB | 16 ekleme | 41,520 [40,883–42,003] | 38,186 [37,127–39,975] | %8,03 | 71 / 387 / 1463 / 114 |
| USB | 32 rastgele | 110,602 [109,546–111,168] | 102,139 [96,160–106,724] | %7,65 | 275 / 1046 / 5126 / 228 |
| USB | Taşıma | 8,167 [7,799–8,836] | 7,481 [7,478–8,420] | %8,41 | 11 / 47 / 175 / 17 |
| USB | 1 MiB | 34,764 [34,535–35,079] | 35,337 [33,833–35,544] | %-1,65 | 150 / 93 / 2148 / 52 |

NVMe'de QMP boşaltma sayacının farkı her iki sürümde de sıfırdı.
Bu değer tek başına sürücünün boşaltma çağrılarının sayısını göstermez.
PC'de akış farklarının üçü de %3 eşiğinin altında. USB'de ortanca hafif
yükseldi. PC taşıma ölçümlerinin aralıkları örtüştüğü için bu satırlarda
ortanca farkı daha belirsizdir. ARM64'te ve PC'nin üç aygıtında rastgele
yazma aralıkları ayrık.

## Ölçüm yöntemi

Taban `h0/k119-onar` (e8e6b8111), son sürücü değişikliği 669f8e39b.
[Dalga 209 yükünü](../../tests/yazma209/olcum.py) değiştirmeden kullandım.
Sırasıyla boş A dosyasına 16 × 4096 bayt ekledim, bu dosyanın 16 bloğuna
32 kez rastgele 4096 bayt yazdım, A'yı B'ye taşıdım ve dört dizine
birer 256 KiB dosya yazdım. Akış toplamı 1 MiB. Her bölümün sonunda
[bağımsız okuyucu](../../tests/yazma209/denetle.py) B'nin her baytını,
A'nın yokluğunu, dört dizinin içeriğini ve akış dosyalarını doğruladı.

[Ölçüm betiği](../../tests/yazma229/olc229.py) QEMU TCG ve Dalga 115
eklentisiyle konuk komutlarını sayar. Sayaç çekirdek ve kullanıcı ELF
simgelerini ayrı kaydeder. ARM'da kabuk komutu, PC'de komutu başlatan
Enter ile yeni istem arasını kapsar. Yükle birlikte kullanıcı süreci ve
çağrıyı yürüten kabuk da ölçülür. PC'de yük programı her seferinde USB'den
okunur. Sayaçlar ilgili veri aygıtınındır. Mimari ve kabuk farkları
nedeniyle her satır kendi tabanıyla karşılaştırılır.

Üçer koşunun ortanca toplamını veren pencere, içindeki tüm işlevlerle
birlikte seçildi. Ana toplamdan yalnız aygıtı bekleyen `vblk_flush`,
`vblk_zincir` ve `bm_gc_olay_bekle` işlevleri çıkarıldı. Bu işlevlerin
sabit kısmı da dışarıda kalır. Ham değerleri [tam dökümde](codex229_komut.tsv)
korudum. Simge dışı `diger` toplama dahildir. Özellikle `ab_parcali_oku`
ve USB'de bekleme yükü hâlâ değişebilir. [İlk on](codex229_ilk10.tsv)
her aygıt ve yükte önceki ve sonraki maliyet sırasını ayrı verir.

## Plan ve zincir

- Yazıcı zaten iki FAT kopyası istiyor. `fsy_baglar` aynı FAT sektöründe
  kaldıkça iki düzenleme tamponunu tekrar kullanır. Her aynanın üst dört
  biti kendi görüntüsünden gelir. Dizin uzantısının sonu ile dosyanın ilk
  kümesi birbirine bağlanmaz. Serbest bırakma aynı aşamada kalır.
- `fsy_duzenle` FAT ve FSInfo ararken veri önekinde durur. Dizin sektörü
  yeni veri içinde de olabileceği için o arama devam eder. Yeni plan ilk
  kapasiteye veri sektörleri için yer ekler, parçalı zincirde büyüyebilir.
- PC yazıcısı yalnız baştaki aşama 0 veri kayıtlarını bir kez sayar.
  Günlüğü hazırlarken ve sonraki aşamalarda o öneki atlar. Günlükten geri
  yükleme sıfırdan başlar. ARM yazıcısı ve okuma önbelleğine taşıma işlemi
  yalnız işlenmiş kesintisiz öneki geçer. Karma aşamaları sıralamaz.
- `fsy_zincir` için anahtar bağın içerik nesli ve ilk kümedir. Eksik FAT
  sektörü istenince doğrulanmış konumlar, sıradaki küme ve o ana kadarki
  en büyük küme saklanır. Eski bir kümeye dönüldüğünde döngü denetimi
  doğrulanmış öneki de görür. Nesil değişirse, ilk küme farklıysa veya
  bağ sürümü bilinmiyorsa bu kayıt kullanılmaz. Dizinler kapsam dışıdır.
- Plan başına üst sınır 2048 × 8 = 16.384 bayt konum verisi, üç 64 bit
  alan ve dizi başlığıdır. Bu, yürüyüşün zaten ürettiği dizidir.
  Başarılı yayın yeni zincir ve yeni nesil oluşturur. Dosyanın ortasına
  yazarken eski zincirin tamamı serbest bırakılacağı için ilk geçiş gerekir.
  Aynı planın sektör bekleyip yeniden denediği adımlarda başa dönülmez.
  Ayrı yazmalar arasında değişmiş zinciri yeniden kullanmıyoruz.

## İkinci ve üçüncü tur

ARM'daki 32 rastgele yazmada ara ölçümler aşağıdadır. Bu sayılar yalnız
belirtilen işlevlere aittir. Derleyicinin gövdeyi çağırana taşıyabildiği
kopya yollarını yardımcı işlevle birlikte değerlendirdim.

| Yol | Önce | Sonra |
|---|---:|---:|
| FAT planında fsy_duzenle | 1.734.944 | 192.096 |
| Eski zincirde fsy_zincir | 542.976 | 195.968 |
| PC AHCI günlüğünde kd_gunluk_hazirla | 390.048 | 52.160 |
| İkinci tur, bayt_ekle + bayt_kopya8 | 3.664.534 | 2.869.276 |
| İkinci tur, av_esitle | 544.304 | 269.456 |
| Üçüncü tur, bayt_ustune + bayt_kopya8 | 991.598 | 647.662 |
| Üçüncü tur, av_onbellek_tasi | 477.440 | 276.224 |

Önce sabit 512 baytlık kopyayı denedim. İki işlevin toplamı 3.692.644
oldu. Maliyeti yardımcıya taşıdığı için çıkardım. İkinci turda uzun
hizalı eklemeyi 128 baytlık gruplara böldüm. Son tam sözcükler ve 0–7
baytlık kuyruk eski yoldan işleniyor. ARM aşama geçişinde tamamlanan
grupları ikinci kez taramayı kaldırdım. Üçüncü turda üzerine yazmayı
aynı biçimde grupladım ve önbelleğe taşımanın önekini kısalttım.
ARM parçalı okuma döngüsünde denediğim değişikliğin etkisi tekrarlı
ölçümde gürültü içinde kaldı. Bu işlevin aralığı önce 1.640.654–1.839.457,
sonra 1.646.142–2.035.036 komuttu. Bu denemeyi geri aldım.

## Eşlik ve bozmalar

[Plan karşılaştırması](../../tests/yazma229/plan229.py) her sürümü ayrı
geçici dizinde derler. Eski sürücüyü ve PC yazıcısını yerel git nesnesinden
okur. 10 farklı tohumda 10.000'er işlem, 32 uzun ad, sıfır uzunluk,
kısmi son sektör, 64 KiB dosya, 127/128 sınırı, farklı ayna üst bitleri,
oluşturma, değiştirme ve silme var. Eski ve yeni yolda her dilim için
`cmp` ile hem 35.840.000 baytlık diski hem de tüm işlemlerin sıralı plan
izini karşılaştırdım. İzde aşama, LBA, veri işareti ve sektör içeriği
bulunur. PC günlük değişikliğinden itibaren gerçek PC yazıcı gövdesi
[deney aygıtına](../../tests/yazma229/gunluk.kem.in) bağlıdır. İstek
uzunluğu, yazılan baytlar, günlük ve boşaltma olayları da ize dahildir.
Diskte sonradan üzerine yazılan bir yanlış kayıt böylece gizlenemez.

[Uzun QEMU deneyi](../../tests/yazma229/esle229.py) ayrı bir denetimdir.
ARM KVM'de 229, 20229, 40229, 60229 ve 80229 tohumlarıyla 20.000'er işlem
çalışır. Her dilim temiz diskte başlar. Oluşturma, ekleme, ortaya yazma,
silme, taşıma, okuma ve kesme için Dalga 209'un kullanıcı programı, Python
modeli, bağımsız FAT okuyucusu ve `fsck.fat -n` kullanılır. Karşılaştırma
tüm GPT imajını kapsar. Uzun deney yalnız elle çalıştırılır.

[calistir_yazma229](../../tests/yazma229/kapi229.py) yalnız ARM TCG'de
çalışır. Sırasıyla 6.450.000, 19.200.000, 1.190.000 ve 18.400.000 komut
tavanı uygular. Çekirdek ve kullanıcı simgeleri şarttır. QMP sayıları
iki yönde de tam eşit olmalıdır. Hızlı kapıda her dilimin plan izi ve
imajı, tabanda elde edilen [SHA-256 değerleriyle](../../tests/yazma229/taban.tsv)
karşılaştırılır. Başarı ölçütü yalnız bitiş kodu değildir.

- Her yükte iki simge kaybı, komut aşımı ve dört G/Ç sayacının ayrı ayrı
  eksiltilmesi yakalandı. Diskte bir bitin çevrilmesi özeti bozdu.
- Yanlış FAT üst biti ve ilk veri kaydının atlanması izleri değiştirdi.
  Dizin zincirini veriye bağlamak 30. adımda bozuk zincir verdi.
  İlk günlük kaydını atlamak 8. adımda başarısız oldu.
- [Konum sınaması](../../tests/yazma229/konum.kem.in) eksik sektör,
  önceki sektöre dönüş, döngü, değişen ilk küme ve yeni nesli içerir.
  Nesil, ilk küme, devam kümesi, en büyük küme ve baştan yürütme
  bozmalarının kodları sırasıyla 18, 16, 4, 4 ve 7 oldu.
- Hizalı kopyada yanlış son parçayı seçmek 9 ve 7, önbellek taşımasında
  aradaki aşamayı atlamak 27 verdi. [ARM önek bozması](../../tests/yazma229/boz229.py)
  ayrı çekirdek derler. Dalga 209 gerçek blok izinde altı yerine üç boşaltma gördü ve deneyi reddetti.

## Yeniden çalıştırma

Depo kökünde hazır derleyiciler ve iki ARM imajı ile aşağıdaki komutlar
kullanılır. TCG ölçümünde her imajın yanında aynı adlı ELF bulunmalıdır.
PC için Dalga 197 imaj dizini `esp/` ile `k.elf` içerir. Rapor komutu
her sürümde `arm` ve `pc` için üç JSON alır. Örneğin taban ARM dosyaları
`arm.0.json`, `arm.0a.json`, `arm.0b.json` adlarını taşır.

```sh
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH=tests/qemu:tests/drivers/uart:tests/drivers/disk:tests/drivers/ag:tools:tools/codex:tests/oshiz220:tests/hizos186:tests/yazma209
~/sinirli.sh make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_yazma229
~/sinirli.sh python3 -Bu tests/yazma229/plan229.py e8e6b8111
~/sinirli.sh python3 -Bu tests/yazma229/boz229.py arm
~/sinirli.sh python3 -Bu tests/yazma229/esle229.py build/229/v0/kem_os.img build/229/v8/kem_os.img
~/sinirli.sh python3 -Bu tests/yazma229/olc229.py arm build/229/v8/kem_os.img build/229/arm.8.json
~/sinirli.sh python3 -Bu tests/yazma229/olc229.py pc build/229/v8/pc build/229/pc.8.json
python3 -B tests/yazma229/rapor229.py build/229 0 8 build/229
```

## Kalan maliyet ve sınırlamalar

ARM'da rastgele yazmanın ilk üç işlevi `ab_parcali_oku` (2.503.692),
`bayt_ekle` (1.880.046) ve `afd_yaz` (1.707.008). AHCI ile NVMe'de
`bayt_ekle` 4.462.107 komut, USB'de `memcpy` 23.922.408 komut tutuyor.
Akışta ARM `afd_akis` ve PC `ksa_uzun_yaz` tek başlarına 10 milyonun
üzerinde kaldı. Bu sonuçlar konuk işlem yükünü gösterir. Duvar saati,
gerçek aygıt ömrü veya yeni bir Linux ölçümü hakkında çıkarım yapmadım.

Köprü testinde tabanda da üretilen [C229-001](codex229_yamalar/C229-001.md)
için [küçük örnek](codex229_yamalar/c229_001.kem.in) ve derleyici yama
önerisi var. `bayt_esit` dışarıya normal işlev olarak açıldığı için çıplak
bir işlevden doğrudan kullanımı farklıdır. Depodaki çağrılar ve köprünün
323 testi geçti. Derleyici kaynaklarına dokunulmadı.
