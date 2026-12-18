# Konukta derleme ve çalıştırma ölçümü

Spark'ta yerel x86_64 TCG konuğu. İkili sütunlarda sıra C ve self-host
ile kurulan konuk araçlarıdır. Her satırda iki ELF aynı boydadır.
Derleme, .kem → IR → ELF için iki çocuğun başlatılmasını, çıktıların
borudan okunmasını ve FAT'a yazılmasını içerir. Çalışma ayrı bir çocuk
sürecin başlatılması, çıktısının kaydı ve beklenmesidir. Konuk süreleri
tek geçişte, 10 ms çözünürlükte ölçüldü.

Konak süresi aynı kaynak için yerel ARM64 Clang -O0 ikilisinin 11
çalıştırmasının medyanıdır. Süreç açma ve çıktı toplama dahildir.
Oran bu iki uçtan uca süreyi karşılaştırır. TCG, farklı işlemciler ve
disk maliyeti de orana yansır. İki tıklık örneklerde bir tık fark
%50 değişim demektir.

| Kaynak | ELF B | Derleme ms | Çalışma ms | Konak ms | Konuk / konak |
| --- | ---: | ---: | ---: | ---: | ---: |
| cg_bos_donus | 4453 | 200 / 180 | 30 / 30 | 1.6683 | 18.0 / 18.0 |
| cg5_fib | 4573 | 170 / 170 | 20 / 20 | 1.6572 | 12.1 / 12.1 |
| cg5_fakt | 4508 | 190 / 180 | 20 / 20 | 0.6935 | 28.8 / 28.8 |
| cg5_gcd | 4698 | 180 / 180 | 20 / 20 | 0.4984 | 40.1 / 40.1 |
| cg5_kare | 4341 | 170 / 170 | 20 / 20 | 0.6563 | 30.5 / 30.5 |
| cg1_bolme | 4246 | 150 / 160 | 20 / 20 | 0.6868 | 29.1 / 29.1 |
| cg1_mod | 4249 | 150 / 170 | 20 / 20 | 0.6586 | 30.4 / 30.4 |
| cg4_elseif | 4522 | 170 / 170 | 20 / 20 | 0.6499 | 30.8 / 30.8 |
| cg6_i64param | 4344 | 180 / 180 | 20 / 20 | 1.6459 | 12.2 / 12.2 |
| cg6_tam64 | 4299 | 180 / 180 | 20 / 20 | 0.7192 | 27.8 / 27.8 |
| dongu_toplam | 4524 | 180 / 190 | 20 / 20 | 0.5907 | 33.9 / 33.9 |
| toplama | 4390 | 200 / 200 | 20 / 30 | 0.4711 | 42.5 / 63.7 |

## Tekrar üretim

```sh
make -f tests/drivers/Makefile.drivers dalga55-korpus >build/korpus.log 2>&1
python3 -B tools/codex/dalga55_olcum.py build/korpus.log
```
