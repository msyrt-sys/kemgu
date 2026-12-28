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

## B · konak, 14.36

- calistir_olcum112 (11), calistir_std113, calistir_program110 (6),
  calistir_std110 (8), calistir_stdlib_check (11 grup), calistir_ext2_meta ve
  calistir_ext2_buyuk geçti. Seçici test_tumu önerdi, çalıştırılmadı.
- 0, 1, 4095, 4096, 4097, 65536 ve 3145728 bayt, NUL, CRLF, eksik LF,
  dizin, izinsiz dosya ve /dev/full. İlk CR sabotajını stdout normalleştirmesi
  gizledi. Yalnız konak satır sonu dönüştürülünce CR, NUL, kısa yazma,
  okumayı ilk blokta kesme ve boşaltma hatasını yutma değişiklikleri reddedildi.

## B · konuk, 14.46

- Yerel entegre/113 birleştirildi. 117 çalışma zamanıyla tests/drivers/dosya119.py
  ARM64 ve x86_64 QEMU'da sırayla geçti (42, 42). Doğrudan bağlamada eksik
  yardımcılar ve test uyarlaması bulgularda. Komut iki Makefile ile qemu-dosya119.

## C · 15.06

- 0 ve 12 ek süreçle hem ilk hem birleşmiş kabuk girdisinde ürün geçti.
  --llvm ve --check için %15 ek kullanıcı CPU işi iki yükte de reddedildi.
  Son girdiyle 12 ek süreçte yeni/tohum 1,017 ve 1,000 iken sabotaj
  1,122 ve 1,186 verdi. Mutlak boş makine ölçülemedi. Bir dakikalık yük
  ortalamaları ve ilk denemede kaçan sabotaj bulgularda.
- İlk calistir_derleme_olcum çalışmasında ürün ve tohum bellek sınırını
  aştı. 41927ef8 öncesi/sonrası ve modülü tekrar gömme deneyiyle
  fark ayrıldı. Sadece --check RSS tavanı 90.000 → 99.000 KiB.
- Seçici yine test_tumu önerdi. Paralel koşum kuralı gereği çalıştırılmadı.
- make -j1 calistir_derleme_olcum geçti. Yük 39,62, yeni/tohum
  1,023 ve 1,031. İş birimi 4,500 → 3,318 ve 2,421 → 1,944.
  Ölçek 3,72 ve 3,73. --check 97.184 KiB, --llvm 119.380 KiB.
