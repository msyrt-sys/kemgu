# Dalga 191 · Vektör işlemleri

## Destek sınırı

Koşum talimatı derleyici kaynağını değişiklik kapsamından çıkardı.
Aşağıdakiler `tests/vektor191/islemler.py` ile üretilen kullanıcı işlevleridir.
Çalışan örnek `tests/vektor191/ornek.kem.in` ile birleştirilir. Dilde ayrılmış
ad, yeni yerleşik veya yeni tür kuralı yoktur.

| İşlem | Örnekteki ad | Seçim ve anlam |
|---|---|---|
| Genişletme, daraltma | `genis191`, `dar191`, `kesir191` | Aynı sayıda şeride ayrı ayrı skaler `olarak` uygulanır. E004 kapsamındaki çiftler dışarıda kalır. |
| Yarılar | `vektor_alt`, `vektor_ust`, `vektor_birlestir` | Alt yarı 0'dan başlar. Birleştirmede ilk girdi alttadır. N=2'nin tek şeritli yarısı geçerli vektör değildir. |
| Sabit seçim | `vektor_karistir` | Çıktının her şeridi için kaynak dizini üretim sırasında doğrulanır. Örnek sırayı ters çevirir. |
| Değişken seçim | `vektor_tablo` | 16 baytlık tablodan 16 bağımsız seçim. Dizin 16…255 ise sonuç sıfır. Fiziksel seçim daima 0…15 arasında. |
| Maske | `vektor_maske` | Şerit i, dtam64'ün i. bitidir. Kullanılmayan bitler sıfırdır. |
| Herhangi, hepsi | `vektor_veya_azalt`, `vektor_ve_azalt` | Mevcut yerleşikler sırasıyla en az bir ve bütün şeritleri sınar. |
| Bit sayısı | `vektor_bit_say` | Maskenin doğru şeritlerini 1 olarak toplar. En çok 64 olduğundan dtam8 taşmaz. |

## Derleyici bulguları

Örnekleri tek tek bir `.kem` dosyasına yazıp `build/kemgu --check` ve
`build/kemgu --llvm` ile sınamak yeterlidir.

**C191-001.** Dört şeridin işaretli genişletmesi için beklenen sonuç
her şeridin skaler dönüşümüdür. Derleyici E002 ile reddediyor (DT-TIP-003).

```kemgu
işlev dene(a: vektör<tam32, 4>) -> vektör<tam64, 4> {
    ver a olarak vektör<tam64, 4>;
}
```

**C191-002.** Kullanıcı tanımı olmadan tablo çağrısı T002 veriyor.
İşlev tanımı eklendiğinde aynı adla derleniyor.

```kemgu
işlev dene(a: vektör<dtam8, 16>) -> vektör<dtam8, 16> {
    ver vektor_tablo(a, a);
}
```

**C191-003.** Kullanıcı tanımı olmadan `vektor_maske` ve
`vektor_bit_say` T002 veriyor. Aynı girdiyi alan `vektor_ve_azalt` ve
`vektor_veya_azalt` iki kipte de kabul ediliyor.

```kemgu
işlev dene(a: vektör<mantıksal, 16>) -> dtam64 {
    ver vektor_maske(a);
}
```

**C191-004.** Alt yarı, üst yarı, birleştirme ve sabit seçim adları
tanımsız (T002). Örnekte dizinlerin tamamı sabit. Değişken dizin
yazınca ad çözümlemesinde kalınması, sabitlik kuralının kanıtı olamaz.

```kemgu
işlev dene(a: vektör<tam32, 4>) -> vektör<tam32, 4> {
    ver vektor_karistir(a, 3, 2, 1, 0);
}
```

Bu kayıtlar görevde istenen destekle bugünkü dil arasındaki farkı gösterir.
`python3 -B tests/vektor191/yerlesik.py` başvuru işlevlerini eklemeden
12 programı iki kipte dener. Bu tabanda üç E002, yedi T002 ve iki kabul
nedeniyle çıkış 1 verir. İşlev sınaması bu eksikleri kapatmaz.

## Tekrarlama

Depo kökünde kısa kapı ve ayrı ölçümler aşağıdaki komutlarla çalışır.
Kök Makefile değişmedi. Sürücü alt yapımı kapıyı konak grubunda çağırır.

```sh
make -j2 -f Makefile -f tests/drivers/mk/191-vektor.mk calistir_vektor191
taskset -c 0 python3 -B tests/vektor191/kapi.py --olc
make -j2 build/bm_x86_start.o
python3 -B tests/vektor191/konuk.py
```

### Doğruluk

KEMGU girdiyi ve sonucu sınır denetimli vektör erişimleriyle taşır.
C tarafı `runtime/kdl_dizi.inc` yerleşimine uygun, büyümeyen diziler verir.
Her iki optimizasyon düzeyi aynı 191 tohumundan başlar. Her şekil için
100.000 rastgele vektör ve ayrıca uç değerler kullanılır.

| İşlem | Şekil | Kâhinin ayırt ettiği durum |
|---|---:|---|
| Dönüşüm | 486 | 10 sayısal türden farklı bir türe geçişte 90 sıralı çiftten 9 E004 çifti çıkar. Kalan 81 çift, altı şerit sayısında sınanır. |
| Sabit seçim | 66 | Mantıksal dahil 11 tür ve 2…64 şerit. Son şerit iki kez seçilir. 55 şekilde yarılar yer değiştirilip birleştirilir. |
| Maske | 6 | Boş, dolu ve her tek bitli maske dahil. Bit dizisi, doğru sayısı, herhangi ve hepsi ayrı kontrol edilir. |
| Bayt tablosu | 1 | Her konumda tüm 256 dizin, geçerli aralıkta rastgele seçim ve karışık aralıkta sıfırlama. |

Toplam 559 şekil ve kip başına 55.900.000 rastgele vektör. Tamsayı
daraltmada alt bitler, kesirli dönüşümde hedef sınırları ve NaN ayrıca
denetlenir. C kâhini aralık dışı kesirliyi doğrudan tamsayıya çevirmez.
Tüm şeritleri sabit seçen tabloda dinamik değer hiçbir zaman şerit dizini
olmaz. `sabitsüre` için ölçüm, mevcut retlerle sınırlıdır.

`tip.py` içindeki 11 olumlu/bozuk çift hem `--check` hem `--llvm` için
çıkış ve tanı kodlarını sınar. Üreteçteki dört dizin reddi ayrıdır.
Şerit ve kaydırma için negatif ve üst sınıra eşit girdiler -O0 ve -O2
ile beklenen panik metnini üretir.

### Makine kodu

Clang 18.1.3, -O2, Linux ELF hedefleri. KEMGU IR hedefi ayrıca
`--mimari` ile seçilir. Sayılar dönüş komutu dışındaki komutlardır.
Ölçüm her gövdede dal ya da çağrı gördüğünde hata verir.

| Örnek | ARM64 | x86_64 |
|---|---:|---:|
| tam32 → tam64, dört şerit | 2 | 7 |
| dtam32 → tam8, dört şerit | 8 | 3 |
| kesirli32 → tam32, dört şerit | 1 | 36 |
| Alt / üst yarı | 0 / 9 | 0 / 1 |
| Birleştirme | 1 | 1 |
| Ters sıra | 4 | 15 |
| Bayt tablosu | 63 | 112 |
| Maske | 15 | 18 |
| Doğru şerit sayısı | 20 | 27 |

Alt yarı çağrı sözleşmesinde zaten sonuç yazmacındadır. ARM64'te
genişletme `sshll` ve `sshll2` ile biter. Tablo ve maske döngüsüz
olsa da birkaç komut hedefini karşılamaz.

### ARM64 hız ölçümü

CPU 0, clang -O2. İki program aynı 1.048.515 baytlık UTF-8 girdisini
16 kez işler. Yedi turun ortancası alınır, ilk çalışan taraf her turda
değişir. MB bir milyon bayttır. Girdi ve tablo kurma süreye girmez.
Oran KEMGU veriminin elle yazılmış NEON C verimine bölümüdür.

| İş | KEMGU MB/sn | SIMD C MB/sn | Oran |
|---|---:|---:|---:|
| A baytı sayma | 24.847,8 | 28.799,4 | %86,3 |
| UTF-8 kod noktası sayma | 20.415,1 | 19.049,4 | %107,2 |
| JSON kaçış gerektiren baytları sayma | 12.674,2 | 13.096,4 | %96,8 |
| Boşlukları sırayı koruyarak süzme | 1.758,4 | 5.101,6 | %34,5 |

İlk üç işlemde iki taraf da 64 baytlık ana bloklar kullanır. UTF-8
sayımı geçerli girdi varsayar. JSON deneyi bir dize içindeki kaçışları
sayar. Süzmede iki taraf 16 baytlık bloklarla çalışır. C doğrudan
`vqtbl1q_u8` kullanır. KEMGU aynı boşluk maskesini 1, 2, 4 ve 8 şeritlik
sabit seçimleri yöneten bir tabloya çevirir. Her iki tablonun boyu
1 MiB'dir. Süzme %80 hedefinin altındadır. Rakamlar paylaşımlı
makinede tek veri kümesine aittir.

Süre ölçümünden önce beş desen ve 0…512 baytlık bütün uzunluklar
skaler kâhinle karşılaştırılır. Süzmede 65.536 maskenin çıktısı uzunluk
ve içerik bakımından sınanır. Çıkışın geçerli kısmı dönen uzunlukla
belirlenir. Girdinin boyundan sonra kalan ilk baytın değişmediği de sınanır.

### x86_64 çalıştırma kanıtı

Konakta `qemu-x86_64` yoktu. `konuk.py` aynı matrisi
`qemu-system-x86_64` altında TCG ile çalıştırdı. Disk ve ağ aygıtı
eklenmedi. Mevcut PVH girişi ile `tests/altin/x86.S` kullanıldı.
Konuk C kâhini libc gerektirmez. Herhangi bir sapma sonuç kodunu 1 yapar.
Başarıda 42 döner ve QEMU çıkışı 85 olur.

| Kip | ARM64 yerli | x86_64 konuk | Konuk süresi |
|---|---|---|---:|
| -O0 | geçti | 85 | 221,28 sn |
| -O2 | geçti | 85 | 195,41 sn |

Süreler yalnız QEMU içindir. Derleme dahil iki konuk koşusu 426 saniye
sürdü. Bu deney kısa kapıdan ayrıdır. Ayrı bir küçük konukta tablonun
15. seçiminde 14 ile karşılaştırma yapılınca çıkış 3, doğru sürümde 85
ölçüldü. ARM64 üzerinde C kâhini ve tarama örnekleri ayrıca
`-O1 -fsanitize=address,undefined -fno-sanitize-recover=all` ile geçti.
