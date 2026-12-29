# Dalga 201 ilerleme kaydı

30 Aralık 2026, 01.59 +03. Dal `codex/dalga201`, taban `98d247269`, görev `f6143f74e`.
Paralel koşum kuralı uyarınca yalnız konak, en çok iki make işi.
`test_secili` önizlemesi görev dosyası için bile QEMU kullanan
`calistir_bm_x86_belge15` seçti. Tam takım ve QEMU çağrılmadı.

## 1. Döngülerin tabanı

02.01 · `python3 -B tests/kapanis201/olc.py build/d201/eski` ile
Lig 198'deki 14 kapanışın üç boyu, üç koşum. C eşliği geçti.
-O3 sonrasında 11 sarmalayıcı çağrıyı korudu. Üç dizi döndüren
sarmalayıcıda açılmış döngü de her turda yığın geri alıyordu.

## 2. Çağrı deneyi

Aynı IR'da tek çağrıya özel iç kopya ve `alwaysinline` ayrı ayrı
denendi. İkisinin de .text dahil size ilk sütunu 131034 → 133594 bayt.
8 KiB indirgeme 1420 → 1173 / 1165 ns (aç / özel). Tek başına yeterli
değil. Yalnız doğrudan, yakalamasız kapanışın kanıtını taşıyabilen iç
kopyayla devam edildi.

## 3. Kapılı döngü

02.10 · Eski tohumun ürettiği IR'ı -O0 ile bağlayıp 14 işlevi çalıştırdım.
İlk denemede başka işlevdeki yerel `say` değişkeni ikinci çağrı sanıldı.
Yalnız çağrıların başı sayılınca 14/14 özel kopya çıktı. 8 KiB'de
`indirgeme` 49174 → 3099, `harita` 67603 → 3638 dinamik IR komutu.
Koşullu eklemede tüm girdi kadar yer istemek boş çıktı için işe yaramadı.
Yalnız büyürken ve döngü sonunda başlığa boyu yazmak kapasiteyi korudu.
`test_secili` önizlemesi tam takımı seçiyor.

## 4. Sıra ve panik

02.10 · Taban ikilisi ve son kaynaktan tohumu kullanarak kurulan deneme
ikilisine ayrı ayrı 100000 girdi verildi. İlk iki panikte sıfıra bölme,
üçüncüde ikinci okumada `i=1, boyut=1` sınır iletisi ve SIGABRT.
Yazdıran kapanışın izi tam `820`. ASan ve UBSan birlikte geçti.
Kısaltma ve veri adresini değiştirme örnekleri ABI'den, büyütme ve sıradaki
öğeyi değiştirme KEMGU'dan. Altı yanlış değer ve bir yanlış kapı yakalandı.

## 5. Kısa kapı ve bozma

02.18 · `make -j2 -f Makefile -f tests/drivers/Makefile.drivers calistir_kapanis201`
11,04 sn. 14 komut tavanı, yedi SIMD okuması, on çağrı biçimi, iki
çıplak hedef, 100000 girdi, 1/2 baytlık göze, üç panik ve yedi bozma geçti.
`boz201.py` ayrıca dokuz geçici derleyiciyle seçim değişimini gösterdi.
Bağımsız C karşılaştırmasının kaynağı şablona taşındı. Kök grafiğin
doğrudan okuduğu yeni cg örneği tabanda ve yeni derleyicide 42 verdi.
`test_secili` yine tam takımı seçti.
