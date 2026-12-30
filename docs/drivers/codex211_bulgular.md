# Dalga 211 · Bütün program ligi

[Son ligde](codex211_lig.tsv) doğal KEMGU 45 karşılaştırmanın dördünde
C'yi geçti. Bunlar k-nükleotitin üç boyu ile 512 × 512 ısı yayılımı.
C/K hız oranlarının ortancası tabanda 0,922, son ölçümde 0,939.
0,90 eşiğine erişenlerin sayısı 27'den 26'ya indi. Paylaşılan konakta
özellikle kısa sürelerin yer değiştirdiği görülüyor. Kod üretiminin
etkisini ayırmak için aynı kaynak ve iki derleyiciyle dönüşümlü ölçtüm.

## Deney düzeni

[Programlar](../../tests/lig211/) her çalıştırmada tek bir pozitif boy
alır ve bir ondalık tam64 satırı yazar. [Beklenen değerler](../../tests/lig211/beklenen.tsv)
iki dil ve ayrıca C11 UBSan koşusunun uyuştuğu 45 örnektir.
C, -DKISIT=restrict ile ikinci kez derlenir. İşaretçi almayan
Mandelbrot ve vezir için bu iki C kolu aynıdır.

Fannkuch dönüşü işaretli toplam × 1000 + tepe, sözcük sayımı
sözcük adedi × 10⁹ + ilk baytların toplamı, LZ77 dönüşü
paket boyu + açılan baytların ağırlıklı toplamıdır. Ters tamamlayanda
A,C,G,T sırasıyla 0,1,2,3. Dokuzlu baz dizileri doğrusal yoklama ile
sayılır. LU matrisi köşegen baskın, pivotlama yok. İki boyutlu
n-cisimde sekiz kütle vardır. Isı yayılımında sınır sabit, 80 adım.
Bütün işlerde girdi üretimi ve ayırma süreye dahildir.

## Tabanın sıcak döngüleri

[Taban](codex211_taban.tsv) ve [yan yana makine kodu](codex211_sicak.md)
aynı ikililerin iki ayrı koşusundan gelir. Aşağıdaki paylar büyük boyda
yürütülen **komut** oranıdır. CPU süresini komutlara orantılı dağıtmadım.
Örneğin bir bölme ile bir toplama farklı sayıda çevrim alabilir.
C kütüphanesine taşınan kopyada yalnız çağrı sayılır.

| İş | Bulgular |
|---|---|
| Ağaç | K'de B14 ve B15 seçimlik kuran yığın hareketleriyle birlikte %24,9. Gezinmede B2 boy ve B3 genişlik/veri okumaları %10,2. C doğrudan 20 baytlık düğüme gider. |
| N-cisim | Çift güncellemesi C %92,2, K %82,8. 672000 çiftte blok başına 66 ve 71 komut. İç Newton döngüsünün bölmeleri aynı. |
| Dijkstra | K'de çocuk ve ebeveyn için B42,43,46,48 ikişer komutluk sınır sınamaları %23,1. C doğrudan yığın yüklerini yapar. |
| Fannkuch | İki uçtan ilerleyen takasta K B49 ve B50 %17,8. C B23 tek blok. Kopyada C de kütüphane çağırıyor. |
| Floyd | Dört şeritli karşılaştırma ve koşullu saklama iki yanda aynı, ana blok %38,7 ve %37,6. K'nin tüm fazlası %2,8. |
| Isı | C iki yönde ayrı ayrı %47,2, K ortak gövdede %93,7. K toplamda daha az komut yürütüyor. Küçük boydaki farkı sınır denetimine yüklemek için kanıt yok. |
| LU | Sıcak gövde aynı 15 komut (%92,6 ve %90,4). K'nin dıştaki satır denetimleri ve kurulum dahil net fazlası %2,3. |
| LZ77 | İki kaynak baytının B21,22 sınır blokları %16,2. Girdi kurulumunda C ikişer bayt, K tek tek ilerliyor. |
| Mandelbrot | Aynı kaçış döngüsü. 362847688 ve 362847687 komut. Ölçülen küçük fark tek bir sıcak komuta bağlanamaz. |
| K-nükleotit | Maske sonrası iki ayrı tablonun boyu kanıtlanmıyor. B19,23,26 içindeki karşılaştırma ve dallar toplam 4839054 komut (%11,4). C iki eşitliği ccmp ile birleştiriyor. |
| Sanal makine | Eşleşme iki tarafta da karşılaştırma ağacı. 15138816 okumada K B16 boy karşılaştırması ve dalı %10,7. |
| Sözcük | Üretim %63,7 ve tarama %36,3 iki yanda da aynı sayıda komut. Süre farkı için kod yerleşimi ve yük ayrıştırılmadı. |
| Spektral norm | Dört şeritte sıra korunuyor. İlk çarpımda 31 yerine 34 komut, işaretli bölmede düzeltme. C'nin işaretli taşma varsayımını K'de kullanamayız. |
| Ters | K B18 ve B19 iki uç için 8388608 ek karşılaştırma ve dal (%10,6). C'nin terse yürüyen gövdesi 10 komut. |
| Vezir | Özyinelemeli çağrı başına bir bl, ana blok iki tarafta da 12 komut. K girişte bir komut daha kısa. Küçük boyda başlatma dahil. |

## Ölçümün sınırları

30 Aralık 2026, ARM64 Linux, Clang 18.1.3. Bütün kollar
`-O3 -mcpu=native -ffp-contract=off` ile derlendi. C11 için C olağan,
R aynı kaynağın `restrict` sürümü. Üç ısı örneğinde R iki komut fazla
yürüttü. Öteki 42 örnekte C ve R sayıları eşitti. Zamanlama değişkenliği
tek başına takma ad maliyetini göstermiyor.

- K doğal KEMGU, H ayrı hızlı sürüm. V vektör, P iki görev.
  C/K ve C/H sütunlarında pay C'nin süresi. 1'in üstü KEMGU lehine.
- `taskset` ile CPU 19, P için 18 ve 19. Her boyda bir ısınma,
  yedi ölçüm, her turda ilk kol değişir. Süre süreç başına
  `tools/hiz/sayac.c` ile wait4 kullanıcı + sistem süresinin ortancası
  (µs), KiB yedi tepe RSS'nin en büyüğü. Duvar saati başlatıcıları da
  kapsar. Normal süreçler için 2 GiB sanal adres sınırı var.
- Donanım sayacı kapalıydı. Ayrı bir kopyada her AArch64 temel bloğuna
  sayaç eklendi. Etiketler ve dallardan sonraki komutlar blok başlatır.
  x16 ve x17 korunur, STADD iki görevin artırımlarını birlikte sayar.
  Blok uzunluğu × yürütme sayısı toplanır. Sayaç kodu, çağrılan çalışma
  zamanı, libc ve çekirdek içi hariçtir. Çağrı komutunun kendisi dahildir.
  Bu sayı bağımsız ikilinin bütün donanım komutları için tahmin olarak
  kullanılmamalı. Sayaçlı ikili de aynı denetim toplamını vermek zorunda.

## Üç genel değişiklik

| Büyük boy | K taban komut | K son komut | Azalma | K taban ve son CPU, µs |
|---|---:|---:|---:|---:|
| Ağaç | 82 313 204 | 61 341 699 | %25,5 | 10 934 → 10 218 |
| Ters | 79 429 758 | 66 846 854 | %15,8 | 13 188 → 13 791 |
| K-nükleotit | 42 292 874 | 35 418 629 | %16,3 | 12 450 → 10 021 |

Diğer 12 işin üçer boyda K komut sayıları aynı. [Yeni sıcak bloklar](codex211_son_sicak.md)
değişen üçünü gösterir. Aşağıdaki sürelerde her seferinde yalnız bir
değişiklik var. Sıralamayı değiştirerek bir ısınma ve 15 tur koştum.

1. Tamsayı taşıyan döngü içi seçimlik yapıcıları SSA üzerinde birleşir.
   Etiket ve yük için geçici yığın yuvasına gerek kalmaz. Yük bir kez
   hesaplanır. Ağaç 9678 → 9280 µs, 64 bit seçimlik döngüsü 7847 → 5065 µs.
2. İlk deyimde tanımlanan ve tekrar yazılmayan yerel tam32 indis,
   mevcut doğrusal aralık hesabına katılır. Değişmez yerel sayının
   pozitif tam32 sabitine bölümü döngü sınırı olabilir. İlk ve son
   indisin kanıtı 64 bitte kalır. İki uçlu yarım tarama 9776 → 1794 µs,
   ardışık çiftler 1795 → 1772 µs. Ters tamamlayanda 13492 → 13421 µs.
   Son iki küçük fark ile bağımsız ligde tersin yavaşlaması nedeniyle
   bu iki işte kararlı süre kazancı iddia etmiyorum.
3. Yerel tam32 indisin ilk değeri ve her ataması aynı pozitif sabitle
   maskelendiğinde erişilen her başlığa bir kez boy > maske sorulur.
   Başlık değişebiliyorsa uygulanmaz. Halkanın her iki okuması ve
   doğrusal yoklamanın her adımı bu kapsama girer. Halka 10114 → 9775 µs,
   k-nükleotit 11454 → 9070 µs. Tekrarda 12485 → 9974 µs.

Aralık ve maske kapıları başarısızsa eski denetimli kopya çalışır.
Yeni kurallar yalnız açık konak birimlerinde etkin. Yeni taşma veya
hızlı matematik bayrağı eklenmedi. Karşılıklı iki sayaç denemesinde
fannkuch 12654 → 12780 ve 13571 → 13715 µs oldu. İki erken başlık
dalı denemesinin üç boydaki hız oranları sırasıyla 0,983 / 0,971 / 0,984
ve 0,971 / 0,977 / 0,963. Bu denemeler geri alındı.
[Kapsam dışında kalan kanıtlar](codex211_yamalar/README.md) ayrı kayıtta.

## Hızlı KEMGU

Floyd–Warshall 32 sütunu vektörle işler, kalan sütunları tek tek bitirir.
96, 192 ve 320'de C/H CPU sırasıyla 1,822×, 3,524× ve 4,281×.
320'de 13 279 → 3102 µs, duvar saati 3,277×. Mandelbrot tek ve çift
satırları `görev_başlat` ile böler. 192, 512 ve 1024'te duvar oranları
1,026×, 1,478× ve 0,967×. İki görev daha çok toplam CPU harcadı
(0,929×, 0,983× ve 0,940×). 1024'te duvar süresi de uzadı.

## Tekrar çalıştırma

Kökten, kurulu tohum ve çalışma zamanı ile aşağıdaki komutlar kullanılabilir.
`TABAN` b8a894750 sürümünden ayrılmış derleyici ikilisinin yoludur.
`lig.py` sayaçlı kopyaların dizinini standart hataya yazar. Son komutta
`DIZIN` bu yoldur. Makine kodu sayımı ARM64 LSE gerektirir.

```sh
make -j2 -f Makefile -f tests/drivers/mk/211-lig.mk calistir_lig211
python3 -B tests/lig211/eslik.py
python3 -B tests/lig211/boz.py "$TABAN"
python3 -B tests/lig211/kapsam.py "$TABAN" build/kemgu
python3 -B tests/lig211/yerli.py "$TABAN" build/codegen
python3 -B tests/lig211/deney.py "$TABAN" build/kemgu agac secim yarim ters halka nukleotit
python3 -B tests/lig211/lig.py > build/lig211.tsv
python3 -B tests/lig211/sicak.py "$DIZIN" agac nukleotit ters
```

Kısa kapıda en küçük boy için Clang 18 -O3 sonrası LLVM bloklarını
195 sayacı sayar. [Tavanlar](../../tests/lig211/tavan.tsv) ilk sayıların
1,2 katının üst 10 000'e yuvarlanmış halidir. Bunlar AArch64 sütunundan
ayrı bir ölçü. Süreye eşik yok. Her programda tek taraflı bir bozma,
ayrıca aynı çıktıyla iki kez vezir araması sınanır. Beş ek döngü,
vektör artığı ve tek satır sayıları, 100000 rastgele eşlik ve 16 panik
öncesi yazma izi de kısa kapıda. SIGABRT işleyicisi izi yazıp 86 ile çıkar.
ASan koşusunda LLVM işlevlerine `sanitize_address` eklenir, çalışma
zamanı da araçlanır. Gölge bellek nedeniyle ASan için 1536 MiB RSS
sınırı kullanılır.
