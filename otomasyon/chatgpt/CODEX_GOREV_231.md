# CODEX GÖREVİ 231 — Masaüstü akıcılığı: çizim, pencere ve yazı

**1.0 ölçütü: H4 / H0**.

**Neden:** 1.0 masaüstü içeriyor. Pencere taşıma, metin çizimi ve yeniden boyama için güncel sayı ve tavan yok.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce LOOP.md içinde "masaüstü" geçen son on satır (`grep -n | head`), `belgeler/` içindeki masaüstü kılavuzunun başlıkları.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

Ekran çıktısı piksel piksel aynı kalır. Masaüstü ELF boyutu 1.572.864 baytı geçmez.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `stdlib/`, `drivers/fs/`, `drivers/ag/`, `drivers/disk/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga231` dalının ilk commit'i (taban `h0/k119-onar`).
**KAPSAM:** `test/kullanici/masaustu.kem`, `test/kullanici/*` (masaüstü parçaları), `drivers/ekran/**`, `tests/masa231/**`, `tests/drivers/mk/231-*.mk`, `docs/drivers/codex231*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/231-*.tsv`, üretilen haritalar.

1. Ölçüm: açılış, pencere taşıma, metin kaydırma, menü açma, imleç; konuk komutu ve boyanan piksel; ARM64 ve x86_64.
2. Kirli dikdörtgen: yalnız değişen alanı boya, örtülen alanı boyama.
3. Yazı: harf önbelleği, satır başına tek geçiş; blok kopya ve dolgu için sekiz baytlık yol.
4. İmleç hareketi arka planı yeniden çizdirmesin.
5. Her ekran için eski/yeni piksel eşliği, 10 bin rastgele olay dizisiyle.
6. Kapı `calistir_masa231` (60 sn): komut tavanı, eşlik, bozmalar.

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C231-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex231_yamalar/`.

Kapanış: `docs/drivers/codex231_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex231_ilerleme.md`, envanter `docs/drivers/codex231_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_masa231 dalga43-kilit calistir_bm_x86_kabuk_tahliye calistir_arm_kabuk_tahliye calistir_uyg192 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
