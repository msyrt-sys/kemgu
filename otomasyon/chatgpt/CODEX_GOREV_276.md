# CODEX GÖREVİ 276 — Derleyici: C'nin gerisindeki işler, ikinci tur

**1.0 ölçütü: H1**.

**Neden:** 34 işlik tabloda 18 iş C'nin gerisinde. Sınır denetimleri ayrı ele alınıyor; bu dalga denetim dışındaki nedenleri arar.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex265_bulgular.md`, `docs/drivers/codex250_bulgular.md`, `docs/drivers/codex256_bulgular.md`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

**DERLEYİCİ İZNİ (kullanıcı onayı 28.12):** bu dalgada `selfhost/codegen.kem` DEĞİŞTİRİLİR; yalnız hız ve kod üretimi. Dizi sınırı, sıfıra bölme, kaydırma ve sahiplik denetimlerinden hiçbiri kaldırılmaz, taşınmaz, birleştirilmez; tip ve sahiplik kuralları değişmez; kabul/ret aynı. Taşma sarar: `nsw`/`nuw` yeni yere eklenmez. Yeni kurallar yalnız konak hedefinde. Eski tohumla kurulmalı, iki kuşak aynı. Her kural için gerekçeyi kaynağa iki satırla yaz.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `stdlib/`, `drivers/`, `test/kullanici/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga276` dalının ilk commit'i (taban `h0/k121`).
**KAPSAM:** `selfhost/codegen.kem`, `tests/lig276/**`, `tests/lig265/**`, `test/altin/` (yalnız araçla), `tests/drivers/mk/276-*.mk`, `docs/drivers/codex276*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/276-*.tsv`, üretilen haritalar.

1. 18 işin her birinde farkın dökümü: çağrı, bellek erişimi, ayırma, döngü biçimi, denetim.
2. Denetim dışındaki en büyük üç genel neden.
3. Üç kuralı uygula; her biri en az iki farklı işte kazandırmalı.
4. Derleme süresi ve ikili boyutu etkisi.
5. 34 işi yeniden ölç; gerileyen iş kalmasın.
6. Kapı `calistir_lig276` (60 sn).

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C276-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex276_yamalar/`.

Kapanış: `docs/drivers/codex276_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex276_ilerleme.md`, envanter `docs/drivers/codex276_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_lig276 calistir_lig265 calistir_lig217 calistir_lig198 calistir_esdeger calistir_codegen_bootstrap calistir_altin_cikti calistir_altin_sonuc calistir_tani269 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
