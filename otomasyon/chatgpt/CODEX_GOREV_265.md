# CODEX GÖREVİ 265 — Üretilen kodun hızı: denetim dışı kalemler

**1.0 ölçütü: H0**.

**Neden:** Hedef: 34 iş tablosunda C'yi geçmek. Sınır denetimi kuralları ayrı incelemede; bu dalga geri kalan nedenleri alır.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `tests/lig217/`, `docs/drivers/codex217_bulgular.md`, `docs/drivers/codex206_bulgular.md`, `docs/drivers/codex211_bulgular.md`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

**DERLEYİCİ İZNİ (kullanıcı onayı 28.12):** bu dalgada `selfhost/codegen.kem` DEĞİŞTİRİLİR. Yalnız üretilen IR değişir; hiçbir programın kabulü, tanısı, sonucu, panik iletisi, panik sırası ve panikten önceki yan etkisi değişmez. SINIR DENETİMİNE DOKUNMA: kaldırma, taşıma ve birleştirme yok. Tip, sahiplik, bölge, tahliye, görev ve `sabitsüre` kurallarına dokunma. 32 bit sarma, takma ad, kapanış ve küresel yollarını her kuralda ayrı düşün. Kesirli toplamada sıra değişmez, `fma` yok. `-none` hedefinin çıktısı aynı. Eski tohumla kurulmalı, iki kuşak aynı.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `stdlib/`, `drivers/`, `test/kullanici/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga265` dalının ilk commit'i (taban `h0/k120`).
**KAPSAM:** `selfhost/codegen.kem`, `test/cg_korpus/cg_lig265.kem`, `tests/lig265/**`, `tests/lig217/**` (yalnız tavan), `test/altin/` (yalnız araçla), `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `tests/drivers/mk/265-*.mk`, `docs/drivers/codex265*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/265-*.tsv`, üretilen haritalar.

1. 34 iş tablosunu yeniden ölç; geride kalanlarda makine kodunu C ile yan yana koy, nedeni sınıfla.
2. Sınır denetimi dışındaki nedenler: çağrı ve dönüş, yapı kopyası, metin, `eşleş`, kapanış, döngü biçimi, veri düzeni.
3. Kazancı %5 üstü olan kuralları genel biçimde uygula.
4. Her kural için düşman biçimler ve bozma.
5. Eski 15 program gerilemez; ARM64 ve x86_64 ayrı.
6. Kapı `calistir_lig265` (60 sn).

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C265-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex265_yamalar/`.

Kapanış: `docs/drivers/codex265_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex265_ilerleme.md`, envanter `docs/drivers/codex265_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_lig265 calistir_codegen_bootstrap calistir_altin_cikti calistir_altin_sonuc calistir_esdeger calistir_lig198 calistir_lig202 calistir_lig211 calistir_lig217 calistir_lig680 calistir_asan_matris calistir_dizi_sinir_test calistir_perf_bellek calistir_tahliye_dongu calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
