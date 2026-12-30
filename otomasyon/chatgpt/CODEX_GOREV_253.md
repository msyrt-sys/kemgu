# CODEX GÖREVİ 253 — x86_64 çekirdek ilkelleri

**1.0 ölçütü: H0**.

**Neden:** Çekirdekte kopyalama, sıfırlama ve metin karşılaştırma ARM64'te elden geçti; x86_64 tarafı aynı işleri daha çok komutla yapıyor.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `runtime/mimari/x86_64/`, `docs/drivers/codex231_bulgular.md` özeti.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

Yalnız taban x86-64 komut kümesi; ek yetenek CPUID ile sorulmadan kullanılmaz. Yazmaç saklama kuralları (kesme bağlamı dâhil) kanıtlanmalı.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `stdlib/`, `drivers/`, `test/kullanici/masaustu.kem`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga253` dalının ilk commit'i (taban `h0/k120`).
**KAPSAM:** `runtime/mimari/x86_64/**`, `tests/x86ilkel253/**`, `tests/drivers/mk/253-*.mk`, `docs/drivers/codex253*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/253-*.tsv`, üretilen haritalar.

1. İki mimarinin ilkellerini boy boy karşılaştır (1 bayt – 1 MiB).
2. Kopyala, taşı, doldur, karşılaştır.
3. Sayfa sıfırlama ve sayfa kopyalama.
4. Kesme giriş/çıkışında gereksiz saklama.
5. Eşlik: 200 bin rastgele boy, hiza ve örtüşme; taşma bekçileri.
6. Kapı `calistir_x86ilkel253` (60 sn).

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C253-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex253_yamalar/`.

Kapanış: `docs/drivers/codex253_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex253_ilerleme.md`, envanter `docs/drivers/codex253_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_x86ilkel253 calistir_surec242 calistir_bm_x86_donanim calistir_bm_x86_kabuk_tahliye calistir_bm_x86_disk calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
