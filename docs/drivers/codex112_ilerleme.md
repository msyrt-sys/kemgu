# Dalga 112 · İlerleme

Taban `5580f724`, dal `codex/dalga112`. Linux AArch64 konak, yerel QEMU ve geri döngü sunucuları. Üretilen programlar `~/sinirli.sh` altında. Paylaşımlı koşumda tam takımlar çalıştırılmadı. Seçiciye `make -j1 test_secili TABAN=5580f724` verildi. İç make çağrısındaki sabit -j10, yalnız build altındaki sarmalayıcıyla -j1'e indirildi. Hazır ARM imajı tekrar kullanılan koşularda D84_ARM_HAZIR=1 seçildi.

## A · H0 ve H4

- [Bulgular](codex112_bulgular.md), 225 ölçüm ve 11 ayrı profil. C'nin en kısa dolu koşusu 1,092 sn. Beş küçük işin her birinde C2 de çalıştı. Üçüncü bir program sürümü olarak iki kaynak değişikliği ayrıca ölçüldü.
- `make -j1 calistir_olcum112` 15,99 sn, 11 çıktı karşılaştırması ve 99 sayaç değeri geçti. İfade için beklenen ayırma sayısını 858'den 859'a çekmek sayaçta, ondalık çarpanı 10'dan 11'e çekmek 18. baytta reddedildi.
- A seçimi 9 kapı. Köprüde kart ve 322 test geçti. Kapı kayıt denetimi geçti. Seçici önkoşulunda üretilen yüzey haritası bayat olduğu için çıkış 2. Haritalar kapanışta tek sefer yenileniyor.

## B · C111-001

- `tests/qemu/omur112.py` için aarch64 ve x86_64 ayrı ayrı 50 kapanış geçti. İlk oturum 60 tur. İlk denemede aynı dizini tekrar oluşturmayı deneyen hazırlığı tek seferle sınırladım. Sonraki oturumların her biri betik ve indirme yaptı. İlk ARM64 koşusu 320,2 sn, adres izli tekrar 330,5 sn.
- `denetle` işlevine son çerçevesi eksik, tabanı artan ve ek bloğu canlı kalan üç ayrı 50 elemanlı dizi verdim. Üçü de beklenen nedenle reddedildi. Bu bozma yalnız ölçeri sınıyor. Olumlu ölçümler gerçek QEMU üzerinde.
- B seçimi 11 kapı. Ağ, bellek, betik, köprü, hizmet, kapanış, bütçe ve kayıt geçti. Aynı yüzey haritasında çıkış 2. Uzun deney `calistir_oturum111` önkoşulu. `tools/kosucu/bellek.tsv` içindeki mevcut tek konuk, 512 MiB satırı geçerli. Yeni kısa konak kapısında QEMU yok. Kapsam dışındaki bütçe dosyasına satır eklenmedi.
