# CODEX GÖREVİ 275 — Düzenleyici desteği: yeni tanılar ve gezinme

**1.0 ölçütü: H3**.

**Neden:** Dalga 269 iletileri ve ikinci konumları iyileştirdi; dil sunucusu bunları düzenleyiciye tam taşımıyor olabilir.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex255_bulgular.md`, `docs/drivers/codex269_bulgular.md`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

Derleyici kaynağı bu dalgada değişmez; gerekiyorsa öneri yaz. Paket indirme yok.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/codegen.kem`, `stdlib/`, `drivers/`, `test/kullanici/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga275` dalının ilk commit'i (taban `h0/k121`).
**KAPSAM:** `selfhost/` içindeki dil sunucusu dosyaları (codegen.kem hariç), `editor/**`, `tests/lsp275/**`, `belgeler/` içindeki düzenleyici kılavuzu, `tests/drivers/mk/275-*.mk`, `docs/drivers/codex275*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/275-*.tsv`, üretilen haritalar.

1. 264 ret örneğini dil sunucusundan geçir: ileti, yer, ikinci konum, yardım satırı.
2. Hızlı düzeltme: yazım önerisi ve eksik değişken bildirimi.
3. Tanıma git, başvurular, yeniden adlandırma: çok dosyalı projede doğruluk.
4. Yazarken gecikme: 1.000, 10.000 ve 50.000 satır; bellek.
5. Yarım yazılmış kodda dayanıklılık.
6. Kapı `calistir_lsp275` (60 sn).

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C275-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex275_yamalar/`.

Kapanış: `docs/drivers/codex275_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex275_ilerleme.md`, envanter `docs/drivers/codex275_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_lsp275 calistir_lsp255 calistir_tani269 calistir_ilkgun159 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
