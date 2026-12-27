# Dalga 112 · İlerleme

Taban `5580f724`, dal `codex/dalga112`. Linux AArch64 konak, yerel QEMU ve geri döngü sunucuları. Üretilen programlar `~/sinirli.sh` altında. Paylaşımlı koşumda tam takımlar çalıştırılmadı. Seçiciye `make -j1 test_secili TABAN=5580f724` verildi. İç make çağrısındaki sabit -j10, yalnız build altındaki sarmalayıcıyla -j1'e indirildi. Hazır ARM imajı tekrar kullanılan koşularda D84_ARM_HAZIR=1 seçildi.

## A · H0 ve H4

- [Bulgular](codex112_bulgular.md), 225 ölçüm ve 11 ayrı profil. C'nin en kısa dolu koşusu 1,092 sn. Beş küçük işin her birinde C2 de çalıştı. Üçüncü bir program sürümü olarak iki kaynak değişikliği ayrıca ölçüldü.
- `make -j1 calistir_olcum112` 15,99 sn, 11 çıktı karşılaştırması ve 99 sayaç değeri geçti. İfade için beklenen ayırma sayısını 858'den 859'a çekmek sayaçta, ondalık çarpanı 10'dan 11'e çekmek 18. baytta reddedildi.
- A seçimi 9 kapı. Köprüde kart ve 322 test geçti. Kapı kayıt denetimi geçti. Seçici önkoşulunda üretilen yüzey haritası bayat olduğu için çıkış 2. Haritalar kapanışta tek sefer yenileniyor.
