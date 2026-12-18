# Tek kullanımlı değerlerin RAX'ta tutulması

x86-64 üreteci, işlevin tümünde tanımı dışında yalnız bir kez geçen
bir i32 veya i64 değeri, hemen sonraki add, sub, mul veya store
komutunun ilk girdisiyse RAX'ta bırakır. Araya başka komut girdiğinde
bu yol kullanılmaz. Çoklu kullanımlar, blok geçişleri, phi grupları
ve ARM64 önceki düzeni korur. Ayrılan çerçeve boyu değişmez.

`make -f tests/drivers/Makefile.drivers dalga56-yazmac` aynı konukta
aynı kaynağı beşer kez çalıştırır. Karşılaştırma için geçici dizinde
yalnız `IR_YAZMAC` kapatılır. Sıra her çiftte değişir. Döngü, iki
milyon turda on altışar toplama yapar. Her koşumda diskteki IR,
`32000000` satırı ve çıkış 42 konakla karşılaştırılır. Süreler
10 ms çözünürlüklü konuk sayacından, derleme sonrasında alınır.

| Araç | ELF bayt, yığın → RAX | Yığın ms | RAX ms | Medyan süre azalması |
|---|---:|---|---|---:|
| C | 12356 → 12118 | 610, 600, 610, 610, 600 | 400, 390, 390, 400, 390 | %36,07 |
| Self-host | 11992 → 11754 | 610, 610, 610, 610, 610 | 390, 400, 400, 400, 390 | %34,43 |

Sonuç Spark üzerinde QEMU TCG'de bu toplama zinciri için geçerlidir.
[12. bölümdeki korpus ölçümü](dalga56_olcum.md) bu değişiklikten öncedir.
