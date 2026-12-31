# CODEX GÖREVİ 188 — Uçtan uca derleme süresi: kaynaktan çalışan ikiliye

**1.0 ölçütü: H0 / H1.6 (hız)**.

**Neden:** KEMGU derleyicisi 43 bin satırlık kendi kaynağını yaklaşık bir saniyede IR'a çeviriyor; ama IR'dan ikiliye giden `clang -O2` adımı yüklü makinede dakikalar sürüyor ve tek çekirdekte koşuyor. Kullanıcının beklediği süre bu ikisinin toplamı; tam takımda da yüzlerce kez tekrarlanıyor. Hedef: derleyicinin kendisi ve KEMGU-OS çekirdeği için kaynaktan ikiliye süreyi en az 4 kat kısaltmak, üretilen programın hızı en çok %1 düşerek.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/`, `drivers/`, `tohum/`, `editor/`, `belgeler/dil/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2; paralel derleme ölçümü en çok 8 iş parçacığı ve kısa; tam, geniş ve dayanıklılık takımı yok.
**DALGA TABANI:** `codex/dalga188` dalının ilk commit'i (taban `entegre/paket117`).
**KAPSAM:** `Makefile`, `tools/derleme/**`, `tools/surum/**`, `tests/derleme188/**`, `tests/drivers/mk/188-*.mk`, `docs/drivers/codex188*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `belgeler/` içinde yalnız kurulum ve kullanıcı kılavuzu, `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/188-*.tsv`, üretilen haritalar. Dalga 182 Makefile'daki kapı zamanlamasını değiştirdi: yalnız derleme tariflerine dokun.

1. Ölç: derleyici, kabuk, masaüstü ve 100 satırlık program için adım adım süre (KEMGU → IR, IR ayrıştırma, eniyileme, makine kodu, bağlama; `-ftime-report`), tek ve çok çekirdek, tepe bellek.
2. IR'ı işlev kümelerine böl (`llvm-split` varsa, yoksa kendi bölücün): parçalar koşut derlensin, bağlayıcı birleştirsin. Satır içi alma kaybını önle: küçük ve sıcak işlevler parçalara `available_externally` olarak kopyalansın ya da ThinLTO karşılaştırılsın. Sonuç tekrar üretilebilir olsun (aynı girdi, aynı ikili).
3. Parça önbelleği: anahtarı parçanın IR'ı, bayraklar, derleyici sürümü ve hedef. Bir işlev değişince yalnız ilgili parça derlensin. Bozuk ya da yarım önbellek sessizce kullanılmasın; önbellek boyu sınırlı.
4. Geliştirme kipi: `-O0`/`-O1` ile saniye altı çevrim; bütün çalışma zamanı denetimleri açık kalır. Ne zaman hangi kip, kılavuzda açık.
5. Kapılarda aynı IR'ı tekrar tekrar derleyen yerler aynı önbelleği paylaşsın (temiz koşumda eskiyi kullanmama kuralı korunur).
6. Dil eksikleri (derleyicinin kendisinin modül başına IR vermesi gibi) C188-NNN olarak, beklenen kazançla.

Kapanış: `calistir_derleme188` (90 sn'den kısa: parçalı ve tek parça ikilinin aynı çıktısı, tekrar üretilebilirlik, önbellek bozma sınamaları), `docs/drivers/codex188_bulgular.md`, `otomasyon/chatgpt/codex188_ilerleme.md`, envanter `docs/drivers/codex188_belgeler.tsv`. Yeşil: `calistir_derleme188 calistir_codegen_bootstrap calistir_derleme_olcum calistir_hiz172 calistir_surum143 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari calistir_belge154 calistir_tarif_tasinabilir lint` ve değişen tariflerin kapıları (`git fetch` yapma).
