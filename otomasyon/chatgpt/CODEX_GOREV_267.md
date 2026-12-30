# CODEX GÖREVİ 267 — Sürücü konak kapısının süresi

**1.0 ölçütü: H7**.

**Neden:** `calistir_surucu_konak` tek başına 10–12 dakika sürüyor ve paralel takımın son bitenlerinden.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `tests/drivers/mk/110-mk-takim.mk`, `docs/drivers/codex243_bulgular.md`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

Hiçbir denetim zayıflatılmaz: girdi kümesi, bozma sayısı ve eşik aynı.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `stdlib/`, `drivers/`, `runtime/`, `test/kullanici/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga267` dalının ilk commit'i (taban `h0/k121`).
**KAPSAM:** `tests/**`, `tools/kapi/**`, `tools/kosucu/**`, `tools/altin/**`, `test/olcum/agirlik182.tsv`, `tests/drivers/mk/267-*.mk`, `docs/drivers/codex267*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/267-*.tsv`, üretilen haritalar.

1. Şemsiyenin altındaki her hedefin süresi ve işlemci kullanımı.
2. Bağımsız parçaları ayrı make hedeflerine böl, `-j` ile koşabilsin.
3. Yinelenen derlemeyi özet anahtarlı önbelleğe al.
4. Tek çekirdekte bekleyen bozma döngülerini sınırlı paralel yap.
5. Önce/sonra: `-j1`, `-j4`, `-j8`; hedef `-j4` altında 4 dakika.
6. Kapı `calistir_konak267` (30 sn): kapsam eşliği, hiçbir alt hedef düşmemiş.

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C267-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex267_yamalar/`.

Kapanış: `docs/drivers/codex267_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex267_ilerleme.md`, envanter `docs/drivers/codex267_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_konak267 calistir_surucu_konak calistir_takim243 calistir_kapi_kayit calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
