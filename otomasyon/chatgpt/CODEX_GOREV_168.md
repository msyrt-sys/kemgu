# CODEX GÖREVİ 168 — Dil sunucusunun uzun oturumda büyüyen belleği (G540)

**1.0 ölçütü: H4 (bellek), H3.** Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**Neden:** `tests/girdi98/oturum.py` (`girdi98_genis`) 14.400 adımlık oturumda "RSS açıklığı 2 MiB üzerinde" ile kırmızı. RSS düz çizgiyle büyüyor: 6.080 → 8.544 KiB, adım başına yaklaşık 0,18 KiB. Önceki sürümde de aynıydı. Ayrıntı `LOOP.md` sonunda, G540.

**DERLEYİCİ İZNİ (kullanıcı onayı 28.12):** `selfhost/codegen.kem` dosyasını kendi dalında değiştirebilirsin. Sınırları:
- Yalnız dil sunucusunun (`--lsp`) istek döngüsü, açık belge kaydı ve istekler arası yaşayan verisi. `--check`, `--checkdump`, `--llvm` çıktısı hiçbir programda değişmez; sunucunun yanıt içeriği ve sırası değişmez.
- Tip, sahiplik, bölge, tahliye, sınır denetimi ve görev kurallarına dokunma. Gördüğün başka kusuru C168-xxx yaz, ONARMA.
- `tohum/` ve `runtime/` değişmez. Kaynak, tohumdaki eski derleyiciyle derlenebilir kalır. İlgisiz satırları biçimlendirme; fark küçük kalsın.

**DOKUNMA:** `src/`, `stdlib/`, `runtime/`, `drivers/`, `tohum/`, `editor/`, `belgeler/dil/`, `test/kullanici/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga168` dalının ilk commit'i. Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, QEMU yok, tam ve geniş takım yok. Elle koşulan her program 2 GiB bellek sınırı altında.
**KAPSAM:** `selfhost/codegen.kem` (yukarıdaki sınırla), `tests/girdi98/**`, `tests/lsp168/**`, `tests/drivers/mk/168-*.mk`, `tests/drivers/mk/110-mk-takim.mk` (tek satır), `docs/drivers/codex168*`, `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/168-*.tsv`, üretilen haritalar.

1. Önce ölç, sonra değiştir. Büyüme hangi istek türünden geliyor (didOpen, didChange, didSave, didClose, sorgular), belge boyuna, tanı sayısına ve bağımlı belge sayısına bağlı mı? Her tür tek başına en az 20.000 kez; adım başına bayt. Çalışma zamanının ayırıcı parçalanması mı, tutulan nesne mi ayır (ayırma ve bırakma sayıları).
2. Tutulan her veri için ömür tablosu: nerede doğar, ne zaman bırakılmalı, bugün ne zaman bırakılıyor.
3. En küçük düzeltme. Hedef: 100.000 adımda ısınmadan sonra eğim sıfır (ölçüm gürültüsü içinde). `oturum.py` eşiği GEVŞETİLMEZ.
4. Kısa kapı: takıma girecek kadar hızlı (≤ 20 sn), küçük bir büyümeyi yakalayan bir eğim sınaması; uzun hâli `test_dayaniklilik`te kalsın. RSS'in sayfa adımlarına duyarsız olsun.
5. Doğruluk: `--checkdump` ve `--llvm` çıktısı izlenen bütün `.kem` dosyalarında önce/sonra bayt bayt aynı (kaç dosya, kaç fark). Mevcut LSP kapıları yeşil: `calistir_girdi98 calistir_lsp_kahin` ve `tests/drivers/mk` içindeki 153, 159, 160 kapıları. Yanıt gecikmesi önce/sonra.
6. Bozma: her düzeltmeyi tek tek geri al, kısa kapı kırmızı.
7. `codex168_ilerleme.md`, `docs/drivers/codex168_bulgular.md`. `calistir_uretilenler calistir_kapi_kayit calistir_kapi_kapsam calistir_kapi_butcesi calistir_belge_baglari calistir_codegen_bootstrap lint` yeşil (`git fetch` yapma).
