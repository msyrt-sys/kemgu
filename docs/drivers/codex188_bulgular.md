# Dalga 188 · Kaynaktan ikiliye

Deney ortamı Linux ARM64, clang ve LLVM 18.1.3. Derleyici kendi kaynağını,
x86_64 UEFI kabuğunu ve masaüstü programını depo kökünden çevirdi.
100 satırlık program 32 işlevi zincirleyip 0 ile 31 arasındaki sayıların
toplamını yazıyor. Beklenen çıktı 496.

## Ölçümü tekrarlama

Kök yapımla üretilmiş `build/kemgu`, `build/kdl_runtime.o` ve derleyicinin
LTO çalışma zamanı gerekli. Kabuk için ayrıca `make -j2 build/bm_x86_start.o
build/bm_x86_kesme.o build/bm_x86_gorev.o build/bm_x86_uart.o
build/bm_x86_yazdir.o build/bm_x86_panik.o` çalıştır. Kabuğun birleşik
kaynak sırası UEFI betiğinden, kullanıcı ELF ayarları surec_elf.py'den
alınır. İlk kurulum ile ortak nesnelerin hazırlanması ölçümün dışında.

- `python3 -B tools/derleme/olcum188.py kabuk -o build/tek.elf`
- `python3 -B tools/derleme/olcum188.py kabuk -j8 --thin -o build/ince.elf`
- `python3 -B tests/derleme188/acilis.py build/tek.elf build/ince.elf`
- Aynı derleme komutlarında hedefi `derleyici` yaparak iki konak ikilisi
  oluştur. `python3 -B tests/derleme188/hiz.py build/tek.elf build/ince.elf`
  tek CPU'da sırayı dönüşümlü değiştirir ve her seferinde IR'ı karşılaştırır.
- Diğer ölçüm hedefleri `masa` ve `yuz`. Ayrı bir ölçüm dizini kullanılır.
  `-j8` tek başına bağımsız nesneler, `--thin` ayrıca ThinLTO üretir.
  Kısa kapı için `make -f Makefile -f tests/drivers/mk/188-derleme.mk calistir_derleme188`.
  Sürücü alt yapımındaki konak şemsiyesi bu kapıyı çağırır.

## Süre ve bellek

Süreler saniye. İlk tek parça örneklerinde aşama duvar süreleri ve en yüksek
alt süreç RSS değeri GNU time ile alındı. Çoklu koşumlarda 25 ms'de bir
süreç ağacının RSS toplamı örneklendi. Paylaşılan sayfalar birden çok kez
sayılabilir. Clang'a `-ftime-report` ve `-ftime-trace` verildi. Okuma sütunu
ExecuteCompiler ile Backend arasındaki farktır, kurulum da dahildir.
Parçalarda okuma, eniyileme ve kod sütunları işçi sürelerinin toplamıdır.
Bunları toplam süreye ekleme. LTO'da makine kodu ve ek eniyileme bağlama
sırasında gerçekleşir. Bu hücrelerde çizgi sıfır maliyet anlamına gelmez.

| Kaynak ve kip | Ön yüz | Bölme | Okuma | Eniyileme | Kod | Bağlama | Toplam | Tepe KiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Derleyici, tam LTO | 0,77 | – | 0,211 | 47,78 | – | 192,71 | 241,56 | 1643640 |
| Derleyici, 8 nesne | 0,52 | 0,65 | 0,388 | 66,94 | 81,51 | 0,035 | 62,27 | 1353952 |
| Derleyici, 8 ThinLTO (ilk ayar) | 0,78 | 1,12 | 0,343 | 10,97 | – | 18,88 | 24,09 | 1174272 |
| Kabuk, tek | 0,91 | – | 0,362 | 22,50 | 15,25 | 0,01 | 39,11 | 340980 |
| Kabuk, 5 nesne | 1,34 | 1,48 | 0,398 | 14,27 | 19,63 | 0,022 | 11,54 | 642040 |
| Kabuk, 8 ThinLTO | 1,26 | 1,33 | 0,454 | 9,71 | – | 6,84 | 11,24 | 853628 |
| Masaüstü, tek | 0,39 | – | 0,175 | 9,89 | 12,46 | 0,02 | 22,99 | 426372 |
| Masaüstü, 8 nesne | 0,50 | 0,44 | 0,200 | 10,99 | 15,98 | 0,018 | 9,42 | 961320 |
| 100 satır, tek | 0,005 | – | 0,001 | 0,028 | 0,016 | 0,046 | 0,132 | 82812 |
| 100 satır, 8 nesne | 0,004 | 0,021 | 0,020 | 0,064 | 0,072 | 0,045 | 0,160 | 446692 |

Yüklü makinedeki tekil örneklerdir. İlk kabuk ve masaüstü ölçümlerinde
çakışan bildirimlerin ayıklaması zamanlayıcı dışındaydı. Yeni araç bu işi
ön yüze dahil eder. Aynı anda çalışan başka işler, çekirdek türü ve LLVM
zamanlayıcıları özellikle soğuk süreyi etkiler.

## Teslim ayarlarıyla uçtan uca sonuç

Aynı sekiz CPU üzerinde (5–8, 15–18), profil kaydı kapalı, kaynak
hazırlığından çıkış dosyasının adına taşınmasına kadar duvar süresini
ölçtüm. Örnek komut
`taskset -c 5-8,15-18 python3 -B tools/derleme/derle188.py --hedef derleyici --kip thin --temiz -j8 -o build/aday`.
Aynısını `--kip tek` ve ardından iki kip için `--hedef kabuk` ile çalıştır.
Önbellekli ölçüm için boş yerel depoda `--temiz` seçeneğini çıkarıp iki kez
çalıştır. Tek parça referansı derleyicide tam LTO, kabukta olağan -O2.

| Hedef | Tek temiz (sn) | ThinLTO temiz (sn) | Temiz hızlanma | İlk kayıt (sn) | Aynı kaynağı tekrar derleme (sn) |
|---|---:|---:|---:|---:|---:|
| Derleyici | 226,23 | 26,90 | 8,41× | 32,88 | 1,44 |
| Kabuk çekirdeği | 25,49 | 12,97 | 1,97× | 13,03 | 1,78 |

Derleyici temiz derlemede 4× hedefini aştı. Çekirdek için sınır 6,37 sn.
Tek başına ThinLTO bağlama ve arka uç işi 9,22 sn sürdü. Daha düşük
eniyilemeyle (-O1 ve --lto-O1) yedi işçide 9,75 sn, sekiz işçide
10,90 ve 13,50 sn gördüm. Bu üç ikilinin özeti aynıydı. Doğrudan sekiz
nesneyle 6,92 sn ölçtüm ancak açılışta komut sayısı yaklaşık %9 arttı.
On üç küçük işlevi zorla satır içine alma denemesi 9,60 sn sürdü ve
51.140.945 komut yürüttü (+%4,05). Bu nedenle kabuk için -O2 ThinLTO'yu
korudum. Kök yapım ve dağıtımın varsayılanı değişmedi.

İki ThinLTO çıktısı için temiz, ilk kayıtlı ve tüm isabetli koşumları
`cmp` ile denetledim. SHA-256 özetleri aşağıda.

- Derleyici `8b07ab4d6f7aeeb94111ffab467ee2c9d6d7989bb8ca1d88f8af218d85141f13`
- Kabuk `55c2bed2bc44ef326d29215ec8861868854d18098a7c6cadc9ab67ffafda25c4`

### Üretilen programın hızı

CPU 19 üzerinde her girdide sırayı değiştirerek 12 çift ölçtüm. Bütün
çiftlerde iki IR bayt bayt eşti. Derleyicinin kendi kaynağında işlemci
süresi ortancaları 392,68 ve 386,77 ms, çift oranı ortancası 0,9852.
Kabukta 531,20 ve 529,43 ms, çift oranı ortancası 1,0034. Çift oranları
ayrı ayrı hesaplandığı için iki ortancanın bölümünden farklı çıkabilir.
İki yükte de %1 gerileme sınırı korundu. Aynı ikililerle önceki turda
oranlar 0,9792 ve 0,9794 idi.

QEMU x86_64 tek sanal işlemci, TCG, ağ kapalı, geçici NVMe imajı.
`acilis.py` ELF girişinden `ke_kabuk_hazir` girişine kadar yürütülen
konuk komutlarını sayar. Ayrıca seri hatta tek UEFI açılışıyla
`KABUK_HAZIR` ister. Ana makinenin seri hattı okuma anı sayımı
sonlandırmaz. Son turda CPU 15–17 üzerinde tek, ince, ince, tek, tek,
ince sırasıyla üçer açılış yaptım. Tek parçanın sonuçları 49.199.532,
49.409.960, 49.152.172 ve ThinLTO sonuçları 48.995.477, 49.121.399,
48.995.477 komut. Ortancalar arasındaki fark −%0,41.

`-icount shift=3,sleep=off` ile de zamanlayıcı bekleyen
kod yüzünden sonuçlar oynayabiliyor. Aynı -O1 ikilisinde 49.110.945 ile
50.019.350 komut arasında değerler çıktı. Bu vekil ölçüm gerçek donanımda
%1 hız sınırının kanıtı değildir.

### Önbellek ve geliştirme

- IR, sıralı bayraklar, clang yolu, ikili özeti, sürümü ve hedefi anahtara
  girer. Nesne başındaki sağlama anahtara bağlıdır. Parça kilidi, geçici
  dosya ve atomik yayın yarım kaydın kullanılmasını önler. Bozuk kayıt
  tanı üretir ve yeniden oluşturulur.
- Sınır 16 bölmede toplam 256 MiB ve 8192 nesne. ThinLTO için ek sınır
  64 MiB ve 128 kayıt. LLD kendi bağımlılık anahtarlarını kullanır, her
  bağlamada özel dizine yalnız doğrulanmış kayıtlar aktarılır. Tekrarda
  derleyici 9/9 (çalışma zamanı dahil), çekirdek 8/8 isabet verdi.
  İki bağlamada da yeni arka uç kaydı sıfırdı.
- 100 satırdaki tek gövde değişikliğinde dört parçadan biri yeniden
  derlendi ve sonuç 496'dan 584'e geçti. ThinLTO aynı anda bağımlı
  işlevleri yeniden içe alabilir. Kaynak çevirisi ve bağlama her çalışmada
  yapılır. Anotasyon ve eşdeğer yazım kapıları yalnız nesneyi paylaşır.
- `--temiz` veya `KEMGU_IR_ONBELLEK=0`, `KEMGU_ELF_ONBELLEK=0`,
  `KEMGU_CEKIRDEK_ONBELLEK=0` seçeneklerinden biri iki katmanı da kapatır.
  100 satırda temiz geliştirme çevrimi dış saatle 0,13 / 0,15 / 0,11 sn.
  Depo aracı ve Linux başlatıcısı beş ayrı hatalı girdide beklenen panikle
  durdu. [Kurulum kılavuzu](../../belgeler/kurulum/README.md) kip seçimini anlatır.

## Derleyiciye iletilecek bulgular

### C188-001 · Değişmeyen modüller de yeniden okunuyor

`build/kemgu --llvm --tahliye selfhost/codegen.kem > build/bir.ll`
tek bir dosya yazıyor. Kaynak belirteçleri ve tipler değişmediğinde bile
ön yüz ve llvm-split tekrar çalışıyor. Değişmeyen modüllerin bağımlılıklarıyla
birlikte ayrı IR olarak saklanabilmesi, isabetli derlemedeki 0,80 sn ve
kabuktaki 0,89 sn bölme giderini en iyi durumda kaldırabilir. Yeni bir
kümelendirme, örneğin işlev eklemek, birden çok parça anahtarını değiştirebilir.
Tek parça sonucu sabit imzalı gövde değişikliğinde ölçüldü.

### C188-002 · Büyük Ayr değerlerinin eniyileme maliyeti

`clang -O2 -flto -ftime-trace=build/bir.json -c build/bir.ll -o build/bir.o`
izinde SCCPPass, ls_ayr üzerinde 9,92 sn, kdl.al.y16 üzerinde 7,27 sn sürdü.
Bu iki geçişin toplamı 17,19 sn. Büyük bileşik değerin kopya ve alan
işlemlerini azaltmak bu maliyeti hedefleyebilir. Bu süre tek işçinin
izinden hesaplanmış üst sınırdır. ThinLTO deneyinde yalnız derleyici
hedefinin geçici IR'ında Ayr alan veya döndüren beş tanıma
`noinline optnone` eklendi. Diğer işlevlerde içe alma sınırı 600, satır
içi alma eşiği 400 ve bağlayıcı eniyileme düzeyi 3. Bu ayarlar değişince
üretilen derleyicinin hızını yeniden sınamak gerekir.

### C188-003 · Çıplak hedefte libc varsayımı

`tests/derleme188/kapi.py` içindeki test_ciplak sekiz satırlık örnektir.
Bir parça yalnız malloc bildirimini görüyor ve hemen arkasından belleği
sıfırlıyor. Clang 18'in `-target x86_64-unknown-none -ffreestanding -O2`
ile ürettiği nesnede `nm -u` yalnız calloc gösterdi. Çekirdek bu simgeyi
sunmuyor. Aynı IR'ın işlevine `"no-builtin-malloc" "no-builtin-calloc"`
eklenince malloc ve memset kaldı. Çıplak hedefte bu bilginin doğrudan
IR'da taşınması parçalı bağlama hatasını ve geçici IR düzeltmesini önler.
Bir süre kazancı ölçülmedi. Üç bulgu için de derleyici kaynağı değişmedi.
