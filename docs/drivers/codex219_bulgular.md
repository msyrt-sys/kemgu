# Dalga 219 · Döngü kurallarında eşlik
51.309 farklı program dört kipte aynı sonucu verdi.
51.306 normal dönüş Python hesabıyla eşleşti, üç paniğin tam iletisi korundu.
Dokuz kuralın her biri çalıştı ve dokuz tek taraflı bozma yakalandı.
Yeni bir C219 kusuru saptanmadı. x86_64 ölçümü kod üretimiyle sınırlı.

## Önce ve sonra

Lig 680 kural izlerini, rastgele gövdeleri ve panik durumlarını zaten
sınıyordu. Bu deneyde iki bağımsız soru sorduk. Derleyici hızlı yolu
üretti mi? Bu girdide o yol çalıştı mı? Örneğin ilk ortak önek denemesinde
iki işlevde de `cttz` vardı, ama ikinci başlangıç için kanıtlanan aralık
diziyi aşıyordu. Koşulu daha ilerideki başlangıca göre kurunca iki örnekte
de hızlı dal çalıştı. İlerleme kuralında ise bazı sınır örnekleri yavaş
yola düştü. Bunları canlı isabet saymadık.

[Üreteç](../../tests/eslik219/uretec.py) sekiz sayaç tipi, iki yön,
iki adım, tek veya iç içe döngü, iken veya için ve erken dönüşün iki
durumunu çaprazlar. Sayaç `için` döngüsünde de ayrıca ilerler ve hesaba
katılır. Her biçim on değiştirme yolu, on değer tipi ve iki uçla birleşir.
Tamsayılarda alt ve üst uçlar, kesirlilerde ardışık tamsayıların temsil
sınırları kullanılır. Bağımsız Python hesabı tamsayıyı her adımda sarar
ve kesirli32'yi her toplamdan sonra yuvarlar. Küresel durum için
[mevcut oku ve yaz işlevleri](../../test/cg_korpus/cg_bos_deger.kem),
skaler alıcı ve başvuru için [Lig 680 yardımcıları](../../tests/lig680/uretec.py)
kullanılır.

Sayı birimi benzersiz dışa işlev gövdesidir. Ana çarpımda adları
saymadan 51.200 ayrı gövde var. Derleme maliyeti için 256'şar gövde
200 birimde derlendi. Her çağrı yeni bölge ve 1 ile 9 arasındaki
tamsayıları içeren yeni dizi alır. Dönüş değeri ve dokuz göze birlikte
karşılaştırılır. Hedefli ilk tur ayrıca 30 olumlu örnek, 16 sınır örneği
ve üç panik içerir. Panik örnekleri dizi sonunu, sıfıra bölmeyi ve
kaydırma genişliğini ayrı süreçlerde sınar.

## Kural başına kaç program

| Kural | İlk tur canlı | İkinci tur sonu | Üçüncü tur sonu | Açık IR | Kapalı IR | Ayrı x86_64 IR |
|---|---:|---:|---:|---:|---:|---:|
| Şerit D-1680 | 2 | 12 | 12 | 12 | 0 | 0 |
| Maske ağacı D-1629 | 3 | 3 | 13 | 13 | 13 | 13 |
| Kapalı tur | 5125 | 5125 | 5125 | 5125 | 5125 | 5125 |
| Kalan yinelemesi | 5 | 5 | 15 | 15 | 0 | 0 |
| Koşullu yazma | 2 | 12 | 12 | 12 | 0 | 0 |
| İlerleme | 5 | 15 | 15 | 23 | 0 | 0 |
| Kısa kopya | 4 | 4 | 14 | 14 | 0 | 0 |
| Ortak önek | 5 | 5 | 5 | 5 | 0 | 0 |
| Koşullu adım | 2 | 12 | 12 | 12 | 0 | 0 |

Bir program birden fazla kuralı çalıştırabilir. Sayım her kural için
program numarasıyla tekilleştirilir. Ana çarpımda yalnız kapalı tur
isabeti vardı (5120). [Yönlendirilmiş örnekler](../../tests/eslik219/hedef.py)
öbür sekiz kuralı da çalıştırdı. İkinci ve üçüncü turlarda en az
canlı isabete sahip üç kurala onar yeni örnek eklendi. Eşitlikte
üreteçteki kural sırası kullanıldı.

## Kipler ve hedefler

KEMGU `--llvm --tahliye` çıktısı açık -O3, açık -O0, ek gerçekzamanlı
işlevli -O1 ve açık -O1 ASan/UBSan ile bağlandı. Lig 211'deki gibi
LLVM işlevlerine sanitize_address eklendi. C tarafı iki denetleyiciyle
derlendi. Sızıntı denetimi kapalıydı. [Canlı sayaç](../../tests/eslik219/iz.py)
ayrı bir -O0 derlemesindedir. Karşılaştırılan dört çıktıya yazmaz.

Aynı işaretli IR için iki Linux ELF nesnesinde makine alanı ve program
ile kural başına çağrıların adres düzeltme kayıtları karşılaştırılır.
KEMGU'ya ayrıca `--mimari x86_64` verilince hedef x86_64-pc-windows-gnu
olur. ARM64 Linux konağında `acik_konak_mi` hedef üçlüsünün konakla
aynı olmasını ve gerçekzamanlı işlev bulunmamasını ister.
`vek_maske_uret` ve `tur_kapali` bu koşula bağlı değildir. Bu nedenle
gerçekzamanlı ekli kol ve ayrı x86_64 üretimi aynı iki izi korudu.
Bu iki kuralın doğruluğunda bağımsız Python beklentisi özellikle önemlidir.
x86_64 ikilileri çalıştırılmadı. Hız kazancı ölçülmedi.

## Yeniden çalıştırma

Depo kökünde, derleyici ve çalışma zamanı hazırken kısa kapı ve uzun
deney ayrı ayrı çağrılabilir.

```sh
/home/msyrt/sinirli.sh make -j2 -f Makefile -f tests/drivers/mk/219-eslik.mk calistir_eslik219
/home/msyrt/sinirli.sh python3 -B tests/eslik219/kapi.py --uzun
```

[Küçültücü](../../tests/eslik219/kucult.py) tek başına aynı kiple
yinelenen farkta satır kümelerini, ifadeleri ve sabitleri düşürür.
Geçersiz adaylar elenir. Toplu kaynak, çağrı tablosu ve yinelenebilen
küçük örnek build altında ayrı bir fark219 dizininde kalır. Ortak bir
yanlış sonuç yalnız Python beklentisini bozarsa kapı gövdeyi bildirir.
Bu durum iki kip arasında fark oluşturmadığından otomatik küçültülmez.
