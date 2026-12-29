# CODEX GÖREVİ 202 — Kitaplık ligi, ikinci tur: arama, düzenli ifade, matris, karşılaştırma, dosya satırları

**1.0 ölçütü: H0 / H1.6 (hız)**.

**Neden:** Dalga 198 ligi 586 ölçümün 312'sini C'nin %80'ine çıkardı. Kalanların kitaplıktan gelen grupları (8 KiB, C = %100): `regex.derle` %7, `regex.ara`/`eslesir`/`tum_bul` %12–13, `ara_gruplar` %4; `matris.mat_topla` %13, `mat_skaler_carp` %15, `mat_transpoze` %20; `dizi.esit_mi`, `karsilastir.dizi_esit_mi` %14–15, `dizi_karsilastir` %50; `metin.son_indeks` %24, `degistir_ilk` %28, `bul_tum`/`indeks` %36, `kod_noktalari` %26, `tekrarla` %40; `dosya.satir_oku` %13, `oku_satirlar` %31, `uzanti` %20; `sirali.birlestir_sirali` %38, `ist_en_sik` %41, `obek_kur` %42, `json.yaz` %37. Hedef: bu gruplarda C'nin en az %80'i; ulaşılamayanın nedeni kanıtla yazılı.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex198_bulgular.md`, `docs/drivers/codex198_lig.tsv`.
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**KİTAPLIK İZNİ:** `stdlib/**` (aşağıdaki hariç). Genel işlevlerin adı, imzası, sonucu, hata iletisi ve panik davranışı bit bit aynı kalır. `güvensiz` ekleme. `vektor_tablo` kullanma (G616).

**DOKUNMA:** `stdlib/kripto/**`, `stdlib/dizi.kem` içindeki kapanış alan işlevler (dalga 201), `src/`, `selfhost/`, `runtime/`, `drivers/`, `tohum/`, `editor/`, `belgeler/dil/`, `test/kullanici/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, QEMU yok; tam, geniş ve dayanıklılık takımı yok. Üretilen programları bellek sınırı altında koştur.
**DALGA TABANI:** `codex/dalga202` dalının ilk commit'i (taban `h0/k118-onar`).
**KAPSAM:** `stdlib/**`, `test/stdlib/**`, `tests/stdlib/**`, `tests/lig198/**` (ölçüm tabanı ve yeni satırlar), `tests/lig202/**`, `tools/belge/sozlesme.tsv`, `belgeler/stdlib/README.md` (yalnız sözleşme aracıyla), `tests/drivers/mk/202-*.mk`, `test/altin/` (yalnız araçla), `docs/drivers/codex202*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/202-*.tsv`, üretilen haritalar.

1. Kıyas adaleti: listedeki her C karşılığı aynı girdi alanını, aynı denetimi ve aynı çıktı ayrımını yapsın; yapmıyorsa önce C'yi düzelt ve oranı yeniden yaz.
2. Düzenli ifade: desen başına kurulum maliyeti (tek kullanımlık çağrıda komut ve geçiş dizileri), sabit önek ve sabit sınıf aramasında vektör, grupsuz aramada yuva tutmama. Aynı eşleşme (en sol, öncelik) korunur.
3. Metin: ilk ve son bayt eşliğiyle vektörlü alt dizi arama; `metin_baytlari` kopyasını bir çağrıda en çok bir kez yapma; `tekrarla` ve birleştirmelerde tek ayırma.
4. Matris ve karşılaştırma: biçim denetimi bir kez, satırlar vektörle; eşitlikte 16'lık bloklar, ilk farkta doğru sonuç.
5. Dosya satırları: tek okuma, satır başına en çok bir kopya.
6. Eşlik: değişen her işlevde eski kitaplıkla en az 100 bin girdi; bozuk UTF-8, boş, blok sınırı ±1, 1 MiB. Kazanmayan değişiklik geri alınır.
7. Derleyici ya da çalışma zamanından gelenler: C202-NNN, en küçük program, üretilen komutlar, yama önerisi `docs/drivers/codex202_yamalar/`.

Kapanış: `calistir_lig202` (60 sn'den kısa; komut sayısı tavanları, eşlik örneklemi, bozmalar), lig tablosunun yeni sütunu, `docs/drivers/codex202_bulgular.md`, `otomasyon/chatgpt/codex202_ilerleme.md`, envanter `docs/drivers/codex202_belgeler.tsv`. Yeşil: `calistir_lig202 calistir_lig198 calistir_hiz195 calistir_hiz187 calistir_hiz175 calistir_hiz180 calistir_hiz172 calistir_altin_cikti calistir_altin_sonuc calistir_asan_matris calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari calistir_belge154 calistir_tarif_tasinabilir lint` ve kitaplık kapıları (`git fetch` yapma).
