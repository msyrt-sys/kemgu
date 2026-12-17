# Konukta LLVM metninden x86_64 ELF'e

## Karar

Küçük doğrusal tamsayı programlarında LLVM metninden doğrudan ELF
üretmek uygulanabilir. Konuk zaten LLVM metni üretiyor. Ayrı bir
assembler ve bağlayıcı yolunda bu metni önce x86 komutlarına
çevirmek, sonra nesne dosyasındaki simge ve adresleri çözmek gerekir.

| Örnek | Kaynak B | LLVM B | x86 assembly B | ELF nesnesi B | Yer değiştirme sayısı |
| --- | ---: | ---: | ---: | ---: | ---: |
| kat | 91 | 6.785 | 2.117 | 1.464 | 6 |
| art | 84 | 6.742 | 2.096 | 1.464 | 6 |
| az | 86 | 6.763 | 2.112 | 1.464 | 6 |

Örnekler [QEMU kapısında](../../tests/qemu/dalga54_elf.py).
Assembly ve nesne boyları Spark'ta, `build/codegen --llvm --mimari
x86_64-none` çıktısını Clang 18 ile `-target x86_64-unknown-none-elf
-O0 -S -x ir`, ardından aynı hedefle `-c` kullanarak ölçüldü.
`llvm-readelf -r` ile x86_64 yer değiştirmeleri sayıldı. Nesne
dosyası tek başına çalışmaz. Doğrudan yolun ELF'i sayfa hizalı
tek salt okunur ve yürütülebilir bölüm taşır.

## Deneyin sınırı

[Konuk aracı](../../test/kullanici/parcalar/ir_elf.kem) girdi olarak
en çok 64 KiB kabul eder. Bir tam32 parametreli yardımcı işlev,
bir sabit argümanla onu çağıran main ve bölüm başına en çok 64
toplama, çıkarma veya çarpma işlemi desteklenir. Her işlem bir
önceki sonuçla negatif olmayan bir tam32 sabiti kullanır. Bellek
ayırmayan bu kalıpta bölge çağrıları elenir. Başka bir SSA kaydı,
bilinmeyen çağrı veya yarım gövde reddedilir. Araç yalnız bu deneyin
ürettiği güvenilir IR içindir. Bildirimleri ve türleri genel olarak
doğrulamaz. Genel programlar için dallanma, kayıt tahsisi ve çalışma
zamanı bağlama gereksinimleri açıktır.

## Tekrar üretim

```sh
make -f tests/drivers/Makefile.drivers dalga54-elf
```

Kâhin konuğa yalnız kaynakları, olumsuz fikstürleri ve iki aracı
verir. Konukta örneğin `/ev/bin/kemgu.elf --llvm /ev/veri/kat.kem >
/ev/kat.ll`, ardından `calistir /ev/bin/ir.elf /ev/kat.ll /ev/kat.elf`
ve `calistir /ev/kat.elf` çalışır. Çıktı yolu yeni olmalıdır.
Bu araç dağıtım imajına eklenmez.

| Örnek | ELF B | Çıkış | Konuk heap üst noktası B | C / self-host tık |
| --- | ---: | ---: | ---: | ---: |
| kat | 4.142 | 42 | 139.392 | 5 / 3 |
| art | 4.131 | 12 | 139.392 | 4 / 3 |
| az | 4.137 | 45 | 139.392 | 4 / 4 |

Bu süreler tek çalıştırmadaki IR okuma, çeviri ve ELF yazma
adımını kapsar. Bir tık 10 ms. Çekirdek ELF yükleyicisi ve komut
girişi dahil değildir. Konuk kapandıktan sonra konak FAT'tan IR
baytlarını karşılaştırır ve ELF başlıkları ile bölüm izinlerini doğrular.

## Konukta derleme süresi ve bellek

[Dalga 53](dalga53_oz_barindirma.md) ile aynı iki kaynak ve aynı
`--llvm` yolu ölçüldü. IR'dan ELF'e geçiş yukarıdaki ayrı ölçümdür.
Süre üç turun medyanı, parantez içi en küçük ve en büyük değerdir.
Bellek konuk heap üst noktasıdır. Yöntem ve örnekler korunarak
`python3 -B tests/qemu/dalga53_llvm.py build/kemgu --tekrar 3`
ve aynı komut `build/codegen` ile çalıştırıldı.

| Kaynak B | Derleyici | Dalga 53 ms | Dalga 54 ms | Dalga 53 B | Dalga 54 B |
| ---: | --- | ---: | ---: | ---: | ---: |
| 53 | kemgu | 40 | 40 (30–50) | 791552 | 791552 |
| 53 | codegen | 30 | 40 (30–50) | 791552 | 791552 |
| 4703 | kemgu | 320 | 320 (320–320) | 1316288 | 1316288 |
| 4703 | codegen | 320 | 320 (320–320) | 1316288 | 1316288 |

Kısa self-host örneği bir tık yavaş ölçüldü. İki dalganın 30–50 ms
aralığı örtüşüyor. Üç tekrardan kalıcı bir yavaşlama çıkarılamaz.
Her iki kaynakta heap değişmedi. IR boyları 6.456 ve 17.274 bayt.
