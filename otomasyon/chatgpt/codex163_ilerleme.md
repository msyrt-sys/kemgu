# Dalga 163 çalışma günlüğü

29 Aralık 2026, TSİ 10.29, ARM64, dal `codex/dalga163`. Taban `304d2e1be`
(görev metni). Yerel derleyici, ağ ve QEMU yok. Tam, geniş ve dayanıklılık
takımlarını çalıştırmadan yalnız konak kapılarını ölçüyorum.

## 1–2 · Eksenler ve DT kararları

10.32 · `python3 -B tools/matris163/model.py` ile 19 × 16 × 18 = 5472
birleşim. İlk sınıflama 3088 geçerli, 1960 geçersiz, 424 belirsiz.
Kural adları tanımın başlıklarından doğrulandı. T001 kontrol örneğinde
`--check` rc=1, `--checkdump` rc=0 ve T001 (1,26). 2 GiB, 10 sn.
Ortak `make -j1 test_secili TABAN=304d2e1be` 12,7 sn, rc=0.
Kayıt ve seçici geçti. 65 türev güncel. Seçim bağlantısı bölüm 8'de
çalıştırılabilir matris kapısına taşınacak.
