# CODEX GÖREVİ 273 — Büyük HTML yapısal görünüm ve ARM dosya akışı

**1.0 ölçütü: H4**.

**Neden:** 64 KiB üzerindeki HTML düz metin açılıyor; ARM64 dosya akışı 1 MiB kayıtta duruyor (C271-002, C268).

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex268_bulgular.md`, `docs/drivers/codex271_bulgular.md`, `docs/drivers/codex264_bulgular.md`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

x86 masaüstü imajı 1.572.864 bayt sınırında (şimdi 1.552.440); 8.000 bayttan fazla büyütme. Bellek görünen bölümle orantılı kalsın, kapatınca geri verilsin.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `stdlib/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga273` dalının ilk commit'i (taban `h0/k121`).
**KAPSAM:** `test/kullanici/**`, `drivers/surec/**`, `drivers/fs/**`, `tests/html273/**`, `tests/html264/**`, `tests/belge268/**`, `tests/drivers/mk/273-*.mk`, `docs/drivers/codex273*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/273-*.tsv`, üretilen haritalar.

1. ARM64 sınırının yeri ve nedeni; akışla okuma x86 ile aynı davranışa gelsin.
2. 1 MB HTML: başlık, bağlantı, liste ve tablo düzeni korunarak parça parça.
3. Bağlantıdan bölüme gitme, geri, arama.
4. Açılış ve kaydırma maliyeti, tepe bellek.
5. Kitaplık başvurusunun bütün sayfaları iki mimaride açılsın.
6. Kapı `calistir_html273` (60 sn).

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C273-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex273_yamalar/`.

Kapanış: `docs/drivers/codex273_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex273_ilerleme.md`, envanter `docs/drivers/codex273_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_html273 calistir_html264 calistir_belge268 calistir_arac271 calistir_masa254 calistir_x86_masa100 calistir_kem_os_arm calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
