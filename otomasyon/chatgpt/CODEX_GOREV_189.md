# CODEX GÖREVİ 189 — Geniş sürücü takımını hızlı konukta (KVM) doğru ölçer hâle getirmek

**1.0 ölçütü: H1.6 / H6** (bütün takımlar birlikte yeşil).

**Neden:** `test_surucu_genis` G6'da (x86_64, KVM) uzun süredir tam koşmadı. 29.12'de ana dalda ve paket 116'da aynı beş kapı tek başına da kırmızı; ürün kusuru kanıtlanmadı, sınamalar yavaş TCG'ye göre yazılmış görünüyor:
- `dalga56-oz` (`tests/qemu/dalga57_olcum.py:28`): konuk içi süre 0 ms çıkıyor, `0 < sure` isteniyor.
- `dalga43-kilit` (`dalga43_masaustu.py:837`): 3100 tik (31 sn) beklenirken bekleme bütçesi vCPU zamanıyla ölçülüyor; konuk boşta uyuduğu için 15 sn konak zamanında vazgeçiliyor.
- `calistir_dalga36_fare` (`dalga33_pencere_kahin.py:161`): `Fare x: 236` beklenirken 237 kalıyor.
- `dalga43-gorev` (`dalga43_gorev.py:148`): `'>'` hücresi (160, 224) gelmiyor.
- `dalga45-muzik` (`dalga43_masaustu.py:1647`): kesit sayısı `[39, 31, 27]`, en az 40 isteniyor.
Tam izler: `~/k116q_g6.log` (116), `~/main31_g6.log` (ana dal); yalnız okunur.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `tohum/`, `editor/`, `belgeler/dil/`, `runtime/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma (KVM doğrulamasını ben yapacağım).
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda en çok iki QEMU; geniş takımın tamamı yok, kapıları tek tek koştur.
**DALGA TABANI:** `codex/dalga189` dalının ilk commit'i (taban `entegre/paket117`).
**KAPSAM:** `tests/qemu/**`, `tests/drivers/**`, `tests/drivers/mk/189-*.mk`, `test/kullanici/**` (yalnız gösterilmiş ürün kusuru), `docs/drivers/codex189*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/189-*.tsv`, üretilen haritalar.

**DEĞİŞMEZ:** eşik büyütmek, iddia silmek ya da "KVM'de atla" çözüm değildir. Sınama kusuru ile ürün kusurunu kanıtla ayır: her kapı için hangi olayın hangi saatle ölçüldüğünü yaz.

1. Beş kapı: nedeni bul (Spark'ta x86 TCG; hızlı konuğu `-icount shift=0`, çok hızlı/çok yavaş konuk zamanı ya da yapay saatle taklit et). Fare bir piksel kayması gerçek yuvarlama ya da kayıp olay kusuru olabilir: göreli olayları tek tek izle. Ses kesit sayısını konuk örnek sayısıyla karşılaştır: eksik ses gerçek kusurdur.
2. Aynı varsayımı taşıyan öteki yerleri tara: vCPU zamanıyla boşta bekleme, `0 < süre`, sabit kare sayısı, "sonraki tikte olur". `tests/qemu/bekle.py` hangi saatin ne zaman kullanılacağını adıyla ayırsın (konuk tiki, vCPU, konak) ve yanlış kullanımı reddetsin.
3. Her düzeltmede bozma: ürün gerçekten bozulunca kapı hâlâ kırmızı, hem hızlı hem yavaş konukta.
4. Geniş takımın kapıları için "en son ne zaman, hangi makinede yeşildi" kaydı tutan küçük araç; bayat kayıt uyarı versin.

Kapanış: `calistir_genis189` (60 sn'den kısa), `docs/drivers/codex189_bulgular.md`, `otomasyon/chatgpt/codex189_ilerleme.md`, envanter `docs/drivers/codex189_belgeler.tsv`. Yeşil: beş kapı ve `calistir_genis189 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari calistir_belge154 calistir_tarif_tasinabilir lint` (`git fetch` yapma).
