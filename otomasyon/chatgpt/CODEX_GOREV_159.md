# CODEX GÖREVİ 159 — Derleyici: ilk günün yazım hataları doğru öneriyi alsın, düzenleyici komşu dosyayı izlesin

**1.0 ölçütü: H1** (H1.3 komut satırı ve tanılar, H1.4 dil sunucusu; `tools/kabul/olcut.tsv`).

**Neden:** C, Rust, Python ya da Go bilen biri KEMGU'da ilk gün `!a`, `a && b`, `x += 1`, `i++`, `return x;`, `if`, `let`, `fn`, `true`, `None`, `==` yerine `=` yazar. Bugün `!a` için ileti "Beklenmeyen karakter. Bu işareti kaldırın veya değiştirin" (L013); oysa cevap "`değil a` yazın". İkinci konu C153-001: düzenleyicide komşu dosya değişince açık tüketicinin tanıları yenilenmiyor (`tests/lsp153/oturum.py Sunucu.test_komsu`).

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". İletiler `docs/drivers/codex136/kural.md`ye uyar: en çok iki kısa cümle, önce ne oldu, sonra ne yazmalı.
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DERLEYİCİ İZNİ (kullanıcı onayı 28.12):** İzlenen `selfhost/codegen.kem` dosyasını kendi dalında değiştirebilirsin. Sınırları:
- Yalnız iki konu: (a) sözcükleyici ve ayrıştırıcı hatalarının İLETİ metni, (b) dil sunucusunun açık belgeleri yeniden incelemesi. Kabul edilen programlar kümesi DEĞİŞMEZ; tanı kodu, satır, sütun, tanı sayısı, çıkış kodu ve `--llvm` çıktısı hiçbir programda değişmez. Yeni söz dizimi, takma ad, `!` ya da `&&` kabulü YOK.
- Tip, sahiplik, bölge, tahliye, sınır denetimi ve görev kurallarına dokunma. Gördüğün başka kusuru C159-xxx yaz, ONARMA.
- `tohum/` değişmez. Kaynak, tohumdaki eski derleyiciyle derlenebilir kalır.
- Başka ajanlar aynı dosyada tip ve kaçış kurallarını değiştiriyor. İlgisiz satırları biçimlendirme, işlevleri taşıma; fark küçük kalsın.

**DOKUNMA:** `stdlib/`, `runtime/`, `drivers/`, `editor/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `tools/kabul/`, `tools/g6/`, `.github/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga159` dalının ilk commit'i. Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2 (derleyici bağlaması 5–10 dakika sürebilir, bekle), QEMU yok, tam takım yok.
**KAPSAM:** `selfhost/codegen.kem` (yukarıdaki sınırla), `tests/ilkgun159/**`, `tests/lsp153/**`, `tests/lsp159/**`, `tests/drivers/mk/159-*.mk`, `tests/drivers/mk/110-mk-takim.mk` (tek satır), `test/altin/` (yalnız bu iletilerin satırları), `test/parse_korpus`, `test/lex_korpus` (yalnız yeni dosya), `belgeler/kitap/15-hatalar.md`, `belgeler/kitap/tani-dizini.md` ve `belgeler/Duzenleyici.md` (yalnız ilgili cümleler), `belgeler/dil/KEMGU_Dil_Tanimi_1.0.md` (yalnız C154-001'in iki cümlesi), `docs/drivers/codex159*`, `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/159-*.tsv`, üretilen haritalar.

1. Ölçüm: 80 kısa program, her biri başka dilden gelen TEK yazım hatası (işaretler, anahtar sözcükler, noktalı virgül ve ayraç eksikleri, `'metin'`, `"a" + 1`, `for i in 0..10`, `x: int`, `->` eksikliği, `;` yerine satır sonu, blok yerine iki nokta). Bugünkü ileti, yönlendiriyor mu (evet/kısmen/hayır), doğru yazım. `docs/drivers/codex159_olcum.tsv`.
2. "Hayır" ve "kısmen" olanların iletisi: işareti ya da sözcüğü adıyla söyler ve KEMGU yazımını verir. Eşleme tek tabloda durur; her satırı bir programla sınanır. Doğru yazım bağlama göre değişiyorsa yanlış öneri verme, genel ileti kalsın. Verilen her öneri uygulanınca programın gerçekten derlendiği sınanır.
3. Tek yazım hatasının ardından gelen artık tanıları say; azaltma tanı sayısını değiştireceği için yalnız raporla.
4. Dil sunucusu (C153-001): komşu dosya kaydedilince ya da açık metni değişince onu doğrudan ya da dolaylı `kullan`an açık belgeler yeniden incelenir ve tanıları yayımlanır. Tüketici olmayan belge incelenmez. Döngüsel `kullan`, silinen komşu, kaydedilmemiş komşu metni, art arda 50 değişiklik, 30 açık belge. Gecikme önce/sonra ölçülür; sunucu belleği 500 değişiklikte büyümez.
5. C154-001: dil tanımındaki iki eski derleyici ifadesi; ardından `python3 -B -X utf8 tools/belge/dilkural129.py --yenile`.
6. Kanıt: değişiklikten önce ve sonra depodaki bütün `.kem` dosyalarında `--checkdump` BİREBİR aynı; iki birleşik çekirdekte `--llvm` BİREBİR aynı. Sonucu sayıyla yaz.
7. Bozma: tablodan silinen satır, yanlış öneri, komşu bildirimini kapatma, tüketici olmayanı da inceleme; her biri kırmızı olmalı.
8. Kapı `calistir_ilkgun159` (1 dakikadan az). `codex159_ilerleme.md`, `docs/drivers/codex159_bulgular.md`. `calistir_ilkgun159 calistir_lsp_kahin calistir_editor153 calistir_altin_cikti calistir_cli_kahin calistir_tani136 calistir_dilkural129 calistir_dil_tanimi calistir_parser_diff calistir_lexer_diff calistir_codegen_bootstrap calistir_kapi_kayit calistir_uretilenler lint` yeşil (`git fetch` yapma).
