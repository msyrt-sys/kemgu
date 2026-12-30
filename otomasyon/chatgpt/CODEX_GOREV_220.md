# CODEX GÖREVİ 220 — Belgeler ve ilk kullanım: dili bilmeyen biri bir günde program yazabilsin

**1.0 ölçütü: H8**.

**Neden:** 1.0 için kitap, kitaplık başvurusu, hata sözlüğü ve kurulum eksiksiz olmalı. 29.12'de onaylanan yirmi dil kararı ve yeni hız kuralları belgelere tam işlenmedi.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `belgeler/KEMGU_1.0_Hedefi.md` H8, `belgeler/Surum_Notlari_1.0.md`, `tests/belge154/`, `tests/ilkgun159/`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.



**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `stdlib/**/*.kem` gövdeleri, `drivers/`, `test/kullanici/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga220` dalının ilk commit'i (taban `h0/k118-onar`).
**KAPSAM:** `belgeler/**` (`belgeler/dil/` yalnız bağ ve yazım; kural değişikliği yok), `docs/**`, `README.md`, `tests/belge220/**`, `test/kitap*`, `tests/drivers/mk/220-*.mk`, `docs/drivers/codex220*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/220-*.tsv`, üretilen haritalar.

1. Kitap: her bölümün her örneği derlenip koşulsun, çıktısı metinle aynı olsun. Eksik bölümleri yaz: hızlı kod yazma, çok görevli program, C'den ve Rust'tan geçenler için, çekirdekte KEMGU.
2. Hata sözlüğü: derleyicinin verdiği HER tanı kodu için neden, en küçük yanlış örnek, düzeltilmişi. Kapı ikisini de derler; kaynakta olup sözlükte olmayan kod kırmızıdır.
3. Kitaplık başvurusu: her genel işlev için bir cümle, karmaşıklık, panik koşulu, örnek.
4. İlk gün: temiz bir klasörde kurulumdan ilk programa kadar yazılı adımları birebir uygulayan sınama.
5. Sadelik: uzun cümle, açıklanmamış terim ve bayat sayı avı. KEMGU-OS kullanma kılavuzu (masaüstü, kabuk, altı uygulama).
6. Belirtim ile derleyici davranışı arasında gördüğün her çelişki C220-NNN.

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C220-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex220_yamalar/`.

Kapanış: `docs/drivers/codex220_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex220_ilerleme.md`, envanter `docs/drivers/codex220_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_belge154 calistir_belge_baglari calistir_kitap calistir_dil_tanimi calistir_kucuk142 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
