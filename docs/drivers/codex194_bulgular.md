# Dalga 194 · Vektör yerleşikleri

## Ad ve anlam

Dalga 191'in adları korundu. Yeni adlar yalnız tanımsız bir çağrıda
yerleşik olarak çözülür. Kullanıcı işlevi ve yerel kapanış önceliklidir.
İki mantıksal indirgeme zaten vardı.

| İşlem | Adın gerekçesi ve davranış |
|---|---|
| `v olarak vektör<U, N>` | Skaler yazım aynı kaldı. Şerit sayısı değişmez. Genişletmede kaynak işareti, daraltmada alt bitler korunur. Kesirli sayı tamsayıya dönüşürken sıfıra doğru kesilir, sınıra doyar, NaN sıfır verir. Skaler E004 çiftleri yasaktır. |
| `vektor_alt(v)`, `vektor_ust(v)` | Alt ve üst, dizin sırasını gösterir. En az dört şerit gerekir. |
| `vektor_birlestir(a, b)` | Eş tipte iki yarıdan önce a'yı sonra b'yi alır. En çok 64 şerit üretir. |
| `vektor_karistir(v, …)` | Sabit sıralama için çıktı başına bir tamsayı literali gerekir. Tekrar serbesttir. Her dizin 0…N−1 aralığındadır. |
| `vektor_tablo(t, d)` | Değişken seçimde t, 16 baytlık tablodur. d'nin 16…255 değerleri sıfır verir. İki girdi de `vektör<dtam8, 16>` türündedir. |
| `vektor_maske(m)` | Şerit i, `dtam64` sonucunun i numaralı bitidir. Üst bitler sıfırdır. |
| `vektor_veya_azalt(m)`, `vektor_ve_azalt(m)` | Mevcut adlar mantıksal işlemi belirtir. Sırasıyla herhangi bir şeridi ve tüm şeritleri sınar. |
| `vektor_bit_say(m)` | Doğru şeritleri sayar, 0…64 aralığında `tam32` verir. |

ARM64'te tabloyu `tbl` seçer. x86_64'te `paddusb` her dizine doyarak
112 ekler. 112, 128−16 olduğundan 0…15'in düşük dört biti korunur.
Diğer dizinlerin üst biti 1 olur ve `pshufb` o konuma sıfır yazar.
Bu işlem x86_64'te SSSE3 gerektirir. Çalışırken işlemci seçimi yoktur.
Her iki hedef küçük uçludur. Yeni işlemler dizi adresi hesaplamaz.

## Kanıt

`tests/vektor191/kahin.c` değişmedi. Test girdileri ve sonuçları sınır
denetimli `vektor_yukle` ve `vektor_sakla` ile taşınıyor. Altı şerit
sayısında 486 sayısal dönüşüm, 66 seçim, altı maske ve bir tablo sınandı.
Seçimlerin 55'inde iki yarı yer değiştirdi. Her kipte 55.900.000 rastgele
vektörün yanında uç değerler, tek bitler ve her konumda 256 tablo dizini
kullanıldı. 42 tek değişiklikli ret çifti iki derleyici kipinde doğrulandı.

| Hedef | -O0 | -O2 |
|---|---|---|
| ARM64 yerli | geçti | geçti |
| x86_64 IR ve nesne | geçti | geçti |
| x86_64 QEMU TCG, CPU max | çıkış 85, 169,13 sn | çıkış 85, 173,28 sn |

Konukta başarı 42, QEMU çıkışı 2 × 42 + 1. Konuk için qemu-user
bulunmadığından ağsız ve disksiz sistem emülatörü kullanıldı.
ARM64'te C kâhini ve dört tarama -O1 ile ASan ve UBSan altında da geçti.

## Komut sayısı

Clang 18, -O2, Linux ELF, dönüş hariç. Her iki hedefte de 13 işlev
denetlendi. Dal veya çağrı sayacı, döngüye açılan gövdeyi reddeder.

| İşlem | ARM64 | x86_64 |
|---|---:|---:|
| Dört şerit tam32 → tam64 | 2 | 7 |
| Dört şerit dtam32 → tam8 | 1 | 3 |
| Dört şerit kesirli32 → tam32 | 1 | 36 |
| Alt / üst yarı | 0 / 1 | 0 / 1 |
| Birleştirme / ters sıra | 1 / 2 | 1 / 11 |
| Bayt tablosu | 1 | 2 |
| Eşitlikten tamsayı maskesi | 8 | 2 |
| Hazır mantıksal vektörden maske | 14 | 10 |
| Doğru şerit sayısı | 11 | 27 |
| Hepsi / herhangi | 11 / 11 | 11 / 8 |

**C194-001.** Hazır maskeyi paketlemede birkaç komut hedefi açık.
Dalga 191'de 15 / 18 olan gövde şimdi 14 / 10 komut. Mantıksal vektör
16 adet 32 bit şerit olarak dört yazmaçta geliyor. Karşılaştırmanın hemen
ardından çağrıldığında derleyici ara genişletmeyi kaldırabiliyor.
Aşağıdaki işlevler sırasıyla `maske194` ve `esit194` ölçümlerini üretir.

```kemgu
işlev hazir(m: vektör<mantıksal, 16>) -> dtam64 { ver vektor_maske(m); }
işlev karsilastir(a: vektör<dtam8, 16>, b: vektör<dtam8, 16>) -> dtam64 {
    ver vektor_maske(vektor_esit(a, b));
}
```

## ARM64 taramaları

CPU 0, -O2, 1.048.515 bayt, tur başına 16 geçiş, yedi turun ortancası.
Aynı veri ve aynı dizin tablosu kullanıldı. MB bir milyon bayttır.

| İş | KEMGU MB/sn | SIMD C MB/sn | KEMGU / C |
|---|---:|---:|---:|
| Bayt sayma | 28.079,0 | 30.692,9 | %91,5 |
| Süzme | 5.778,7 | 5.045,8 | %114,5 |
| UTF-8 kod noktası | 20.994,3 | 19.479,1 | %107,8 |
| JSON kaçışı | 12.456,9 | 12.913,2 | %96,5 |

Bayt sayacı tek yüklemede 64 bayt alır ve yarılara bölerek işler.
Süzme 65.536 olası boşluk maskesinin her birinde sırayı ve uzunluğu
korudu. UTF-8 girdisinin geçerli olduğu varsayılıyor. JSON deneyi dize
içinde kaçış gerektiren baytları sayıyor. Oranlar paylaşımlı makinede
tek veri kümesine ait. Süre ölçümü kısa kapının dışındadır.

## Tekrarlama

```sh
make -j2 -f Makefile -f tests/drivers/mk/194-vektor.mk calistir_vektor194
taskset -c 0 python3 -B tests/vektor191/kapi.py --olc
make -j2 build/bm_x86_start.o
python3 -B tests/vektor191/konuk.py
```

## C194-002 · İki altın kapıda eski dönüşüm beklentisi

`test/check_korpus/tc166_04_vektor_donusum_red.kem` içinde dört dönüşüm
birlikte sınanıyor. Aşağıdaki iki komut aynı dosyayı reddediyor.

```sh
build/kemgu --check test/check_korpus/tc166_04_vektor_donusum_red.kem
build/kemgu --checkdump test/check_korpus/tc166_04_vektor_donusum_red.kem
```

| Konum | Dönüşüm | Taban | Dalga 194 |
|---|---|---|---|
| 2:55 | vektörden skalere | E002 | E002 |
| 3:47 | skalerden vektöre | E002 | E002 |
| 4:68 | dört tam32 → dört tam64 | E002 | kabul |
| 5:70 | dört kesirli32 → dört tam32 | E002 | kabul |

Son iki satır Dalga 194'ün özellikle istediği geçerli işlemlerdir.
`calistir_altin_cikti` 4.545 satırda ve `calistir_altin_sonuc` 4.018
satırda yalnız bu girdide fark bildirdi. Mevcut korpus ve bu iki eski
beklenti kapsam dışında kaldı. Yalnız yeni `cg_vek194_temel.kem` için
iki çıktı ve üç sonuç satırı eklendi. Entegrasyonda eski ret örneğinin
ve altın satırlarının birlikte değerlendirilmesi gerekiyor.
