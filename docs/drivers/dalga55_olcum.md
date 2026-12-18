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
| cg_bos_donus | 4453 | 180 / 180 | 30 / 30 | 0.5211 | 57.6 / 57.6 |
| cg5_fib | 4573 | 170 / 180 | 20 / 20 | 1.6822 | 11.9 / 11.9 |
| cg5_fakt | 4508 | 170 / 170 | 20 / 20 | 0.4530 | 44.1 / 44.1 |
| cg5_gcd | 4698 | 180 / 180 | 20 / 20 | 0.5347 | 37.4 / 37.4 |
| cg5_kare | 4341 | 170 / 180 | 20 / 20 | 0.3902 | 51.3 / 51.3 |
| cg1_bolme | 4246 | 170 / 160 | 20 / 20 | 0.7051 | 28.4 / 28.4 |
| cg1_mod | 4249 | 160 / 160 | 20 / 20 | 1.6899 | 11.8 / 11.8 |
| cg4_elseif | 4522 | 180 / 180 | 20 / 20 | 1.6593 | 12.1 / 12.1 |
| cg6_i64param | 4344 | 180 / 200 | 20 / 20 | 0.3547 | 56.4 / 56.4 |
| cg6_tam64 | 4299 | 180 / 170 | 20 / 20 | 0.3751 | 53.3 / 53.3 |
| dongu_toplam | 4524 | 180 / 190 | 20 / 20 | 0.3188 | 62.7 / 62.7 |
| toplama | 4390 | 190 / 210 | 20 / 20 | 1.6665 | 12.0 / 12.0 |

Sabit katlama ve ölü kod eleme sonrası yinelenen bu seride korpustaki
12 ELF'in boyu değişmedi. Özel IR denemesinde sabit çarpım 4.227
bayttan 4.209'a, kullanılmayan toplama 4.212 bayttan 4.195'e indi.
Bu iki denemeden genel hızlanma sonucu çıkarılamaz.

## Tekrar üretim

```sh
for i in 1 2 3; do
    make -f tests/drivers/Makefile.drivers dalga55-korpus >build/korpus-$i.log 2>&1 || exit $?
done
python3 -B tools/codex/dalga55_olcum.py build/korpus-{1,2,3}.log
```
