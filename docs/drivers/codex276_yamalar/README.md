# C276-001 · İkinci yarıya yazan iç içe döngüde en seçimi

[On satırlık örnekte](C276-001.kem.in) `i` sıfırdan başlar. Pozitif
`n` için ilk çıktı indisi `i+n`, ilk `i` değerinden büyüktür. Tabanın
ürettiği IR'da %23 ile %48 aynı i, %50 ise n. %54, %48 + %50 ≤ %23
sorusunu soruyor. Bu yüzden çalışan bir döngüde hızlandırılmış gövdeye
geçilmiyor. Bu, C265-001'deki sabit ofsetin değişken ofsetli akrabası.
Gözlenen kayıp hızda. Yanlış sonuç veya eksik panik saptamadım.

```sh
/home/msyrt/sinirli.sh build/kemgu --llvm docs/drivers/codex276_yamalar/C276-001.kem.in
```

| kat içindeki statik çağrı | Taban | Son |
|---|---:|---:|
| kdl.alk.i32 | 1 | 3 |
| kdl.yazk.i32 | 0 | 1 |
| kdl.al.i32 | 2 | 2 |
| kdl.yaz.i32 | 1 | 1 |

Uygulanan yama 9d391fb30. Eski aralık sorusuna dokunmadan, yanıt
olumsuzsa daha önce hesaplanan en sonucunu kullanır. Uygun ende iki
okuma ve bir yazma yine sınır soran kapılı yardımcılara gider. Dar göze
veya boş başlık eski yolu kullanır. [Kısa kapı](../../../tests/lig276/kapi.py)
n = 8 ve çıktı boyu 8…15 için tam olarak hangi indiste durulduğunu ve
ondan önce yazılan gözeleri de denetler. Aynı dizinin farklı adlarla
geçirilmesi serbesttir.
