# CODEX GÖREVİ 98 — Yarım, bozuk ve dev girdide derleyici

**1.0 ölçütü: H1, H2 ve H8** (`belgeler/KEMGU_1.0_Hedefi.md`). Ölçüte bağlanamayan fikir `codex98_bulgular.md`'de "1.0 sonrası" başlığına yazılır, UYGULANMAZ.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Bir madde 60 dakikada bitmezse o anki sonucu yaz, sonrakine geç.

**DALGA TABANI:** `origin/main`. Teslimden önce `git merge origin/main`; rebase YOK.

**DOKUNMA:** `selfhost/`, `tohum/`, `runtime/`, `stdlib/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `test/altin`, `tools/altin/`, `tools/derleme/`, `tools/tohum/`,
`belgeler/dil/`, `belgeler/kitap/`, `belgeler/KEMGU_1.0_Hedefi.md`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. Derleyici kusurunu DÜZELTME: **C98-xxx** kaydı.

**KAPSAM:** `tests/girdi98/**` ve `test/girdi_korpus/**` (yeni), `tests/drivers/mk/98-*.mk`, `docs/drivers/codex98_*`, `test/kapi_haritasi.d/98-*.tsv`, `tools/kapi/**` (yalnız kayıt için gerekirse),
`tools/editor/**` ve düzenleyici eklentisi dosyaları (varsa), `otomasyon/chatgpt/**`, üretilen haritalar.

Derleyici (`build/kemgu`) KEMGU ile yazılmıştır. Söz: hangi girdi verilirse verilsin ya sonuç üretir ya da satırı doğru, Türkçe bir tanıyla biter; bellek hatası, sonsuz döngü,
iç panik ve tanısız ret yoktur. Bu dalga sözü ölçer. Önce `test/cli_*`, `test/lsp_*`, `docs/drivers/codex72_*` ve `docs/drivers/codex95_*`de nelerin zaten ölçüldüğünü çıkar, yineleme.

## A. Yarım kod (düzenleyicide yazarken oluşan hâller)
1. Depodaki geçerli programlardan (cg_korpus, kitap, stdlib, örnekler) çeşitli 300 dosya seç; her birini belirteç sınırlarında kes, tek belirteç sil, yinele, yer değiştir, süslü/köşeli/yay ayraç eksilt. Tohumu
   sabit, üretimi belirlenimli. Her sonuç için: çıkış kodu, süre, tepe bellek, tanı sayısı, ilk tanının satırı (değiştirilen yere uzaklığı).
2. Beklenen kural: çıkış 0 ya da tanılı ret; süre özgün dosyanın 5 katını, bellek 3 katını geçmez; ilk tanı değişikliğin öncesinde olmaz. Aykırıları kümelere ayır, en küçük örneğe indir, C98-xxx yaz.
3. Hata yağmuru: tek belirteç hatasından doğan fazla tanıları ölç (dağılım; en kötü 20 örnek). Fazla tanının kökünü (kurtarma noktası) adıyla yaz.
## B. Dev ve derin girdi
4. Derinlik: iç içe ayraç, blok, işlev tipi, generic argüman, `eğer/değilse eğer` zinciri, birleşik ifade, dizi literali, yorum. Boyut: 1 MB ad, 1 MB satır, 100 bin yerel, 100 bin alanlı yapı,
   50 bin işlev, 20 bin varyantlı çeşit, 10 bin modül dosyası. Süre ve belleğin büyüme üssünü çıkar (en az 4 nokta). Doğrusala yakın olmayan her yer bir kayıttır (kök işlev adıyla: `perf record` serbest).
5. Bayt düzeyi: UTF-8 olmayan bayt, yarım çok baytlı harf, BOM, yalnız CR, CRLF, NUL, sekme, görünmez boşluklar, sağdan sola işaretler, birleşen işaretler, birbirine benzeyen harfler (Türkçe ı/i, İ/I dâhil).
   Dil tanımındaki kuralla karşılaştır; tanım susuyorsa bunu yaz.
## C. Düzenleyici hizmeti (`build/kemgu --lsp`; belgesi `belgeler/` altında)
6. Gerçekçi oturum: aç, yaz (tek tuş, yapıştır, geri al), kaydet, başka modülü değiştir, tanıma git, tamamla, yeniden adlandır, kapat. 2.000 adımlık belirlenimli oturumlar. Her adımda: yanıt süresi, bellek eğilimi,
   LSP tanılarının aynı metnin `--check` tanılarıyla birebir aynı olması, konumların UTF-16 sütunuyla doğru olması (Türkçe ve emoji içeren satırlar).
7. Yarım/bozuk ileti, yanlış uzunluk, bilinmeyen yöntem, sırasız istek, iptal, kapatma sonrası istek: hizmet ayakta kalır ya da protokole uygun biter. Dört saatlik (hızlandırılmış) oturumda bellek sınırlı.
## D. Komut satırı
8. Bütün seçeneklerin ikili birleşimleri; eksik/yinelenen argüman, olmayan dosya, dizin, yetkisiz dosya, dolu disk (küçük dosya sistemi kurmadan: `/dev/full`), kapalı stdout, kesilen boru, çok uzun yol, boşluklu ve Türkçe yol.
   Her hata iletisi ne olduğunu ve ne yapılacağını söyler; çıkış kodu belgeyle aynı; yarım çıktı dosyası bırakılmaz.
## E. Teslim
9. Kapı: A–D'den temsilî, 3 dakikanın altında bir küme `test_tumu`ya; geniş koşum `test_dayaniklilik`e. Bilinen açık kusurlar `tests/girdi98/acik.tsv`de C98 numarasıyla; düzelince kapı "listeden çıkar" diye kırmızı olur.
   Sabotaj: beklenen değerleri boz → kırmızı.
10. `docs/drivers/codex98_ilerleme.md`, `docs/drivers/codex98_bulgular.md` (her kusur: en küçük örnek, beklenen, gözlenen, kök işlev tahmini, önem sırası); draft PR.

## Ek havuz (yalnız 1–10 bittiyse)
1. Tanı iletisi niteliği: 200 rastgele tek belirteç hatasında ilk tanı doğru yeri ve nedeni söylüyor mu; en kötü 30 için öneri metni. 2. `--check` ile `--llvm` arasındaki ret farkları.
