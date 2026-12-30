# CODEX GÖREVİ 241 — PC çekirdek, ölçüm ve belge kapılarının onarımı

**1.0 ölçütü: H7**.

**Neden:** Paket 119 kapı turunda altı kapı daha kırmızı; iki makinede de tekrarlanıyor.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex233_yamalar/` (C233-009), `docs/drivers/codex239_yamalar/`, `docs/drivers/codex238_yamalar/`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

Önce kökü bul, sonra düzelt. Kusur üründeyse ürünü düzelt; sınama eski davranışı bekliyorsa beklentiyi yeni davranışın ÖLÇÜLMÜŞ gerekçesiyle güncelle. Hiçbir denetimi kaldırma, eşiği gerekçesiz gevşetme; her düzeltilen kapı bozmayla hâlâ kırmızı olabilmeli. Her kapı için bulguda bir satır: kök, ürün mü sınama mı, kanıt.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `test/kullanici/masaustu.kem`, `stdlib/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga241` dalının ilk commit'i (taban `h0/k119-onar`).
**KAPSAM:** `tests/qemu/**`, `tests/drivers/**`, `tests/hiz*/**`, `tests/lig*/**`, `tools/**`, `belgeler/**`, `ornekler/**`, `test/*_harness.sh`, `test/ornekler/kem_os_x86_*`, `runtime/mimari/x86_64/**`, `tests/onarim241/**`, `tests/drivers/mk/241-*.mk`, `docs/drivers/codex241*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/241-*.tsv`, üretilen haritalar.

1. `calistir_bm_x86_donanim`: kaynak sayacı beklentisi; `calistir_bm_x86_kaynak_cocuk_bolum_1` ve `_6`: çocuk ve ana sayacı eşit beklenirken 3594 fark.
2. `calistir_bm_x86_disk`: kesme noktaları artık ölçülen istek sayısından seçiliyor (`tests/drivers/fs/guckes_kahin.py`), sonraki `assert` düşüyor.
3. `calistir_surucu_konak`: HIZ175 `tablo_bul`, `tablo_koy`, `tablo_sil` ve öteki alt hedefler; `calistir_hiz174` (C238-001).
4. `calistir_hiz195`: `regex` bozmasının aradığı kaynak metni değişti; bütün bozma satırlarını güncel `stdlib/` kaynağına uydur.
5. `calistir_belge154`: `belgeler/ornekler/` için yedi hata (dizin kaydı ve `--dosya` bayrağı).
6. Kapı `calistir_onarim241` (30 sn): düzeltilen beklentilerin birim sınaması ve bozmalar.

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C241-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex241_yamalar/`.

Kapanış: `docs/drivers/codex241_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex241_ilerleme.md`, envanter `docs/drivers/codex241_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_onarim241 calistir_bm_x86_donanim calistir_bm_x86_disk calistir_surucu_konak calistir_hiz195 calistir_hiz174 calistir_belge154 calistir_uretilenler calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
