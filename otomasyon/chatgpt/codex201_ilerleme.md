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
