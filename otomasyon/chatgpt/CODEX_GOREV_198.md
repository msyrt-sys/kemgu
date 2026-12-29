# CODEX GÖREVİ 198 — Kitaplık lig tablosu: her genel işlev C'ye karşı, en geridekiler öne

**1.0 ölçütü: H0 / H1.6 (hız)**.

**Neden:** Dalga 195 ve ardından gelen D-1616 (`metin_baytlari` artık `strlen` ile) bayt sayma, JSON ve düzenli ifadeyi 2,4–7,6 kat hızlandırdı. Kök, kitaplığın kendisi değil altındaki gizli maliyetti. Bugünkü oranlar (SIMD C = %100): `metin.say` %76, bayt %54, JSON dizgisi %45, sabit sınıf araması %33. Kitaplığın geri kalanı hiç C ile ölçülmedi. Hedef: ölçülen her işlev aynı işi yapan C'nin en az %80'i; ulaşılamayanın nedeni (kitaplık, derleyici, çalışma zamanı) tek cümleyle ve kanıtla yazılı.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex195_bulgular.md`.
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**KİTAPLIK İZNİ:** `stdlib/**`. Genel işlevlerin adı, imzası, sonucu, hata iletisi ve panik davranışı bit bit aynı kalır. `güvensiz` ekleme. `vektor_tablo` kullanma (G616).

**DOKUNMA:** `src/`, `selfhost/`, `runtime/`, `drivers/`, `tohum/`, `editor/`, `belgeler/dil/`, `test/kullanici/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, QEMU yok; tam, geniş ve dayanıklılık takımı yok. Üretilen programları bellek sınırı altında koştur.
**DALGA TABANI:** `codex/dalga198` dalının ilk commit'i (taban `h0/metin-hizli`).
**KAPSAM:** `stdlib/**`, `test/stdlib/**`, `tests/stdlib/**`, `tests/lig198/**`, `tools/belge/sozlesme.tsv`, `belgeler/stdlib/README.md` (yalnız sözleşme aracıyla), `tests/drivers/mk/198-*.mk`, `test/altin/` (yalnız araçla), `docs/drivers/codex198*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/198-*.tsv`, üretilen haritalar.

1. Lig tablosu: kitaplığın bütün genel işlevlerini say; veri boyuyla büyüyen her birini üç boyda (küçük, 8 KiB, 1 MiB; anlamsızsa yaz) C karşılığıyla ölç. C aynı girdiyi işler, aynı çıktıyı üretir, aynı hataları denetler; "yalnız sayan" C kullanma. Araç: tek komutla yeniden koşar, tablo `docs/drivers/codex198_lig.tsv`.
2. En geride olan 20 işi hızlandır: önce karmaşıklık, sonra gizli kopya ve dönüşüm (aynı metni birden çok kez diziye çevirme, bayt bayt metin biriktirme), sonra vektör. Her iş ayrı commit, kazanmayan geri alınır.
3. Kitaplıkta giderilemeyenler: derleyici ve çalışma zamanı için C198-NNN; en küçük program, üretilen komutlar, beklenen kazanç. Çalışma zamanı ve derleyici önerilerini `docs/drivers/codex198_yamalar/` altında yama olarak ver, uygulama.
4. Dalga 195'in kalan üç işi: JSON dizgisi, sabit sınıf araması ve hazır dizide bayt sayma (%66) yeniden.
5. Eşlik: değişen her işlevde eski kitaplıkla en az 100 bin girdi; bozuk UTF-8, boş, blok sınırları.

Kapanış: `calistir_lig198` (60 sn'den kısa; komut sayısı tavanları, eşlik örneklemi, bozmalar), `docs/drivers/codex198_bulgular.md`, `otomasyon/chatgpt/codex198_ilerleme.md`, envanter `docs/drivers/codex198_belgeler.tsv`. Yeşil: `calistir_lig198 calistir_hiz195 calistir_hiz187 calistir_hiz175 calistir_hiz180 calistir_hiz172 calistir_altin_cikti calistir_altin_sonuc calistir_asan_matris calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari calistir_belge154 calistir_tarif_tasinabilir lint` ve kitaplık kapıları (`git fetch` yapma).
