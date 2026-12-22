# Dalga 79 · H1

Başlangıç 18.54 TSİ, aarch64 Linux, taban cc6233b2, görev 9ee65cf8. Kök Makefile için seçici doğrudan test_tumu seçtiğinden yalnız include hazırlığı 47eb3090 ile ayrıldı. Tam takım teslimde bir kez çalıştırılır.

## A · LSP · 19.09

- make test_secili TABAN=47eb3090 geçti (369,5 sn, altı hedef, QEMU BELGE15 iki tur, köprü 316, atlama yok). İlk denemede henüz boş olan LSP korpusunu kapı reddetti.
- make calistir_kapi_kayit calistir_lsp_kahin geçti (295 kapı, C 55/55). build/codegen 0/55, rc 1. 200 değişimde son 180 RSS örneği 1844–1844 KiB.
- Ara betikte UTF-16 başı 51 → 52 bir kez değişti (grep -c 1), yalnız tani_utf16 kırmızı, 54/55. Envanter codex79_lsp.md, C79-001…006 bulgularda.

## B · Gerçek zaman · 19.15

- make test_secili TABAN=6b2c83f7 geçti (349 sn, yedi hedef, BELGE15 iki tur, atlama yok). Kayıt 296 kapı. RT ve kayıt birlikte 0,46 sn.
- 56 dosya × arm64 ve x86_64. C --checkdump ve KEMGU --check ile 118/118 satır, C ölçüm kopyasında 304/304 çevrim satırı geçti.
- build içindeki kopyalarda bölme maliyeti 30 → 29 ve 31 (grep -c ayrı ayrı 1). bol.kem 33 yerine 32 ve 34, her ikisi de kırmızı. Geçici kopyalar silindi. Özgün kaynakta 30 bir kez var.

## C · Komut satırı · 19.21

- make test_secili TABAN=c5da80fd geçti (344,6 sn, yedi hedef, atlama yok). Kayıt 297 kapı. Kayıt ve CLI 0,57 sn.
- 48 senaryo, 44 gerekçeli fark, beklenmedik fark yok. 1 MiB boşluklu tek satır, BOM, CRLF, boş girdi, Türkçe yol ve arayüzden yükleme dahil.
- Ara betik token stdout sonuna bir bayt ekledi, sonra check için C yanıtını verdi. Her değişiklik grep -c 1, sırasıyla yeni ve bayat fark yüzünden rc 1.

## D · Altın dosya · 19.27

- make test_secili TABAN=a602cb48 geçti (363,8 sn, altı hedef, atlama yok). Kayıt 298 kapı. Kayıt ve altın kapısı 0,41 sn. Yedi örnek, 21 satır, tam korpus ölçümleri bulgularda.
- Tek bayt OK → OX, fazla dosya, eksik dosya, bayat kaynak ve boş tablo reddedildi. İlk çalıştırmada rapor test tamponunda kaldı. Düzeltmeden sonra grep -c YAKALANDI 5. İki Makefile birlikte yüklenirken yinelenen tarifler için koruma eklendi ve kayıt denetimi tekrar geçti.

## E · Tohum · 19.33

- make test_secili TABAN=960f083f geçti (307,1 sn, altı hedef, atlama yok). Kayıt 299 kapı. Kayıt ve prova 5,92 sn. Ek olarak kapı kapsamı, paylaşım ve taşınabilir tarif denetimleri geçti.
- AArch64 Linux tohumu ile temiz ağaçta 4.434.482 bayt sabit nokta. Windows GNU ve Linux x86_64 için üçlü ve opt doğrulandı. Üç IR de yalnız build altında.
- Geçici kopyada tek karakter puts → putx (grep -c 1). Özgün karmayla karma hatası, değiştirilmiş karmayla aşama farkı ayrı ayrı yakalandı (grep -c 1 ve 1).
- C bağımlılıkları 810 hedef ve 239 betik veya test kaynağı. Ayrıntılar ve ölçüler codex79_bulgular.md içinde.
