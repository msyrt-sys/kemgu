# CODEX GÖREVİ 206 — Kitaplık ligi, üçüncü tur: JSON yazma, sıralı birleştirme, metin arama, kısa girdiler

**1.0 ölçütü: H0 / H1.6 (hız)**.

**Neden:** Dalga 202 sonrası zor 90 ölçümün 49'u hâlâ C'nin %80'inin altında (`docs/drivers/codex202_lig.tsv`). Kitaplıkta kalan gruplar: `json.yaz` %6 / %46 / %38 (64 B / 8 KiB / 1 MiB), `metin.cift` %5 / %23 / %24, `sirali.birlestir_sirali` %39 / %57, `metin.indeks` %25 / %44 / %30, `son_indeks`, `bul_tum`, `degistir_ilk` 64 B %28, `kod_noktalari` %40, `obek_kur` %69, `dizi_karsilastir` 64 B %24, `esit_mi` 64 B %52. Hedef: her satır ≥%90, 8 KiB ve üstünde C'yi geçmek.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex202_bulgular.md`, `docs/drivers/codex202_lig.tsv`.
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**KİTAPLIK İZNİ:** `stdlib/**` (aşağıdaki hariç). Genel işlevlerin adı, imzası, sonucu, hata iletisi ve panik davranışı bit bit aynı kalır. `güvensiz` ekleme. `vektor_tablo` kullanma (G616).

**DOKUNMA:** `stdlib/kripto/**`, `stdlib/dizi.kem` içindeki kapanış alan işlevler (dalga 201), `src/`, `selfhost/`, `runtime/`, `drivers/`, `tohum/`, `editor/`, `belgeler/dil/`, `test/kullanici/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, QEMU yok; tam, geniş ve dayanıklılık takımı yok. Üretilen programları bellek sınırı altında koştur.
**DALGA TABANI:** `codex/dalga206` dalının ilk commit'i (taban `h0/k118-onar`).
**KAPSAM:** `stdlib/**`, `test/stdlib/**`, `tests/stdlib/**`, `tests/lig198/**` (ölçüm tabanı ve yeni satırlar), `tests/lig202/**`, `tests/lig206/**`, `tools/belge/sozlesme.tsv`, `belgeler/stdlib/README.md` (yalnız sözleşme aracıyla), `tests/drivers/mk/206-*.mk`, `test/altin/` (yalnız araçla), `docs/drivers/codex206*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/206-*.tsv`, üretilen haritalar.

1. JSON yazma: boy önceden sayılıp tek tampona yazılsın; kaçışsız metin aralıkları blok hâlinde aransın ve kopyalansın; sayılar geçici metin kurmadan yazılsın. Çıktı bayt bayt aynı.
2. Sıralı birleştirme ve `metin.cift`: tek ayırma, öngörülemeyen dal yerine seçim; `obek_kur` aşağıdan yukarı kurulum, eşit anahtarlarda aynı sonuç.
3. Metin arama ailesi (`indeks`, `son_indeks`, `bul_tum`, `degistir_ilk`, `kod_noktalari`): 64 baytın altında kopyasız kısa yol; uzunda ilk ve son bayt eşliği vektörle. C karşılığının ne kullandığını (`memmem` mi, düz döngü mü) tabloya yaz; ikisini de ölç.
4. Eşitlik ve karşılaştırma, küçük girdi: 16 öğenin altında tek kapı, artıkta örtüşen son blok.
5. Kısa girdi genel gideri: 64 baytta %80 altındaki her satır için komut sayısını parçala (ayırma, başlık, kapı, kopya) ve en büyük payı azalt.
6. Eşlik: değişen her işlevde eski kitaplıkla en az 100 bin rastgele girdi; bozuk UTF-8, boş, blok sınırı ±1, 1 MiB. Kazanmayan değişiklik geri alınır.
7. `metin.birlestir*`, `metin.tekrarla` ve `dosya.*` satırları çalışma zamanından geliyor (C202-002, C202-003): DOKUNMA, onları Claude yapıyor. Yeni bulgu olursa C206-NNN, en küçük program, yama önerisi `docs/drivers/codex206_yamalar/`.

Kapanış: `calistir_lig206` (60 sn'den kısa; komut sayısı tavanları, eşlik örneklemi, bozmalar), lig tablosunun yeni sütunu, `docs/drivers/codex206_bulgular.md`, `otomasyon/chatgpt/codex206_ilerleme.md`, envanter `docs/drivers/codex206_belgeler.tsv`. Yeşil: `calistir_lig206 calistir_lig198 calistir_hiz195 calistir_hiz187 calistir_hiz175 calistir_hiz180 calistir_hiz172 calistir_altin_cikti calistir_altin_sonuc calistir_asan_matris calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari calistir_belge154 calistir_tarif_tasinabilir lint` ve kitaplık kapıları (`git fetch` yapma).
