# CODEX GÖREVİ 180 — Eşlem, küme ve kripto kitaplığının hızı

**1.0 ölçütü: H0** (hız, projenin üç kurucu ilkesinden biri).

**Neden:** Dalga 172 (`docs/drivers/codex172_bulgular.md`) en pahalı işlemleri sıraladı: eşlemde olmayan anahtarı arama 67 ns, metin değiştirme 45, bulma 36, güncelleme 34 ns; karma tablo C'nin 1,7 katı. Gemini 30 (`~/kemgu_benim/hiz_os/gemini30.md`, ölçülmemiş) 12 ve 18: kripto işlevleri her blokta tablo ve geçici dizi ayırıyor, matris çarpımı sütun boyunca okuyor. Dalga 175 kalan kütüphaneyi yaptı, yineleme.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**İZİN (bu dalgaya özel):** `stdlib/**` düzenlenebilir.
**DOKUNMA:** `src/`, `selfhost/`, `runtime/`, `tohum/`, `drivers/`, `editor/`, `belgeler/dil/`, `test/kullanici/**`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda en çok iki QEMU; tam, geniş ve uzun dayanıklılık takımı yok.
**DALGA TABANI:** `codex/dalga180` dalının ilk commit'i.
**KAPSAM:** `stdlib/**`, `tests/hiz180/**`, `tests/drivers/mk/180-*.mk`, `docs/drivers/codex180*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/180-*.tsv`, üretilen haritalar.

Her madde: (1) bulgu güncel kodda doğru mu, (2) sayaçla ÖNCE ölç, (3) en dar onarım, (4) SONRA ölç, (5) davranış aynı, (6) onarımı geri alınca kapı kırmızı. Kazancı ölçülemeyen değişikliği geri al ve öyle yaz.

1. Eşlem ve tablo: yoklama adımı, kova dolum oranı, silinmiş yuva (mezar taşı) birikimi, karma işlevinin maliyeti ve kalan alma. Sıra ve belgelenmiş davranış değişmez. Kötü dağılımlı anahtarlarda en kötü durum bugünkünden kötü olmasın. Ölçü: `tools/hiz` takımı ve işlem başına ns, önce/sonra; hedef en az 1,5 kat.
2. Özet ve akış işlevleri: sabit tablolar ve çalışma dizileri blok başına değil çağrı başına bir kez. Standart sınama vektörlerinin hepsi yeşil. **Sabit süre özelliği bozulamaz:** gizli veriye bağlı dal ya da indis eklenmez, `sabitsüre` işaretleri kalır, `calistir_ct_bariyer` ve ilgili kapılar yeşil.
3. Matris çarpımı döngü sırası (kesirli toplama sırası değişirse sonuç bitleri değişir: aynı sıra korunmalı, i-k-j her öğe için aynı toplama sırasını verir; bit eşitliğini sına).
4. Bellek: her değişiklikte 10 kat girdide tepe bellek; döngü başına artış yok.
5. Kütüphane eski tohum derleyicisiyle de derlenmeli (`calistir_codegen_bootstrap`). Bulduğun derleyici kusurunu onarma, C180-00n olarak yaz.

Kapanış: `calistir_hiz180` (3 dakikadan kısa, sayaç tabanlı), `docs/drivers/codex180_bulgular.md` (madde başına önce/sonra), `otomasyon/chatgpt/codex180_ilerleme.md`, envanter `docs/drivers/codex180_belgeler.tsv`. Yeşil: `calistir_hiz180 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari calistir_belge154 calistir_tarif_tasinabilir lint` ve değişen parçaların bütün kapıları (`git fetch` yapma). Ayrıca `calistir_stdlib*`, `calistir_ct_bariyer`, `calistir_modul_cifti`.
