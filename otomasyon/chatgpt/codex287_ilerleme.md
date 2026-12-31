# Dalga 287 · Yerel koşum

31 Aralık, TSİ. Dal codex/dalga287, taban h0/k121 (5864f59f7),
görev 215b5d9b3. ARM64 Linux, Clang ve LLVM 18.1.3. Elle üretilen
programları sinirli.sh içinde çalıştırdım. En çok -j2 ve tek QEMU.

## 1. Makine kodu · 05.14–05.21

[İki hedefin dökümü](../../docs/drivers/codex287_dokum.md). Geçici
x86_64 Linux konaklı üreticide tarama IR farkı yalnız triple satırı.
`make -j2 test_secili TABAN=h0/k121` çıkış 0. Belge kapısı 9/9,
BELGE15 QEMU 8 kaynak ve 178 komut, üretilen 65 dosya güncel.
Küçük tur sayısı 123'ü önce tohum sanmıştım. tools/hiz/olc.py'deki
24 ile 3.500 turda bağımsız toplam, KEMGU ve C 12.751.000.

## 2. Beş tarama · 05.16–05.21

İlk kapının derleme ve QEMU süresinde ayrı dizinde hazırlandı.
Beş iş × (2.048 girdi × 6 başlangıç + 1 uzun girdi) her birinde
-O0, -O2 ve -O3'te C ile eşleşti. LF 10→11, son rakam 57→56,
ters bölü 92→91, bölü 47→46, boşluk 32→31 tek tek değişince
-O2'de derlendiler ve sırayla 10, 11, 12, 13, 14 ile düştüler.
Başlangıç ARM64 adetleri 46.099, 41.233, 44.312, 33.809, 34.960.
Seçicinin ön izlemesi yeni tests/tarama287 yollarına test_tumu
verdi. Paralel koşum eki gereği bu seçim çalıştırılmadı.

## 3. Genel kural · 05.21–05.23

Aynı ad için boy sorusu da varsa açık konak döngüsünün önbellek
dalına mevcut !905 ipucu ekleniyor. [ARM64](../../docs/drivers/codex287_arm.tsv)
tarama %8,91, JSON %7,22, yol %12,12 daha az komut. Yalnız !prof
kaldırılmış derleyiciyi eski tohumdan kurdum. Kâhin geçti, altı
sayım da tabana döndü. [x86](../../docs/drivers/codex287_mca.tsv)
iki konak üreticisi ile ölçüldü. İki örnekte mimariler arasındaki
tek IR farkı triple. [Lig](../../docs/drivers/codex287_lig.tsv)
34 × 3 çıktı ve ARM64 komut eşliği, aynı kaynakta birebir LLVM.
Ölçümde eski kurucunun LLVM çıktısından hızlı bağlanan -O0 aday
kullanıldı. Seçici selfhost/* için test_tumu verdi, başlatılmadı.

## 4. Dal kararı · 05.22–05.24

[Üç Clang düzeni](../../docs/drivers/codex287_dal.tsv) aynı IR ve
çıktılarla karşılaştırıldı. Dalsız dönüşümü zorlamak taramada ARM
komutlarını %26,39 artırdı. Dalları koruyan deney sözcükte ARM'de
%18,31 düşüş, x86'da iki yükte 27→32 verdi. İki hedefte en az
%3 düşüş ve başka işte artış yok koşulunu genel bir bayrak değişimi
karşılamadı. Seçici test_tumu, yalnız bölüm deneyi koşuldu.

## 5. Derleme maliyeti · 05.26–05.27

Eski kurucu ve LTO yapımı 05.26.28'de tamamlandı. Son üreticinin
lig IR'si ve altı işin sayımları -O0 adayınkilerle birebir aynı.
[Maliyet](../../docs/drivers/codex287_maliyet.tsv) CPU 18'de lig ve
derleyici için yedi tekrar, CPU 17'de beş tarama için 4 × 15 tekrar.
En kısa öz derleme IR süresi 442,22→454,31 ms (+%2,73).
Beş tarama LLVM 1,928→1,945 ms, nesne 25,398→25,404 ms.
İlk nesne serisindeki +%14,53 sonraki üç seride tekrarlanmadı.
Derleyici +64 B, beş işin IR'si +645 B. Seçici test_tumu, koşulmadı.

## 6. Komut kapısı · 05.24–05.28

Son derleyici ile kapi.py 1,65 sn. 12 tavan, -O0/-O2/-O3'te
61.445'er eşlik, üç ikiz, iki çıplak hedef ve iki kapalı niteleyici.
Tavanları mimari başına birer komut indirince yalnız hedeflenen
altı satır kırmızı oldu. Tohumdan kurulan ipucusuz bozma geçerli
LLVM ve doğru çıktı verdi. Yapı kapısı ve ondan bağımsız ARM64'te
iki, x86_64'te beş komut sınaması düştü. Make ve kayıt sonucu aşağıda.

## Ek havuz 2 · 05.25–05.27

Adayın C'ye göre ARM64 komut oranında en gerideki üç iş JSON,
sayı ve tarama. İki ve dört açma denendi. İlk ölçücü dış döngü de
açılınca iki başlık bulup durdu. Bütün iç kopyaları ayrı dolaşarak
yeniden ölçtüm. Dörtlü açma %11,21, %3,57 ve %4,08 artış verdi.
Hiçbir açma isteği ürüne girmedi. LTO ve -O0 üreticilerinin deney
tabloları eşleşti. Seçici test_tumu, koşulmadı.

## Ek havuz 3 · 05.25–05.28

Açmayı kapatınca üç iş de aynı kaldı. Dallı ikili açma sayıda
%16,14 azalırken JSON'da %6,24 arttı. Kalıcı değişiklik yok.
Son üreticiyle dallı/dalsız ve iki ek tur yeniden üretildi, tablolar
birebir aynı. Ayrıca hiz172'nin 22 işinden 18'inde IR aynı. Kalan
dördünde 123 tur × 11 ve 24 tohumları bağımsız kâhinle eşleşti.
Birleştir, dosya ve JSON'da ARM64 komutları eşit. Tarama 62.948→57.344
ve 62.912→57.311. Seçici test_tumu, koşulmadı.
