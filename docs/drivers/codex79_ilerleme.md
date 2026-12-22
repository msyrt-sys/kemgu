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

## Son tam takım

- 11e3dba3 üzerinde fetch sonrası git merge origin/main güncel (cc6233b2). Kapsam 143 yol, görev dosyası değişmedi. Çalışma alanındaki eski geçici dizin sayısı 0.
- 19.33.01–20.30.47 TSİ. Tek koşum ~/kemgu-bin/make -j10 --output-sync=target test_tumu_olcum, rc 2. Zaman raporu 57 dk 45 sn, CPU doluluğu %99,7. 300 kayıt, 280 başarılı, 19 şemsiye, 1 hata, eksik 0.
- Beş yeni kapı geçti. LSP 0,298 sn, RT 0,669 sn, CLI 0,341 sn, altın 0,236 sn, tohum 6,075 sn. Toplam 7,620 sn, atlama yok.
- Günlükte 18 ATLANDI satırının 5'i QEMU üst bellek (RAM ≤ 1 GiB), 12'si artımlı derleme sayaçları, 1'i Lean açıklaması. Ayrıca 56 testlik grupta skipped=1.
- Tek kırmızı calistir_bm_x86_acilis_suresi. Eşik 650 ms. İlk konak medyanı C 756,0 ve KEMGU 819,2 ms. 1202 sn bekleme sonrası çekişme 3, medyanlar 659,9 ve 723,0 ms. Eşik değiştirilmedi. Başarısız turdan üç geçici dizin kaldı.
- 20.30.55'te yalnız make calistir_bm_x86_acilis_suresi başlatıldı. 25 dk 51 sn, rc 2. KEMGU konak/konuk 576,2/437,9 ms geçti. C 755,4/572,8 ms, 1202 sn bekleme sonrası 887,2/680,8 ms ve çekişme 12, kırmızı.

## F · Teslim

Tam takım sırasında origin/main'e Dalga 76 girdi. 98898afc ile ikinci birleşim 1d8b900c. Kök dosyada iki include korundu, yüzey haritası yeniden üretildi. Kayıt denetimi 302 kapı, 59 türev güncel. C envanteri 814 hedef ve 240 kaynak olarak yenilendi. Tam takım tekrar edilmedi.

- make test_secili TABAN=1d8b900c geçti (778,4 sn, üç hedef, iki belge turu, 177 komut, atlama yok). Beş yeni kapı birleşim sonrasında birlikte 17,62 sn içinde geçti. Tekil açılış süresi hatası açık.

## Ek havuz

- Altın üretim ve denetimde dosyalar paralel, sonuç sırası sabit. make test_secili TABAN=e5d1b93b ve calistir_altin_denetim geçti. Beş mutasyon tekrar yakalandı (grep -c 5). İlk denemedeki Python anahtar kelime hatası düzeltildi.
- 967 dosyanın tablosu ve KEMGU ilk fark raporu 1, 4 ve 8 işçide cmp ile birebir aynı. Denetim sırasıyla 8,005, 2,400 ve 1,798 sn. Üretim 9,007, 2,331 ve 1,651 sn. Varsayılan dört işçi.
- Çökme veya asılma arayan rastgele LSP taraması uygulanmadı.

## Son durum · 21.43 TSİ

Birleşimden sonra yalnız make calistir_bm_x86_acilis_suresi tekrarlandı (26 dk 21 sn, rc 2). Bu kez C 600,5/512,0 ms geçti. KEMGU 792,6/585,3 ms, 1202 sn bekleme sonrası 947,8/657,9 ms ve çekişme 13. İki tekil koşumda da iki derleyici birlikte eşiğin altında kalmadı. Yükün etkisi ayrıştırılamadı. Tam takım yalnız bir kez çalıştı.

Yaklaşık 2 sa 49 dk. Beş H1 kapısı ve tüm bölüm seçicileri geçti. LSP 55, RT 112 dosya-mimari çifti, CLI 48, altın 21 örnek satırı ve konak tohum provası ölçüldü. On iki olumsuz kontrol (LSP 1, RT 2, CLI 2, altın 5, tohum 2) beklenen farkı yakaladı. Kapsam denetimi 143 dosya, kök Makefile yalnız bir include, görev dosyası ilk haliyle korundu.
