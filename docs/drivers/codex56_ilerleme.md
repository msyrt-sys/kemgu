# Dalga 56 ilerleme kaydı

18 Aralık 2026 · Spark · yerel QEMU · başlangıç 08.47 TSİ.
Günlükler `build/d56/` altında. Görev metninde 1–16 ve üç ek iş var.

## 1. İlk kabul ölçümü

08.52 · [Tablo](dalga56_kapsam.md). Dalga 55 IR tabanı iki araçta
13 çalışma ve 3 ret geçti. 384 kaynakta 32 ön uç tanısı ve 3 büyük IR
ayrıldı. 349 IR'ın her biri iki ayrı QEMU konuğunda işlendi. İki tablo
aynı, 49 kabul. İlk denemede /ram üzerindeki beşinci çıktı tanısız
çıkış 1 verdi. Kapı sonucu reddetti. Ayrı FAT imajında /ev kullanınca
her ret tanısıyla ölçüldü (1b.log). Self-host satırını silme mutasyonu
raporu AssertionError ile durdurdu (m1.out).

## 2. Metin ve kullanıcı çalışma zamanı

08.55 · Köprü 236 test, qtest ve kapı kapsamı geçti. KEMGU çalışma
zamanının gerekli işlevleri ir.elf içine bağlanıyor. Adres ve imzalar
aynı derlemeden alınır. Dalga 55'in uzunluk reddi artık olumlu
korpusta, olumsuz eşinde desteklenmeyen metin_kirp var. C ve self-host
ile dalga55-ir, dalga55-korpus ve dalga56-korpus geçti (2.log).
Yeni 7 program ve 1 ret var. Satır sonunu boşluğa değiştirmek iki
FAT çıktısında da metin.kem karşılaştırmasını bozdu (m2.log).
Önbelleğe birleşik kaynak ile çalışma zamanı baytları girer.
