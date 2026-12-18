# Konukta derleme ve çalıştırma ölçümü

Spark'ta yerel x86_64 TCG konuğu. İkili sütunlarda sıra C ve self-host
ile kurulan konuk araçlarıdır. Her satırda iki ELF aynı boydadır.
Derleme, .kem → IR → ELF için iki çocuğun başlatılmasını, çıktıların
borudan okunmasını ve FAT'a yazılmasını içerir. Çalışma ayrı bir çocuk
sürecin başlatılması, çıktısının kaydı ve beklenmesidir. Konuk süreleri
üç ayrı açılıştaki ölçümlerin medyanıdır. Saat çözünürlüğü 10 ms.

Konak süresi aynı kaynak için yerel ARM64 Clang -O0 ikilisinin 11
çalıştırmasının medyanıdır. Süreç açma ve çıktı toplama dahildir.
Oran bu iki uçtan uca süreyi karşılaştırır. TCG, farklı işlemciler ve
disk maliyeti de orana yansır. İki tıklık örneklerde bir tık fark
%50 değişim demektir.

| Kaynak | ELF B | Derleme ms | Çalışma ms | Konak ms | Konuk / konak |
| --- | ---: | ---: | ---: | ---: | ---: |
| cg_bos_donus | 4453 | 180 / 190 | 30 / 30 | 1.6693 | 18.0 / 18.0 |
| cg5_fib | 4573 | 170 / 170 | 20 / 20 | 1.5551 | 12.9 / 12.9 |
| cg5_fakt | 4508 | 170 / 160 | 20 / 20 | 1.5936 | 12.6 / 12.6 |
| cg5_gcd | 4698 | 180 / 180 | 20 / 20 | 1.5652 | 12.8 / 12.8 |
| cg5_kare | 4341 | 170 / 170 | 20 / 20 | 1.5255 | 13.1 / 13.1 |
| cg1_bolme | 4246 | 160 / 170 | 20 / 20 | 0.4680 | 42.7 / 42.7 |
| cg1_mod | 4249 | 170 / 160 | 20 / 20 | 1.6343 | 12.2 / 12.2 |
| cg4_elseif | 4522 | 180 / 190 | 20 / 20 | 1.5943 | 12.5 / 12.5 |
| cg6_i64param | 4344 | 190 / 190 | 20 / 20 | 1.6337 | 12.2 / 12.2 |
| cg6_tam64 | 4299 | 180 / 190 | 20 / 20 | 1.5629 | 12.8 / 12.8 |
| dongu_toplam | 4524 | 180 / 190 | 20 / 20 | 1.6405 | 12.2 / 12.2 |
| toplama | 4390 | 200 / 200 | 20 / 30 | 1.5303 | 13.1 / 19.6 |

## Tekrar üretim

```sh
for i in 1 2 3; do
    make -f tests/drivers/Makefile.drivers dalga55-korpus >build/korpus-$i.log 2>&1 || exit $?
done
python3 -B tools/codex/dalga55_olcum.py build/korpus-{1,2,3}.log
```
