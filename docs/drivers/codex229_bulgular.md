# Dalga 229 — küçük ve dağınık FAT32 yazmaları
- ARM64'te 32 rastgele yazma 21,67 milyondan 16,43 milyon komuta indi (%24,16).
- ARM64'te 16 ekleme %18,61, taşıma %17,22 ve 1 MiB akış %7,87 daha az komut kullandı.
- Rastgele yazma AHCI'de %13,66, NVMe'de %11,64, USB'de %6,56 azaldı. NVMe taşıma ortancası %5,69 yükseldi.
- 16 ölçümün her birinde G/Ç sayıları korundu. 100.000 işlemlik iz ve imajlar eşleşti.
- Kapı ARM derlemesiyle 42 saniyede geçti. C229-001 için sürücüde geçici çözüm var, derleyici değişmedi.

## Aygıt başına konuk komutları

Komut sayıları milyon cinsindendir. Ortancanın yanında köşeli ayraç içinde en küçük ve en büyük değerler var.
Son sütun önce ve sonra aynı kalan QMP okuma isteği / yazma isteği / yazılan sektör / boşaltma sayısıdır.

| Aygıt | İş | Önce | Sonra | Azalma | G/Ç |
|---|---|---:|---:|---:|---:|
| ARM VirtIO | 16 ekleme | 6,687 [6,647–7,110] | 5,443 [5,345–5,662] | %18,61 | 76 / 246 / 1322 / 96 |
| ARM VirtIO | 32 rastgele | 21,666 [21,075–21,831] | 16,431 [16,283–16,778] | %24,16 | 272 / 624 / 4704 / 192 |
| ARM VirtIO | Taşıma | 1,200 [1,182–1,205] | 0,994 [0,977–1,007] | %17,22 | 8 / 27 / 154 / 11 |
| ARM VirtIO | 1 MiB | 18,451 [18,393–18,454] | 16,998 [16,990–17,297] | %7,87 | 37 / 124 / 2138 / 36 |
| AHCI | 16 ekleme | 16,981 [16,417–17,283] | 15,388 [14,972–16,115] | %9,38 | 71 / 387 / 1463 / 114 |
| AHCI | 32 rastgele | 45,926 [45,704–47,108] | 39,653 [39,278–39,906] | %13,66 | 272 / 1046 / 5126 / 228 |
| AHCI | Taşıma | 5,084 [4,828–5,701] | 4,654 [4,262–5,406] | %8,46 | 8 / 47 / 174 / 17 |
| AHCI | 1 MiB | 23,115 [22,883–23,353] | 22,940 [22,628–23,165] | %0,76 | 144 / 93 / 2148 / 52 |
| NVMe | 16 ekleme | 20,037 [19,625–20,234] | 18,323 [17,727–18,839] | %8,55 | 71 / 387 / 1463 / 0 |
| NVMe | 32 rastgele | 53,609 [53,203–54,028] | 47,368 [46,196–48,521] | %11,64 | 272 / 1046 / 5126 / 0 |
| NVMe | Taşıma | 5,192 [4,866–5,734] | 5,487 [4,497–5,690] | −%5,69 | 8 / 47 / 174 / 0 |
| NVMe | 1 MiB | 24,702 [24,208–25,076] | 24,898 [24,334–25,310] | −%0,79 | 144 / 93 / 2148 / 0 |
| USB | 16 ekleme | 41,902 [40,766–42,680] | 39,747 [38,143–40,767] | %5,14 | 71 / 387 / 1463 / 114 |
| USB | 32 rastgele | 111,168 [109,546–112,578] | 103,872 [100,030–107,206] | %6,56 | 275 / 1046 / 5126 / 228 |
| USB | Taşıma | 8,313 [7,607–8,836] | 7,997 [7,289–8,233] | %3,80 | 11 / 47 / 175 / 17 |
| USB | 1 MiB | 35,079 [34,535–35,473] | 34,829 [34,189–35,948] | %0,71 | 150 / 93 / 2148 / 52 |

NVMe'de QMP boşaltma sayacının farkı her iki sürümde de sıfırdı.
Bu değer tek başına sürücünün boşaltma çağrılarının sayısını göstermez.
PC'de akış farklarının üçü de %3 eşiğinin altında. PC taşıma ölçümlerinin aralıkları örtüştüğü için bu satırlarda
ortanca farkı daha belirsizdir. ARM64'te ve PC'nin üç aygıtında rastgele
yazma aralıkları ayrık.

İlk üç PC tekrarında NVMe taşıma ortancası 5.328.565'ten 5.581.099'a
çıktı (%4,74 artış). Bu iki pencerede tek başına `ekran_kod` 269.237'den
686.880'e çıktı. İşlevi sayımdan çıkarmadım. Konsol çiziminin etkisini
görmek için PC'deki tüm yükleri dört kez daha ölçtüm. Ek ölçümlerde
taban ve son imaj sırasını çiftler arasında değiştirdim. Tabloda ilk
üç ölçüm dahil yedi tekrar var.

Yedi tekrarda NVMe taşıma ortancası 5.191.619'dan 5.487.017'ye çıktı.
Bu iki pencerede `k/ekran` ve `k/drivers.ekran.` öneklerinin toplamı
459.099 → 973.971 oldu. Aynı pencerelerde `k/drivers.fs.`,
`k/drivers.ortak.bayt.`, `k/kd_gunluk` ve `k/kd_yaz` öneklerinin
toplamı 1.003.988 → 744.807 oldu. İkinci grubun yedi koşudaki aralığı
önce 1.003.988–1.015.690, sonra 732.209–755.735 komut. Bu ayrıma
rağmen uçtan uca taşıma sonucunda %5,69 artış var.

## Ölçüm yöntemi

Taban `h0/k119-onar` (e8e6b8111), son sürücü değişikliği c389ff696.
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

ARM için üç, PC için yedi koşu yaptım. Her yükte ortanca toplamı veren
pencereyi içindeki tüm işlevlerle birlikte seçtim. Ana toplamdan yalnız aygıtı bekleyen `vblk_flush`,
`vblk_zincir` ve `bm_gc_olay_bekle` işlevleri çıkarıldı. Bu işlevlerin
sabit kısmı da dışarıda kalır. Ham değerleri [tam dökümde](codex229_komut.tsv)
korudum. Simge dışı `diger` toplama dahildir. Özellikle `ab_parcali_oku`
ve USB'de bekleme yükü hâlâ değişebilir. [İlk on](codex229_ilk10.tsv)
her aygıt ve yükte önceki ve sonraki maliyet sırasını ayrı verir.

## Plan ve zincir

- Yazıcı zaten iki FAT kopyası istiyor. `fsy_baglar` aynı FAT sektöründe
  kaldıkça her aynanın düzenleme tamponunu tekrar kullanır. Her aynanın üst dört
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

İlk gruplama sürümünde iki aynayı tek döngüde birlikte yazdım.
Dalga 12'nin ayna bozması böylece uygulanamaz oldu. Son sürüm her
sektör grubunda FAT kopyalarını sırayla gezer. Ayna bozması yine
ikinci kopyayı atlar. ARM rastgele yükünde `fsy_baglar` maliyeti
836.736'dan 1.087.744'e çıktı. Tabanın bağlantı başına plan arama
maliyeti geri gelmedi.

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
tüm GPT imajını kapsar. Son sürümle beş kullanıcı ELF'i ve beş GPT
imajı (toplam 340.871.680 disk baytı) tabanla birebir eşleşti.

| Oluşturma | Ekleme | Konumlu yazma | Silme | Taşıma | Okuma | Kesme | Toplam |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 13.962 | 13.502 | 24.732 | 13.702 | 2.384 | 18.144 | 13.574 | 100.000 |

Uzun deney yalnız elle çalıştırılır. Dalga 209 ayrıca 32 yazmanın gerçek
blok izinde 672 adımı ve 192 boşaltmayı doğruladı.

[calistir_yazma229](../../tests/yazma229/kapi229.py) yalnız ARM TCG'de
çalışır. 42 bozmayı içerir. Hazır çekirdekle 14,74 saniye sürdü.
Sürücü Makefile'ı ile bağımsız çağrıda ARM derlemesi ve açılış dahil
42 saniyede bitti. Bu koşuda Python kapısı 15,22 saniye sürdü.
Ekleme, rastgele yazma, taşıma ve akış tavanları sırasıyla 6.450.000,
19.200.000, 1.190.000 ve 18.400.000 komuttur. Çekirdek ve kullanıcı simgeleri şarttır. QMP sayıları
iki yönde de tam eşit olmalıdır. Hızlı kapıda her dilimin plan izi ve
imajı, tabanda elde edilen [SHA-256 değerleriyle](../../tests/yazma229/taban.tsv)
karşılaştırılır. Bozuk iz özeti ve taban imajı ile yapılan iki ayrı çağrı da kapıyı düşürdü.

- Her yükte iki simge kaybı, komut aşımı ve dört G/Ç sayacının ayrı ayrı
  eksiltilmesi yakalandı. Diskte bir bitin çevrilmesi özeti bozdu.
- Yanlış FAT üst biti, eksik ikinci ayna ve atlanan ilk veri kaydı izleri değiştirdi.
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
PC için Dalga 197 dosya önbellekli kabuğunun imaj dizini `esp/` ile `k.elf` içerir. Rapor komutu
her sürümde `arm` için üç, `pc` için yedi JSON alır. PC ekleri boş, a, b, c, d, e ve f harfleridir. Örneğin taban ARM dosyaları
`arm.0.json`, `arm.0a.json`, `arm.0b.json` adlarını taşır.

```sh
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH=tests/qemu:tests/drivers/uart:tests/drivers/disk:tests/drivers/ag:tools:tools/codex:tests/oshiz220:tests/hizos186:tests/yazma209
~/sinirli.sh make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_yazma229
~/sinirli.sh python3 -Bu tests/yazma229/plan229.py e8e6b8111
~/sinirli.sh python3 -Bu tests/yazma229/boz229.py arm
~/sinirli.sh python3 -Bu tests/yazma229/esle229.py build/229/v0/kem_os.img build/229/v9/kem_os.img
~/sinirli.sh python3 -Bu tests/yazma229/olc229.py arm build/229/v9/kem_os.img build/229/arm.9.json
~/sinirli.sh python3 -Bu tests/onbellek197/imaj197.py "$PWD/build/229/v9/pc"
~/sinirli.sh python3 -Bu tests/yazma229/olc229.py pc build/229/v9/pc build/229/pc.9.json
python3 -B tests/yazma229/rapor229.py build/229 0 9 build/229
```

## Kalan maliyet ve sınırlamalar

ARM'da rastgele yazmanın ilk üç işlevi `ab_parcali_oku` (1.907.580),
`bayt_ekle` (1.880.046) ve `afd_yaz` (1.707.008). AHCI ile NVMe'de
`bayt_ekle` 4.462.107 komut, USB'de `memcpy` 24.490.920 komut tutuyor.
Akışta ARM `afd_akis` ve PC `ksa_uzun_yaz` tek başlarına 10 milyonun
üzerinde kaldı. Bu sonuçlar konuk işlem yükünü gösterir. Duvar saati,
gerçek aygıt ömrü veya yeni bir Linux ölçümü hakkında çıkarım yapmadım.

Köprü testinde tabanda da üretilen [C229-001](codex229_yamalar/C229-001.md)
için [küçük örnek](codex229_yamalar/c229_001.kem.in) ve derleyici yama
önerisi var. `bayt_esit` dışarıya normal işlev olarak açıldığı için çıplak
bir işlevden doğrudan kullanımı farklıdır. Depodaki çağrılar ve köprünün
323 testi geçti. Derleyici kaynaklarına dokunulmadı.

Kapanışta `lint` tabanda da bulunan [C229-002](codex229_yamalar/C229-002.md)
nedeniyle kırmızı. Dalga 137 kılavuz denetimi eski iki tuşlu metni arıyor.
Bu önkoşul hariç çalıştırılan diğer lint adımları geçti.
