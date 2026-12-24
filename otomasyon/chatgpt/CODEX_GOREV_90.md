# CODEX GÖREVİ 90 — Standart kütüphane 1.0 kabulü ve dil kitabı

**1.0 ölçütü: A–C H3 ve H2 · D–E H8** (`belgeler/KEMGU_1.0_Hedefi.md`, D-984). Ölçüte bağlanamayan fikir
`codex90_bulgular.md`'de "1.0 sonrası" başlığına yazılır, UYGULANMAZ.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 75 dakikada ilerlemezse `codex90_bulgular.md`'ye kısa not yazıp geç.

**DALGA TABANI:** `origin/entegre/84-86`. Claude aynı makinede derleyici üzerinde çalışır. Teslimden önce `git merge origin/main`; rebase YOK.

**DOKUNMA:** `selfhost/`, `tohum/`, `runtime/`, `drivers/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `test/gomulu_korpus`,
`test/altin`, `test/c_mirasi`, `test/lsp_korpus`, `tools/altin/`, `tools/derleme/`, `tools/lsp/`, `tools/tohum/`, `tests/derleyici/`,
`belgeler/dil/KEMGU_Dil_Tanimi_1.0.md`, `belgeler/KEMGU_1.0_Hedefi.md`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. Derleyici ya da
çalışma zamanı kusurunu DÜZELTME: **C90-xxx** (en küçük örnek, beklenen, gelen; `build/kemgu --llvm` ile yeniden üretilebilir).

**KAPSAM:** `stdlib/**`, `kütüphane/**`, `test/stdlib/**`, `test/ornekler/**`, `tests/stdlib/**`, `belgeler/kitap/**`, `belgeler/stdlib/**`,
`tools/belge/**`, `Makefile` yerine `tests/drivers/mk/90-*.mk`, `docs/drivers/codex90_*`, `test/kapi_haritasi.d/**`, `tools/kapi/**`,
`otomasyon/chatgpt/**`, üretilen haritalar.

## A. Envanter ve sözleşme (H2)
1. `stdlib/**` içindeki her dışa açık işlev, yapı ve çeşit için: imza, kısa anlam, hata/panik koşulu, karmaşıklık, hangi test sınıyor.
   Tablo kaynaktan ÜRETİLİR (`tools/belge/`), elle tutulmaz; `belgeler/stdlib/README.md`. Testsiz işlev kapıda kırmızıdır.
2. İmza tutarlılığı: ad biçimi, argüman sırası, salt okuyan parametre `&T`, yazan `&değişken T`, başarısızlık `sonuç`/`seçimlik`. Tutarsız
   olanları listele; düzeltme depodaki çağıranları kırmıyorsa yap, kırıyorsa eski adı bırakıp gerekçeyle bulgulara yaz.
   `kütüphane/dizi.kem` ile `stdlib/dizi.kem` ilişkisini ölç: biri gereksizse kaldır.

## B. Bağımsız kâhinle doğruluk (H3)
3. Her modül için Python kâhini: aynı girdiler Python'un kendi kitaplığıyla (json, re alt kümesi, hashlib, fractions, statistics, bisect,
   heapq, datetime) hesaplanır, KEMGU çıktısıyla karşılaştırılır. Tohumlu rastgele; modül başına en az 2.000 girdi, tek derlenen
   programda toplu koşar (girdi başına derleme YOK).
4. Uç değerler: boş, tek öğe, yinelenen, en küçük/en büyük tamsayı, taşma, bozuk UTF-8, iki baytlı harf sınırı, 10.000 iç içe JSON, NaN/−0/∞.
   Sessiz yanlış yanıt bulgudur: ya düzelt ya sözleşmede panik/hata olarak tanımla ve sına.
5. Belgelenen karmaşıklığı ölç: n ve 4n için talimat ya da adım sayısı oranı (duvar saati değil). Kareseli beklenmeyen işlevleri düzelt.
6. ASan ve `--tahliye` ile aynı sonuç; 100.000 turluk döngüde yığın büyümesi sınırlı.

## C. Kendi kusur avın (H3)
7. Kütüphaneyi kullanan altı orta boy program (150–400 satır: metin arama aracı, JSON düzenleyici, CSV özetleyici, LRU önbellek, ifade
   değerlendirici, görev havuzu ile kelime sayma) yaz; her biri kâhinle sınanır ve `test/ornekler/`e girer. Derleyicide zorlandığın her yer
   (yanıltıcı tanı, gereksiz annotasyon, geçersiz IR, sessiz yanlış) C90 kaydıdır. Etrafından dolaşma, önce kaydet.

## D. Dil kitabı (H8)
8. `belgeler/kitap/` bugünkü sekiz bölüm. Dil tanımının 37 kuralının her biri kitapta bir yerde öğretiliyor mu? Tablo çıkar, boşları yaz.
   Yeni bölümler: metin ve Türkçe harfler, hata işleme, generic ve özellikler, standart kütüphane turu, araçlar (derleme, tanılar, dil
   sunucusu), çok dosyalı bir proje. Üslup öğreticidir: kısa cümle, önce örnek, sonra kural; her örnek tamamdır.
9. Her örnek kapıda derlenir ve çıktısı karşılaştırılır (var olan `kos` işaretleri). Hatalı örnekler beklenen tanı koduyla.
10. Bir "sık yapılan hatalar" bölümü: en sık 15 tanı kodu, tetikleyen kısa örnek, düzeltilmiş biçim (`tani-dizini.md` ile bağlanır).

## E. Teslim
11. `git merge origin/main` → `docs/drivers/codex90_ilerleme.md`, `docs/drivers/codex90_bulgular.md`; draft PR.

## Ek havuz (yalnız 1–11 bittiyse)
1. Kitabın alıştırmaları: her bölümde üç alıştırma, çözümleri ayrı dosyada ve kapıda.
2. `stdlib/README.md`deki öteki dillerle karşılaştırma tablosunu ölçülen örneklerle doğrula; doğru olmayan satırı düzelt.
