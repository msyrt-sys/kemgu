# CODEX GÖREVİ 287 — Metin ve bayt tarama döngüleri, x86 dahil

**1.0 ölçütü: H1**.

**Neden:** Gerçek PC'de `tests/hiz172` tarama işi C'nin 1,5 katı sürüyor (KEMGU 120 ms, clang 79, gcc 80); ARM64'te önde. Ayrıştırıcıların ana döngü biçimi bu.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `tests/hiz172/tarama.kem.in`, `tests/hiz172/tavan_x86_64.tsv`, `docs/drivers/codex276_bulgular.md`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

**DERLEYİCİ İZNİ (kullanıcı onayı 28.12):** bu dalgada `selfhost/codegen.kem` DEĞİŞTİRİLİR; yalnız hız ve kod üretimi. Hiçbir çalışma zamanı denetimi kaldırılmaz, taşınmaz, birleştirilmez; tip ve sahiplik kuralları ile kabul/ret aynı; `nsw`/`nuw` yeni yere eklenmez. x86 makine yok: x86 kodunu `clang --target=x86_64-linux-gnu -O2 -S` ve `llvm-mca -mcpu=znver3,skylake` ile karşılaştır, süre iddiası yazma. Derleyicinin konak hedefi kurallarını x86 için üretmek gerekiyorsa geçici konak dosyasıyla kur, commit'leme. Eski tohumla kurulmalı, iki kuşak aynı.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `stdlib/`, `drivers/`, `test/kullanici/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga287` dalının ilk commit'i (taban `h0/k121`).
**KAPSAM:** `selfhost/codegen.kem`, `tests/tarama287/**`, `test/altin/` (yalnız araçla), `tests/drivers/mk/287-*.mk`, `docs/drivers/codex287*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/287-*.tsv`, üretilen haritalar.

1. Tarama döngüsünün iki mimaride C ile yan yana dökümü; farkın her komutu açıklansın.
2. Aynı biçimde beş gerçek döngü: satır ayırma, sayı okuma, JSON dizgisi, yol ayırma, sözcük sayma.
3. Genel kural; en az üç döngüde kazanç, hiçbir lig işinde gerileme.
4. Dallı ve dalsız biçimin seçim ölçütü.
5. Derleme süresi etkisi.
6. Kapı `calistir_tarama287` (60 sn): iki hedefte komut tavanı.

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C287-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex287_yamalar/`.

Kapanış: `docs/drivers/codex287_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex287_ilerleme.md`, envanter `docs/drivers/codex287_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_tarama287 calistir_lig276 calistir_lig217 calistir_kithiz286 calistir_derhiz277 calistir_kusur282 calistir_esdeger calistir_codegen_bootstrap calistir_altin_cikti calistir_altin_sonuc calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
