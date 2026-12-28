# Dalga 119

28 Aralık 2026, 14.26 TRT, AArch64. Görev 84359401, paketin ilk ağacı 97dbe635.
Paralel koşum ekine göre tam takım yok. Seçicinin ön izlemesi
`python3 -B tools/kapi/kapi_secici.py --taban 84359401` A'da test_tumu seçti.
Seçici alt make'i ayrıca -j10 ile çağırıyor. Bu nedenle kapıları doğrudan,
en çok -j2 ile koştum. Sürücü eklerini gerektiren hedeflerde
`-f Makefile -f tests/drivers/Makefile.drivers` kullandım.

## A bitti · 14.31

- A1 · calistir_std113 geçti. 10.018 kütüphane girdisi (1.141.428 bayt),
  iki döngü, 10.100 sayı, 4 günlük ve 13 şablon örneği. Ürün kopyasında
  -0.0 işaretini kaldıran --sabotaj 57. baytta ayrıldı (rc 1).
- A2 · calistir_olcum112 geçti, 11 iş × 10 sayaç. Geçici hızlı yol
  sayacını kapatınca depo 1884 yerine 0 verdi (rc 1). Ayrım bulgularda.
- A3 · calistir_kitap geçti, 13 test ve 106 koşum, 31 ret, 0 parça.
  25 başka tanıyı bin kez eklemek geçiyor. T001 başlığını silmek ve
  örneğiyle birlikte seyrek bir tanıyla değiştirmek ayrı ayrı reddediliyor.
