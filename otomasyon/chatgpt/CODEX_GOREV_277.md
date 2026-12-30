# CODEX GÖREVİ 277 — Derleme süresi, üçüncü tur

**1.0 ölçütü: H1**.

**Neden:** Yeni hız kuralları (dalga 265, 276) üretilen metni büyüttü; lig işlerinde LLVM üretimi %14,65 uzadı. Derleme süresi dilin günlük hissi.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex250_bulgular.md`, `docs/drivers/codex276_bulgular.md`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

**DERLEYİCİ İZNİ (kullanıcı onayı 28.12):** bu dalgada `selfhost/codegen.kem` DEĞİŞTİRİLİR; yalnız derleyicinin kendi hızı ve belleği. Bütün korpusta üretilen IR bayt bayt aynı kalmalı; kabul/ret ve iletiler aynı. Önbellek eklenirse geçersiz kılma noktalarının tam listesi belgeye yazılır. Eski tohumla kurulmalı, iki kuşak aynı.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `stdlib/`, `drivers/`, `test/kullanici/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga277` dalının ilk commit'i (taban `h0/k121`).
**KAPSAM:** `selfhost/codegen.kem`, `tests/derhiz277/**`, `tests/derhiz250/**`, `test/altin/` (yalnız araçla), `tests/drivers/mk/277-*.mk`, `docs/drivers/codex277*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/277-*.tsv`, üretilen haritalar.

1. Derleyicinin kendisi, kabuk, masaüstü ve 34 lig işi için evre evre komut dökümü.
2. En pahalı on işlev.
3. En az üç iyileştirme; her biri komut sayısıyla kanıtlı.
4. Tepe bellek.
5. Küçük dosyada `--check` gecikmesi (düzenleyici).
6. Kapı `calistir_derhiz277` (60 sn): sabit komut tavanı.

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C277-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex277_yamalar/`.

Kapanış: `docs/drivers/codex277_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex277_ilerleme.md`, envanter `docs/drivers/codex277_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_derhiz277 calistir_derhiz250 calistir_lig276 calistir_codegen_bootstrap calistir_altin_cikti calistir_altin_sonuc calistir_tani269 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
