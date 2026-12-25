# CODEX GÖREVİ 100 — Masaüstü 1.0 kabul kapısı: altı uygulama uçtan uca

**1.0 ölçütü: H6 ve H5** (`belgeler/KEMGU_1.0_Hedefi.md`). Ölçüte bağlanamayan fikir `codex100_bulgular.md`'de "1.0 sonrası" başlığına yazılır, UYGULANMAZ.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Bir madde 75 dakikada bitmezse o anki sonucu yaz, sonrakine geç.

**DALGA TABANI:** `origin/main`. Teslimden önce `git merge origin/main`; rebase YOK. Auto-merge ve `gh pr ready` YOK. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA.

**MAKİNE YÜKLÜ:** `make` en çok -j3, aynı anda en çok 2 QEMU. Tam takım KOŞMA; dokunduğun kapıları tek tek koş.

**DOKUNMA:** `selfhost/`, `tohum/`, `stdlib/`, `src/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `test/altin`,
`tools/{altin,derleme,tohum}/`, `belgeler/dil/`, `belgeler/kitap/`, `belgeler/KEMGU_1.0_Hedefi.md`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. Dalga 93'ün alanı: açılış tanısı, belge açma/kaydırma hızı, `yardim`
süzmesi (kusur görürsen kaydet). PS/2 sürücüsü ve seri-işaret yarışları başka bir dalda onarılıyor. Derleyici kusuru: **C100-xxx** kaydı.

**KAPSAM:** `drivers/**`, `test/ornekler/**`, `test/kullanici/**`, `tests/qemu/**`, `tests/drivers/**`, `tools/{yuk,kosucu,kapi}/**`, `docs/drivers/codex100_*`, `test/kapi_haritasi.d/100-*.tsv`,
`belgeler/` altındaki kullanım kılavuzları, `otomasyon/chatgpt/**`, üretilen haritalar.

## A. Boşluk ölçümü (önce; kod yazmadan)
1. H6'nın her maddesi için tablo: hangi kapı kanıtlıyor, kapı neyi ÖLÇMÜYOR. Altı uygulama: uçbirim, dosya yöneticisi, metin düzenleyici, resim görüntüleyici, ayarlar, sistem izleyici. Uygulama adı var ama bir kullanıcı işini
   uçtan uca yapamıyorsa "eksik" yaz. Var olan kapıyı yeniden yazma.
## B. Uygulama başına gerçek iş (QEMU, gerçek fare ve klavye olaylarıyla; yalnız GOP/x86 yolu)
2. Uçbirim: komut yaz, uzun çıktıyı geri kaydır, seç-kopyala-yapıştır, süren komutu kes, pencereyi büyüt; satırlar yeniden dizilir, Türkçe harfler doğru sütunda.
3. Dosya yöneticisi: klasör oluştur, dosya kopyala, taşı, adını değiştir, sil (onayla); dolu disk ve var olan ad hatası pencerede okunur; diskin içeriği konaktan doğrulanır.
4. Düzenleyici: aç, değiştir, ara-değiştir, geri al/yinele, kaydet, kaydedilmemiş değişiklikle kapatma uyarısı; kaydedilen baytlar konaktan karşılaştırılır.
5. Resim görüntüleyici: desteklenen her biçim için sığdır, yakınlaştır, sonraki/önceki; bozuk dosyada pencere kapanmaz, neden yazar.
6. Ayarlar: her ayar değiştirilir, etkisi hemen görülür, yeniden açılışta kalır; geçersiz değer reddedilir.
7. Sistem izleyici: gösterdiği bellek, süreç ve ağ sayıları kabuğun verdiği sayılarla tutar; süreç sonlandırma çalışır.
## C. Pencere yöneticisi
8. Aç/kapat/taşı/döşe/odak için fare VE klavye yolu; en küçük pencere, ekran kenarı, on pencere, kapanan pencerenin belleği (yüz aç-kapat turunda boş çerçeve sayısı başa döner).
## D. Gerçek ekran kapısı
9. `MASAUSTU HAZIR <G>x<Y>` satırından sonra çizilen bölgelerin karmaları seri konsola yazılır. Kural bir yerde tanımlı: QEMU'da beklenen değeri üreten betik ile gerçek makinede okuyan betik aynı kuralı kullanır. En az üç
   çözünürlük (1024x768, 1366x768, 1920x1080) ve satır adımı genişlikten büyük olan bir GOP. Saat gibi değişen bölgeler adıyla dışarıda bırakılır. Kapı yanlış renkte ve bir piksel kaymada KIRMIZI olmalı.
## E. Küçük borçlar
10. Kabukta tırnak içindeki `->` çıktı yönlendirmesi sayılıyor (`echo "a -> b"`): tırnak kuralını tek yerde düzelt, tırnak × özel simge tablosuyla sına.
11. `calistir_kabul_2s` konakta `paramiko` yoksa koşunun ortasında düşüyor: gerekli Python paketleri koşudan ÖNCE denetlensin, eksik olan adıyla yazılsın, çıkış kodu sıfırdan farklı olsun. Aynı denetimi `blake3` isteyen kâhinlere de uygula.
## F. Teslim
12. Her uygulamanın piksel kâhini ve iş senaryosu kalıcı kapıda; kısa olanlar `test_tumu`ya (toplam artış en çok 4 dakika), uzunlar `test_surucu_genis`e. Her onarımın sabotajı tek betikte.
13. `docs/drivers/codex100_ilerleme.md`, `docs/drivers/codex100_bulgular.md` (A'daki tablo dolu hâliyle), her uygulamanın bir ekran görüntüsü; taslak PR.

## Ek havuz (yalnız 1–13 bittiyse)
1. Aynı senaryolar ARM64 masaüstünde. 2. Yalnız klavyeyle bütün masaüstünü kullanma turu. 3. Kullanım kılavuzunda altı uygulamanın bölümleri ekranla karşılaştırılır.
