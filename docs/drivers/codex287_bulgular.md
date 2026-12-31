# Dalga 287 · Metin taramasında dal yerleşimi
ARM64'te tarama %8,91, JSON dizgisi %7,22 ve yol ayırma %12,12 daha az komut yürüttü.
x86_64 taramasında rakam yolu 15 komuttan 13'e indi. Donanım süresi ölçülmedi.
34 lig işinin üç boyunda çıktı ve ARM64 komut sayısı değişmedi.
Boy ve indis denetimleri korundu. Öz derlemenin IR üretimi %2,73 uzadı.

## 1. C ile fark

[İki mimarinin komut dökümü](codex287_dokum.md) tarama iç döngüsünün
başlangıç durumunu gösteriyor. C'nin iki rakamı x86_64'te 16 komut,
KEMGU'nun iki rakamı önce 30, sonra 26. C'de sınır denetimi kapalı.
KEMGU'da indis eksi olabilir. İşaretsiz karşılaştırma her okumada
yerinde kalıyor. Kazanç, LLVM'nin rakam yolundaki iki koşulsuz
atlamayı kaldırmasından geliyor. Bedeli, virgül kolunda bir ek atlama.
Rakam/virgül için ARM64 13/10 → 11/11, x86_64 15/12 → 13/13.
İç döngüde rakam payı üçte biri geçince bu yerleşim komut sayısını
düşürür. Virgül ağırlıklı girdide tersine dönebilir.

[Makine kodu ve llvm-mca](codex287_mca.tsv) tablosunda T taban,
K yeni üretici, C karşılık. Clang 18.1.3, `--target=x86_64-linux-gnu
-O2 -S`. x86 konaklı üreticide iki girdinin de yerli üretimle farkı
yalnız hedef üçlüsü. Ölçücü iç döngünün başlığına geri dönen yollar
arasında önce en çok yükü, sonra en çok komutu olanı seçiyor. Bir
turun birden fazla bayt işlediği yerde yük sayısı ayrıca verildi.
Bu yapısal üst sınır her dal birleşiminin gerçekleştiğini göstermez.

| x86_64 tarama | Yük | Komut | znver3 | skylake |
|---|---:|---:|---:|---:|
| C | 2 | 17 | 3,2 | 2,8 |
| T | 1 | 15 | 2,8 | 2,5 |
| K | 1 | 13 | 2,5 | 2,2 |

C'nin en uzun izi virgül ve rakam içerir. Son iki sütun llvm-mca'nın
100 tekrar için bildirdiği Block RThroughput, iz başına çevrim.
Dalların yönü, veri önbelleği ve gerçek işlemci süresi ölçülmedi.
Önceki PC süre oranının kapandığı sonucu çıkarılamaz.

## 2. Beş gerçek döngü

[Kaynaklar](../../tests/tarama287/ornek.kem.in) satır uzunluklarını
katlar, ondalık dizileri toplar, JSON dizgisinin kaçışsız kapanışını
bulur, yol bileşenlerini ayrı ayrı katlar ve sözcükleri sayar.
JSON işi dizgi sınırı bulur, bütün JSON dilini doğrulamaz.
[C karşılıklarında](../../tests/tarama287/karsilik.c) aritmetik
işaretsiz 32 bitte sarar. Bayt işareti her iki hedefte de açıktır.
[Kâhin](../../tests/tarama287/kahin.c) boş metin, NUL, negatif ve
sonrası indis, UTF-8, kaçış, taşma ve rastgele baytları sınar.

| İş | ARM64 C | T | K | Düşüş | x86_64 T → K / yük sayısı |
|---|---:|---:|---:|---:|---|
| Satır | 49.940 | 46.099 | 46.099 | %0 | 32 → 30 / 2 |
| Sayı | 32.400 | 41.233 | 41.233 | %0 | 16 → 16 / 1 |
| JSON | 29.203 | 44.312 | 41.111 | %7,22 | 21 → 18 / 1 |
| Yol | 30.992 | 33.809 | 29.713 | %12,12 | 17 → 16 / 1 |
| Sözcük | 29.583 | 34.960 | 34.960 | %0 | 28 → 27 / 2 |
| Tarama | 1.354.559 | 1.790.559 | 1.631.059 | %8,91 | 15 → 13 / 1 |

[ARM64 sayacı](../../tests/tarama287/olc.py) her temel blok girişine
blok uzunluğunu ekler, x16, x17 ve NZCV korunur. Sayaca eklenen
komutlar ve bağlı dış yordamlar sayılmaz. İlk beş satırda her birim
128 kez yinelenir. Son satır 3.500 tur ve tohum 24 ile main dahil
tüm yerel kodu sayar. [Ham sonuçlar](codex287_arm.tsv) bozmayı da
içeriyor. ARM64 yol ayırmada en uzun tek tur 12 → 13 olmasına rağmen
ölçülen metinde daha sık kullanılan bileşen kolu kısaldı.

## 3. Genel kural

[Üretici](../../selfhost/codegen.kem) daha önce sayaç bağladığı
bir metin için aynı işlevde boy ve bayt sorgusu görmüşse döngüdeki
okumada önbellek isabetine mevcut !905 ağırlığını veriyor. Bu bir
yerleşim ipucu. Boy sorgusunun okumadan önce çalışması gerekmiyor.
Ölçülmemiş boyda eski NUL araması, ölçülmüş boyda geçersiz konuma
sıfır dönüşü ve negatif boy tuzağı duruyor. İki yardımcı aynı
üretim işlevinden çıkıyor. Farkları simge ve dal ağırlığı.
Yeni taşma varsayımı yok. Yalnız baytla ilerleyen tarama, döngüsüz
çağrı, çıplak hedef, gizli değer veya gerçek zaman niteleyicisi olan
birim kapsam dışında. [C287-001](codex287_yamalar/README.md) başka
ayırıcı ve hesapla küçük bir örnek veriyor.

[Lig](codex287_lig.tsv) için lig217 kaynaklarını birleştirip her
iki üreticiye verdim. LLVM bayt bayt aynı. Clang -O3 ve
-ffp-contract=off altında her işin üç boyu aynı çıktı uzunluğu ve
karmasını verdi. 102 dinamik komut farkı sıfır. Bu lig doğrudan
metin_bayt kullanmıyor. Bu nedenle ayrıca hiz172'nin 22 işini
karşılaştırdım. 18 IR aynı kaldı, diğer dördünde iki tohumla komut
artışı olmadı. Tüm lig için süre eşitliği iddiası yok.

## 4. Dal seçimi

[Deneyde](codex287_dal.tsv) yalnız Clang'ın koşullu seçim eşikleri ve
erken dönüşümü değişti. Ölçüt, aynı girdide ARM64 dinamik komutlarının
ve x86_64'te yük başına uzun yolun en az %3 azalması, başka bir işte
artış olmaması. Dalsızlaştırma her iki hesabı da yürütür. Tarama
ve yolda ARM64 maliyetini %26,39 ve %23,26 artırdı. Dalları korumak
satır ve sayıda iki ölçüyü de iyileştirdi, sözcükte x86 maliyetini
27/2'den 32/2'ye çıkardı. JSON'daki erken çıkış kaldı. Genel bir
bayrak eklenmedi. Ayırıcı dağılımını bilmeden kullanıcı koşuluna
ağırlık vermedim. Yalnız önbellek dalı işaretlendi.

## 5. Derleme bedeli

[Maliyet tablosunda](codex287_maliyet.tsv) seri 0 mevcut lig276
aracıyla CPU 18'de bir ısınma ve yedi dönüşümlü ölçümün en küçüğü.
Lig LLVM 9,61 → 8,98 ms, bağlama dahil 872,16 → 854,29 ms.
Aynı IR için bu süre farkını ürün kazancı saymadım.
Derleyicinin kendisinde LLVM 442,22 → 454,31 ms, ikili +64 bayt.
Seri 1–4 CPU 17'de her biri 15 ölçümün en küçüğü. Beş taramanın
IR boyu 19.244 → 19.889 bayt, nesne boyu iki kolda da 1.680 bayt.
En kısa LLVM 1,928 → 1,945 ms, nesne 25,398 → 25,404 ms.
İlk nesne serisi %14,53 uzadı. Diğer üçünde fark %3'ün altında.

## 6. Koruma ve kalanlar

[Kapı](../../tests/tarama287/kapi.py) aynı konak IR'sinden her iki
Linux hedefi için makine kodu üretir. Tavanlar Clang 18'in açma
sayısına ve döngü başlığı yorumlarına bağlıdır. Farklı bir Clang
sürümünde yeni dökümle karşılaştırmak gerekir. [Kaynak bozması](../../tests/tarama287/boz.py)
yalnız ipucunu kaldırınca çıktı eşliği korunur. Yapı denetimi ve
yedi komut tavanı kırmızıya döner.

C'ye göre komut oranında gerideki üç iş JSON, sayı ve tarama.
[İkinci turda](codex287_tur2.tsv) ikili açma JSON'u %6,24,
dörtlü açma üç işi %3,57–11,21 uzattı. [Üçüncü turda](codex287_tur3.tsv)
açmayı kapatmak adetleri değiştirmedi. Dallı ikili açma sayıda
%16,14 düşüş verdi, JSON'da %6,24 artış kaldı. Deney bayrakları
yalnız [ölçüm aracında](../../tests/tarama287/turlar.py).

## Tekrar

TABAN görev öncesinde saklanan build/kemgu kopyasıdır. X_TABAN ve
X_ADAY için build altındaki geçici codegen.kem kopyasında konak
içe aktarımını konak.kem.in içindeki iki işlevin gövdesiyle değiştirin.
Yer tutucular x86_64 ve x86_64-unknown-linux-gnu. Bu kopyayı
build/kurucu --llvm --tahliye ile üretip ARM64'te clang -O0 ve
build/kdl_runtime.o ile bağladım. Geçici konak dosyası depoya girmedi.

```sh
s=/home/msyrt/sinirli.sh
"$s" make -j2 build/kemgu build/kdl_runtime.o
"$s" python3 -B tests/tarama287/olc.py "$TABAN"
"$s" python3 -B tests/tarama287/olc.py build/kemgu
"$s" python3 -B tests/tarama287/dokum.py "$X_TABAN" "$X_ADAY"
"$s" taskset -c 17 python3 -B tests/tarama287/maliyet.py "$TABAN" build/kemgu
"$s" taskset -c 18 python3 -B tests/lig276/maliyet.py "$TABAN" build/kemgu
for i in 1 2 3; do "$s" python3 -B tests/tarama287/turlar.py build/kemgu "$i"; done
"$s" python3 -B tests/tarama287/boz.py
"$s" make -j2 -f Makefile -f tests/drivers/Makefile.drivers calistir_tarama287
```

[İlerleme ve kapılar](../../otomasyon/chatgpt/codex287_ilerleme.md)
ile [belge envanteri](codex287_belgeler.tsv).
