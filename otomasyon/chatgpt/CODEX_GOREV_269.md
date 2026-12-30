# CODEX GÖREVİ 269 — Tanı kalitesi: bütün ret örnekleri

**1.0 ölçütü: H3**.

**Neden:** Dil tanımının 264 ret örneğinde iletiler tek tek gözden geçirilmedi. İyi ileti dilin ilk izlenimi.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex239_sonuc.tsv`, `docs/drivers/codex256_bulgular.md`, `docs/drivers/codex136/kural.md`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

**DERLEYİCİ İZNİ (kullanıcı onayı 28.12):** bu dalgada `selfhost/codegen.kem` DEĞİŞTİRİLİR; yalnız ileti metni, yardım satırı ve tanının gösterdiği yer. Kod, kabul/ret ve geçerli programların IR'ı bayt bayt aynı. Yanlış tanı ya da çökme görürsen küçük ve açık olanı düzelt, kural değişikliği gerekiyorsa öneri yaz. Eski tohumla kurulmalı, iki kuşak aynı.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `stdlib/`, `drivers/`, `test/kullanici/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga269` dalının ilk commit'i (taban `h0/k121`).
**KAPSAM:** `selfhost/codegen.kem`, `tests/tani269/**`, `tests/kusur256/**`, `tests/kusur235/**`, `test/altin/` (yalnız araçla), `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `tests/drivers/mk/269-*.mk`, `docs/drivers/codex269*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/269-*.tsv`, üretilen haritalar.

1. 264 örneği puanla: neyi, nerede, nasıl düzeltirim.
2. En zayıf kırkını düzelt.
3. Tip uyuşmazlığında beklenen ve bulunan tam tip; ikinci konum (bildirim yeri).
4. Benzer ad önerisi (yazım yanlışı): işlev, alan, modül, tip.
5. Tanı seli: tek hatadan doğan ikincil tanılar.
6. Kapı `calistir_tani269` (60 sn).

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C269-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex269_yamalar/`.

Kapanış: `docs/drivers/codex269_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex269_ilerleme.md`, envanter `docs/drivers/codex269_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_tani269 calistir_kusur256 calistir_kusur235 calistir_tani136 calistir_ilkgun159 calistir_uygunluk239 calistir_codegen_bootstrap calistir_altin_cikti calistir_altin_sonuc calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
