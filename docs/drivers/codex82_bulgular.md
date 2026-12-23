# H1(e) ölçüm notları

## Öncelik ve açık farklar

`test/gomulu_korpus/acik.tsv` bilinen açıkların sahibidir. Miras tablosunda
aynı kaynağa giden yedi farkın her iki çıktısı da denetlenir. En önemlisi
`linear_9f8de32eb3.kem`. T87'de alan bir kez taşınır, kabuğun imhası
geçerlidir. C OK, KEMGU L002:5:30. Diğer altısında ikisi de reddeder.
Bu satırlar ortak altın sayılamaz. Düzeltmede açık kaydını kaldırıp miras
tablosunun son sütununu `-` yapın ve iki sürücüyle tekrar ölçün.

## Ölçümün sınırları

- `test/test_llvm.c`, `test/test_simd_llvm.c` ve `test/test_snapshot.c`
  çalıştırılabilir sürücüyü çağırır. C çekirdeği bağlı değildir. Bu
  sınamaları silmeyin. `llvm_dogrula` doğrudan C işlevine kusurlu IR verir.
- C'nin `ifade_tipi` yardımcısı ifadeyi geçici bir tam32 sabitine sarar,
  yalnız sağ yanı denetler. 46 örnekte gerçek parametre, işlev, yapı, modül
  ve beklenen tür kullanılmasının nedeni bu. Tanı satırları yeni kaynakla
  ölçüldü. LSP istekleri C oturumunun kendisinden, JSON cevapları her iki
  sunucudan alındı. Beş açılış belgesi aynı adlı .kem ile eşlenir.
- Ayrıştırıcının bozuk girdide `--ast` çıkış kodu C'de 1, KEMGU'da 0
  olabiliyor. Her iki sürücüde tanı dizisini `--checkdump` ile sınadım.
  parser:524 ve :577'de kurtarma düğümleri farklı. Bu iki C sınaması ağacın
  biçimini istemez, sonlanma ve hata sınırını ister. Diğer beşinde ağacı
  da karşılaştırıyorum.
- Metin sabiti IR'de statiktir. Kaçış zincirini görünür kılmak için aynı
  bağları açık Dizi türüyle kurdum. İşlev başına sıralı bölge operandı
  ölçülüyor. C'nin ara tablosu ile son IR ayrı aşamalardır. escape:299
  (skaler eleman dönüşü) ve :484 (yerel yapının alanı) için ara analizdeki
  muhafazakâr CAGIRAN işareti son IR'de yok. İki sürücü de yerel tahsis
  ediyor. Bu iki iç işaretin birebir korunacağı iddia edilmiyor.
- Sayısal WCET ve C bellek nesneleri CLI'dan okunamıyor. `rt_kahin`
  C sondası çevrimleri ölçer, KEMGU yolu yalnız tanıları ölçer.

## Kip bağımlılığı

Yüzey haritası üreticisi alt make'in ortamını kullanıyor. Taban dalda
`selfhost` için 186 (varsayılan) ve 220 (KEMGU_TEK=1) kapı ölçtüm.
İzlenen belge ikinci kiple uyumlu. Haritayı üretirken ve denetlerken
`KEMGU_TEK=1` kullanın. Üreticinin kip seçimini sabitlemek bu dalganın
kapsamı dışında.

## C82-001 · Yapı alanı yerleşimi (yüksek, iki derleyici arasında veri geçişi)

```kem
yapı K { a: mantıksal; b: mantıksal; }
işlev üret() -> K { ver K { a: doğru, b: yanlış }; }
```

`build/kemgu_c --llvm --mimari aarch64 build/abi82.kem` çıktısı
`%K = type { i1, i1 }`. Aynı komutta `build/codegen` çıktısı
`%K = type { i32, i32 }`. İkisi de rc 0 ve `define %K @"üret"(ptr %rho)`.
C-son yerleşimi ölçüt alındığında KEMGU yanlış. İkinci alanın bayt
ofseti 1 yerine 4. Doğrudan KEMGU içindeki bir işlemin yanlış sonuç
verdiği gösterilmedi. İki farklı derleyicinin çıktıları arasında bu
yapı doğrudan taşınmamalı.

Her adlandırılmış dönüş türünü de gövdesine açan ek ölçümde ARM OS'ta
24, x86'da 4, kabukta 22, blokta 5 işlevin dönüş yerleşimi ayrıştı.
Aynı işlev birden çok birimde bulunabilir. Mevcut ir_donus_karsilastir.py
iki adlı türü adlarıyla karşılaştırır. Altın ABI ölçümü de bu sınırda
kalır. Türün kendisini hedef alan ayrı bir yerleşim sınaması gerekir.

## C kâhinlerinin yerini alma

Claude için bağlantı sırası aşağıda. Bugün mevcut harness dosyaları değişmedi.
Önce arşivde iki gerçek ikili ile son tabloyu üretin. Kaynak değişmişse
güncel olmayan programı çalıştırmadan tazeleme isteyen normal kapıyı koruyun.

```sh
make KEMGU_TEK=1 build/kemgu_c build/codegen build/kdl_runtime.o build/bm_x86_start.o
python3 -B -X utf8 tools/altin/sonuc.py --derleyici build/codegen --c build/kemgu_c --yenile
# Satır farkları incelendikten sonra
python3 -B -X utf8 tools/altin/sonuc.py --derleyici build/codegen --c build/kemgu_c --yenile --onay
make KEMGU_TEK=1 calistir_altin_sonuc
make KEMGU_TEK=1 MIRAS_C= calistir_c_mirasi
```

Yenileme ARM64 Linux + QEMU x86_64'te yapıldı. Windows'ta normal
denetim yerel x86 ikizini yürütür, dört yabancı ARM programının yalnız
nesnesini üretir ve bildirir. Windows ölçülmedi. Varsayılan kipteki
`build/kemgu` ile tek kipteki aynı adlı ikili arasında geçişte eski
ikiliye güvenmeyin. `build/kemgu_c` ve `build/codegen` ayrı olmalı.

| Bugünkü kapı | C çıkarıldığında kullanılacak ölçüm |
|---|---|
| checker_diff | tanı ve modül satırları. Sıra ve tekrarlar korunur. `--check` insan çıktısı için ayrıca CLI kâhinini genişletin. |
| codegen_diff | cg_korpus için `--tip-atla`, iki cg_red reddi, iki main'siz modül, 281 yürütme. |
| codegen_genis | Aynı `işlev main()` süzgeci. 87 girdi. Eşlenmemiş MMIO okuyan kem_pointer ve kem_mmio_ham ayrı sınıf. Bağlanamayan sekiz MMIO örneği çıkış üretmez. |
| modul_codegen | 100 ana programda 60 yürütme ve 40 ret. Kalan 78 kaynakta tanı. Önek kümesi ve konak üçlüsü de denetlenir. |
| yapi_diff | `yapı` satırı. Volatile satır sayısı, sıralı imzalar, K3 lambda dönüş ayrımı ve K4'te C'nin tüm imzaları. |
| bolge_operand | `bölge` satırı. Sırayla C çağıran, G global, Y yerel. H heap, B bölge. Tanımsız operand kırmızı. |
| ct_bariyer | `bariyer` satırı. İki hedefte ret ve bariyer sayıları, ARM lfence sızıntısı. cg_sabitsure için ayrıca x86_64-none makine kodu. |
| baremetal_diff | `çıplak` satırı. Parça birleşimleri, üçlü, işlev sayısı ve imza karması, asm, volatile, inttoptr, noredzone ve x86 şablonları. ARM OS için parça adları da tek tek sınanır. |

Her eski tarife ayrı ayrı bütün tabloyu koşturmak yerine make'te tek
`calistir_altin_sonuc` önkoşulunu paylaşın. Betikleri silmeden önce
codegen_genis BM_MUAF, yapi_diff K3/K4 listeleri ile baremetal_diff OS_PARCA, BIRIMLER, PARCALAR
listelerini salt veri dosyasına taşıyın. Araç bu listeleri ve x86 birleşim
satırlarını kaynağından okur. Bağımsız parça sınıflandırma, geçersiz
tanım ve muafiyetlerin daraltılması denetimlerini koruyun. Tam eşitliğe
ulaşmayan satırlar için yeni ortak sonuç yazmayın.

`--checkdump` için arm64 sabittir. Gömülü 24 açık dosyanın ad ve
karmaları sonuc_acik_kaynak.tsv içindedir. Eski listede
`tip_kontrol_a7d10aca2f.kem` aday notu yalnız T020:1:43.
Gerçekte önce T002:1:47 de geliyor. Miras tablosu iki satırı da ister.

## 1.0 sonrası

Çapraz üretimden bağımsız güncellenebilen bir konak ABI başvuru kümesi
ve iç ölçüm eğilimleri için süre serisi değerlendirilebilir. Bugünkü
C82-001 açık kalır. C arşivinden önce çözülecek karşılaştırmalar ve
silmenin maliyeti [geçiş listesinde](codex82_gecis.md).

## Önerilen LOOP metni

H1(e) · C testlerinin 973 satırı sayıldı. 492 ölçülmüş karşılık ve 292
miras beklentisi var. 189 iç sınama emekli olacak. İki derleyicinin
ortak 2.556 sonucu KEMGU ile denetleniyor. C82-001 alan yerleşimini,
24 açık tanıyı ve geçiş listesindeki bağımsız referansları kapatmadan
C kâhinlerini kaldırmayın.

## C82-002 · Konukta kalan işlemi (yüksek, D-1013 ile düzeltildi)

2a445563 üzerinde en küçük örnek aşağıdaki işlevdir.

```kem
işlev kalan(a: tam32, b: tam32) -> tam32 { ver a % b; }
```

`build/kemgu_c --llvm build/82kalan.kem` rc 0, `%6 = select i1 %5, i32 1, i32 %3`
ve `%7 = srem i32 %2, %6`. Aynı komut `build/codegen` ile rc 0,
`%7 = select i1 %6, i32 1, i32 %4` ve `%8 = srem i32 %3, %7`.
İkisi de geçerli LLVM üretir, fakat ikisinin de seçtiği komut konuğun
IR alt kümesinin dışındadır. Konak Altın kapısı bu nedenle yeşil kalır.
ARM konuğu cg5_gcd için select satırını reddetti. x86 boru kâhininde
de d3 aynı girdidir. İki konuk kapısını koruyun. Düzeltme ana daldan
556ffa19 ile geldi. Dalga 82 derleyiciye ayrı bir değişiklik yapmadı.

## Birleşim sonrası belge kapısı

42258e98'de tests/drivers/fs/fsck_qmp.py KEMGU kimlikli iç bölümü
baştan yazılabilir bağlıyor. belgeler/KEMGU_OS_Kullanici_Kilavuzu.md
satır 552 hâlâ `bagla --yazilabilir nvme0p1` bekliyor. Bu iki dosya
ve tools/codex/dalga27_kilavuz.py ana dalla birebir aynı. Sonuncu
betik tek başına da aynı savla durdu. Bellekte yalnız o komut silinince
200 örnek, 519 satır, 161 kâhin geçti. Kılavuzda ilk bölümün kimliğini
açıklayıp geçersiz komutu kaldırın. Üç dosya da kapsam dışında.

## Altın tablonun okunması

`sonuc.tsv` her yolun ilk satırında kaynak SHA-256 değerini tam verir.
Kaynak sütununda `=` yalnız hemen üstteki aynı dosyanın karmasını
tekrarlar. Yeni dosyada tam karma zorunludur. stdout sütununda `boş`
sıfır baytın SHA-256 değerini, `-` bu kipte çıktı ölçülmediğini belirtir.
İlk satırlar ve tanı listeleri değişmedi. Karşılaştırma boş çıktıyı da
kapsar. Yenileme ve onay komutları aynıdır.
