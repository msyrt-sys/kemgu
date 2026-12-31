# CODEX GÖREVİ 245 — Derleyicinin kendi hızı ve belleği

**1.0 ölçütü: H0**.

**Neden:** Büyük programda derleme süresinin çoğu ayrıştırma, tip denetimi ve metin üretimi. Son ölçümden beri birçok hız kuralı eklendi, derleyicinin kendi maliyeti yeniden ölçülmedi.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `tests/drivers/mk/` içinde `calistir_derleme_olcum` ve `calistir_perf_bellek`, `docs/drivers/codex193_bulgular.md`, `codex197_bulgular.md` özetleri.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

**DERLEYİCİ İZNİ (kullanıcı onayı 28.12):** `selfhost/codegen.kem` değişebilir. Sınırı: üretilen IR, tanılar, sıraları ve çıkış kodları BAYT BAYT aynı kalır; yalnız derleyicinin süresi ve belleği değişir. Tip, sahiplik, bölge, tahliye ve sınır denetimi kurallarının anlamına dokunma. Yeni önbellek ancak anahtarı bütün girdilerini kapsıyorsa; bağlama ya da kapsam değiştiren yol `p.tcag` artırır. Eski tohumla kurulmalı, iki kuşak aynı çıktı.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `stdlib/`, `drivers/`, `test/kullanici/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga245` dalının ilk commit'i (taban `h0/k119-onar`).
**KAPSAM:** `selfhost/codegen.kem`, `tests/derhiz245/**`, `test/altin/` (yalnız araçla), `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `tests/drivers/mk/245-*.mk`, `docs/drivers/codex245*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/245-*.tsv`, üretilen haritalar.

1. Evre evre komut ve bellek dökümü: derleyicinin kendisi, masaüstü, 1000 satırlık ve 20 satırlık program.
2. En pahalı on beş işlev; karesel büyüyen yolları girdi boyunu katlayarak bul.
3. Metin birleştirme ve dizi büyütmeyi azalt.
4. Yinelenen ağaç yürüyüşlerini tek geçişe indir.
5. Eşlik: depodaki bütün `.kem` dosyalarında üç hedefte eski/yeni IR ve tanı aynı.
6. Kapı `calistir_derhiz245` (60 sn): sayaç tavanları ve bozmalar.

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C245-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex245_yamalar/`.

Kapanış: `docs/drivers/codex245_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex245_ilerleme.md`, envanter `docs/drivers/codex245_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_derhiz245 calistir_codegen_bootstrap calistir_altin_cikti calistir_altin_sonuc calistir_derleme_olcum calistir_perf_bellek calistir_olcum112 calistir_kusur235 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
