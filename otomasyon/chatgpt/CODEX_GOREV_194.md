# CODEX GÖREVİ 194 — Vektör yerleşiklerini derleyiciye ekle (dalga 191’in devamı)

**1.0 ölçütü: H0 / H1.6 (hız)**.

**Durum:** Dalga 191 sınama kâhinini (`tests/vektor191/`), ad tablosunu ve C191-001…004'ü hazırladı; derleyiciye istemdeki yasak yüzünden dokunmadı. Bu dalgada `selfhost/codegen.kem` izni GERÇEKTİR (aşağıda). Ad ve anlam 191'in tablosudur; kâhin aynen kullanılır, yerleşik gelince KEMGU'daki örnek işlev yerleşikle değişir. Hedef: bayt tablosu, maske ve dört şeritli genişletme ARM64 ve x86_64'te en çok birkaç komut (bugün 63/112, 15/18, 2/7); süzme SIMD C'nin %34'ünden en az %80'ine.

**Neden:** Dalga 185 ve 187 kitaplığın yavaş kalan yerlerinde aynı üç eksiğe çarptı: (C185-001) `vektör<tam32,4> olarak vektör<tam64,4>` E002; (C185-002) şerit karıştırma yok; (C187-002) karşılaştırma sonucundan tek tamsayı maskesi yok. JSON metni C'nin %15'i, bayt sayma %17'si, düzenli ifade %23'ü hızında.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DERLEYİCİ İZNİ (kullanıcı onayı 28.12):** İzlenen `selfhost/codegen.kem` dosyasını kendi dalında değiştirebilirsin. Sınırları:
- Yalnız yeni vektör yerleşikleri ve vektörden vektöre `olarak`. Bugün geçerli hiçbir programın kabulü, tanısı ve `--llvm` çıktısı değişmez. Yeni adlar kullanıcı işleviyle GÖLGELENEBİLİR olsun (D-787), ayrılmış ada eklenmesin; mümkün değilse C194-xxx yaz ve durumu açıkla.
- Tip, sahiplik, bölge, tahliye, sınır denetimi ve görev kurallarına dokunma. Vektör belleğe yalnız var olan `vektor_yukle`/`vektor_sakla` (sınır denetimli) yoluyla gider. Gizli (`sabitsüre`) değerde yeni yerleşik ya sabit süreli kalır ya da tanı verir; sessizce gizliliği düşürme.
- Şerit dizini, kaydırma ve öğe türü yanlışsa derlemede ret ya da çalışmada panik; LLVM'in belirsiz değeri (poison/undef) hiçbir girdide görünmez. Hedefin tablo komutunun aralık dışı davranışı iki mimaride AYNI ve tanımlı olsun.
- `tohum/` değişmez; kaynak tohumdaki eski derleyiciyle derlenir (yeni yerleşikler `selfhost/` içinde kullanılmaz).
- Başka bir ajan aynı dosyada döngü ve takma ad bilgisini değiştiriyor. İlgisiz satırları biçimlendirme; fark küçük kalsın.

**DOKUNMA:** `src/`, `stdlib/`, `runtime/`, `drivers/`, `editor/`, `test/check_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2 (derleyici bağlaması 5–10 dakika sürebilir, bekle); tam, geniş ve dayanıklılık takımı yok.
**DALGA TABANI:** `codex/dalga194` dalının ilk commit'i (taban `h0/vektor`: `h0/tavan` + dalga 191).
**KAPSAM:** `selfhost/codegen.kem` (yukarıdaki sınırla), `test/cg_korpus/cg_vek194_*.kem` (yalnız yeni), `tests/vektor191/**`, `tests/vektor194/**`, `tests/drivers/mk/194-*.mk`, `test/altin/` ve `tools/altin/` (yalnız yeni örneklerin satırları), `belgeler/dil/KEMGU_Dil_Tanimi_1.0.md` ve `belgeler/kitap/` (yalnız vektör yerleşikleri bölümü), `docs/drivers/codex194*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/194-*.tsv`, üretilen haritalar.

1. Yerleşikler: şerit sayısı aynı genişletme ve daraltma (`olarak`; tamsayı daraltma skaler `olarak` ile bit bit aynı, kesirli→tamsayı da), alt/üst yarı alma ve birleştirme, sabit dizinli karıştırma, değişken dizinli bayt tablosu (`vektör<dtam8,16>`), maskeden tamsayıya, maskede "herhangi/hepsi", bit sayma. Her birinin adını var olan `vektor_*` düzenine uydur; gerekçeli ad tablosu.
2. Her yerleşik için skaler eşdeğeriyle karşılaştırma: bütün öğe türleri ve genişlikler, uç değerler, en az 100 bin rastgele girdi; ARM64 yerli, x86_64 en azından IR ve makine kodu (`llc`/`clang -S`) düzeyinde, qemu-user varsa koşturarak. `-O0` ve `-O2` aynı.
3. Üretilen makine kodu: genişletme, tablo ve maske tek ya da birkaç komut; döngüye açılan yerleşik kırmızı.
4. Tip denetimi: yanlış şerit sayısı, yanlış öğe türü, sabit olmayan dizin, gizli değer; her ret için bozma.
5. Kazanç: bayt sayma, süzme (karıştırma tablosuyla), UTF-8 kod noktası sayma ve JSON kaçış taramasının küçük örnekleri `tests/vektor191/` içinde KEMGU ile yazılsın; elle yazılmış SIMD C ile MB/sn karşılaştırması. Hedef: SIMD C'nin en az %80'i.

Kapanış: `calistir_vektor194` (60 sn'den kısa), `docs/drivers/codex194_bulgular.md`, `otomasyon/chatgpt/codex194_ilerleme.md`, envanter `docs/drivers/codex194_belgeler.tsv`. Yeşil: `calistir_vektor194 calistir_vektor191 calistir_codegen_bootstrap calistir_altin_cikti calistir_altin_sonuc calistir_asan_matris calistir_dil_tanimi calistir_kabul155 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari calistir_belge154 calistir_tarif_tasinabilir lint` (`git fetch` yapma).
