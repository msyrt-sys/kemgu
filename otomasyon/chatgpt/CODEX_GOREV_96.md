# CODEX GÖREVİ 96 — Ayrı ve artımlı derleme: dört yol, tek cevap

**1.0 ölçütü: H2 ve H1** (`belgeler/KEMGU_1.0_Hedefi.md`). Ölçüte bağlanamayan fikir `codex96_bulgular.md`'de "1.0 sonrası" başlığına yazılır, UYGULANMAZ.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Bir madde 60 dakikada bitmezse o anki sonucu yaz, sonrakine geç.

**DALGA TABANI:** `origin/entegre/86-90`. Teslimden önce `git merge origin/main`; rebase YOK.

**DOKUNMA:** `selfhost/`, `tohum/`, `runtime/`, `drivers/`, `stdlib/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `test/altin`, `tools/altin/`, `tools/derleme/`,
`tools/tohum/`, `tools/kemgu_artimli.py`, `belgeler/dil/`, `belgeler/KEMGU_1.0_Hedefi.md`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`.
Kusuru DÜZELTME: **C96-xxx** kaydı (en küçük örnek, hangi yol ne verdi, dil tanımındaki kural).

**KAPSAM:** `tests/birim96/**` (yeni), `test/birim_korpus/**` (yeni), `tests/drivers/mk/96-*.mk`, `docs/drivers/codex96_*`, `test/kapi_haritasi.d/**`, `tools/{kapi,belge}/**`,
`belgeler/kitap/**`, `otomasyon/chatgpt/**`, üretilen haritalar.

## Neden
Bir programı dört yoldan derleyebiliyoruz: tek dosya gibi (`--llvm`), birim birim (`--birim`, `--birim-modul`), modülü kaynağı yerine arayüzünden okuyarak (`--arayuz`, `--arayuz-dizini`)
ve artımlı araçla (`tools/kemgu_artimli.py`). Bugüne dek yalnız elle yazılmış 66 program ölçüldü; D-1046'da arayüzün iç modülleri ve imzadaki özel tipleri hiç yazmadığı tesadüfen çıktı.
`belgeler/KEMGU_Ayrik_Derleme_Tasarimi.md` ve `test/birim_harness.sh` başlangıç noktasıdır.

## A. Üreteç
1. `tests/birim96/uret.py`: tohumlu, 2–6 dosyalı geçerli programlar. Şekiller: iç içe modül, `genel kullan` (tek ad, glob, zincir), takma ad, seçili alım, elmas bağımlılık, opak yapı, `tekkez`
   yapı, çeşit yükü, generic işlev/yapı/çeşit (dosyalar arası örnekleme, iki dosyada aynı örnek), özellik + `uygula` + sınırlı generic, kapanış döndüren ve alan işlev, `sabit`/`küresel`,
   `gerçekzamanlı`/`çıplak`, `sabitsüre`, `görev`/`kanal` modül sınırında, iki dosyada aynı adlı özel tip, `genel` imzada özel tip. Her programın beklenen çıkışı üreteç tarafından hesaplanır.
2. Her şeklin tek tek ve ikişerli birleşimi; en az 3.000 program.
## B. Geçerli programlarda eşlik
3. Dört yol: aynı stdout ve çıkış; ayrıca `--tahliye` ve ASan. Birim IR'larında aynı simgenin iki farklı tanımı ya da tanımsız simge bir bulgudur (bağlayıcı hatasını simge adıyla yaz).
4. Arayüzün kararlılığı: aynı kaynağın arayüzü iki koşuda bayt bayt aynı; yalnız gövde değişince DEĞİŞMEZ; `genel` imza, özel tipin alanı (imzadan ulaşılıyorsa), `sabit` değeri değişince DEĞİŞİR.
## C. Geçersiz programlarda eşlik
5. Geçerli programlardan tek değişiklikle üretilen en az 3.000 geçersiz program (yanlış tip, eksik argüman, özel üye, lineer değerin iki kez kullanımı, eksik desen, sınırı sağlamayan tip …).
   Kaynaktan ret olan her program arayüzden okununca da reddedilmeli. Arayüzden KABUL = sessiz kabul → C96, en üste. Kod farkı ayrı tablo.
## D. Artımlı araç
6. Rastgele düzenleme dizileri (gövde, imza, sabit, dosya ekleme/silme/yeniden adlandırma, bağımlılık yönünü çevirme): her adımda artımlı sonuç = temiz yapım. Bayat sonuç kullanımı → C96.
   Gereksiz yeniden derleme sayısını da ölç (doğruluk değil, tablo).
7. Kesinti: araç her aşamada öldürülür, sonraki koşu temiz yapımla aynı sonucu verir. İki araç aynı anda koşar.
## E. Kapı ve belge
8. `calistir_birim96` (3 dakikanın altında, sabit tohum) ve geniş hâli. Geçişli üç sabotaj: arayüzden bir satır sil, bir alan tipini değiştir, artımlı kararı "değişmedi" yap → kırmızı.
9. Kitabın araçlar dersine çok dosyalı projeyi artımlı derleme: komutlar ve ne zaman neyin yeniden derlendiği.
## F. Teslim
10. `docs/drivers/codex96_ilerleme.md`, `docs/drivers/codex96_bulgular.md` (C96'lar önem sırasıyla, en küçük örneklerle); draft PR.

## Ek havuz (yalnız 1–9 bittiyse)
1. Aynı düzen `stdlib/` modüllerinin arayüzleriyle: her modül arayüzünden okununca `tests/stdlib` geçiyor mu? 2. 200 dosyalı üretilmiş projede temiz ve artımlı yapımın süresi ve tepe belleği.
