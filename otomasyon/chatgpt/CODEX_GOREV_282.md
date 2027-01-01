# CODEX GÖREVİ 282 — Birikmiş küçük derleyici bulguları

**1.0 ölçütü: H1**.

**Neden:** Dalgaların `docs/drivers/codex*_yamalar/` klasörlerinde uygulanmamış derleyici önerileri birikti.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex185_bulgular.md` … `docs/drivers/codex281_bulgular.md` içindeki derleyici bulguları.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

**DERLEYİCİ İZNİ (kullanıcı onayı 28.12):** bu dalgada `selfhost/codegen.kem` DEĞİŞTİRİLİR; yalnız küçük ve açık sınamalı hatalar, iletiler ve hız. Bellek güvenliği denetimleri, tip ve sahiplik kuralları, kabul edilen dilin genişlemesi ya da daralması Claude'undur: o bulguları uygulama, `kural` diye işaretleyip listele. Eski tohumla kurulmalı, iki kuşak aynı.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `stdlib/`, `drivers/`, `test/kullanici/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga282` dalının ilk commit'i (taban `h0/k121`).
**KAPSAM:** `selfhost/**`, `tests/kusur282/**`, `test/altin/` (yalnız araçla), `tests/drivers/mk/282-*.mk`, `docs/drivers/codex282*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/282-*.tsv`, üretilen haritalar.

1. Bütün açık derleyici bulgularının tablosu: hâlâ yaşıyor mu (en küçük örnekle koş), sınıfı, büyüklüğü.
2. Yaşayan küçükleri düzelt, her biri ayrı commit ve tanıkla.
3. Kural isteyenler için tek sayfalık karar listesi: örnek, seçenek, öneri.
4. Düzeltilenlerin benzerlerini ara.
5. IR değişen kaynakların listesi ve gerekçesi.
6. Kapı `calistir_kusur282` (60 sn).

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C282-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex282_yamalar/`.

Kapanış: `docs/drivers/codex282_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex282_ilerleme.md`, envanter `docs/drivers/codex282_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_kusur282 calistir_kusur256 calistir_tani269 calistir_uygunluk239 calistir_lig276 calistir_derhiz277 calistir_codegen_bootstrap calistir_altin_cikti calistir_altin_sonuc calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
