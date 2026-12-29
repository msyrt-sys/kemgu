# Dalga 183 · H3.2

Taban `f6803d35b` (paket 117 görev commit'i). 29 Aralık 2026, TSİ. Bu dalda seçim için `make -j2 test_secili TABAN=f6803d35b`, kural kapıları için `make -j2 -f Makefile -f tests/drivers/mk/95-kural.mk` kullanıldı. Ölçüm dört işçili. Paylaşımlı koşum talimatıyla tam, geniş ve dayanıklılık takımları entegrasyona bırakıldı.

- [x] 1 · 20.23–20.29. Tabanda kısa kapı 137 çift ve 278 hükümle geçti. Sabotaj kapısı 285 saniyede tablo farkında durdu (rc 2). 22.223 tanı/bağımlılık, 2.627 IR, 664/684 iz, 143.389 tekil deney. 546 yakalandı, 66 gizli, 35 değişti, 17 aynı, 20 izsiz. Eski tabloya göre 523 farklı satır, 37 ad değişimi, 11 kayıp. Gerçek taban farkı eski tabloyu reddetti ve kayıpları adlarıyla verdi. Üç fark testi ve seçili dil kapısı geçti (40 kural, 146 doğrulama).
