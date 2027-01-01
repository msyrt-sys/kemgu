# CODEX GÖREVİ 270 — Ekran ölçekleri ve çözünürlükler

**1.0 ölçütü: H4**.

**Neden:** Masaüstü çoğunlukla 1024×768 ve %100 ölçekte sınandı. Gerçek dizüstülerde 1366×768, 1920×1080 ve 2560×1440 var.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex261_bulgular.md`, `docs/drivers/codex231_bulgular.md`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

x86 masaüstü imajı sınıra yakın; 8.000 bayttan fazla büyütme.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `stdlib/`, `drivers/fs/`, `drivers/ag/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga270` dalının ilk commit'i (taban `h0/k121`).
**KAPSAM:** `test/kullanici/**`, `drivers/ekran/**`, `tests/olcek270/**`, `tests/drivers/mk/270-*.mk`, `docs/drivers/codex270*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/270-*.tsv`, üretilen haritalar.

1. Beş çözünürlük × dört ölçek (%100/125/150/200) × bütün uygulamalar: kesilen yazı, taşan düğme, tıklanamayan yer.
2. Bulunanları düzelt.
3. Ölçek değişince açık pencereler ve imleç.
4. Büyük çözünürlükte çizim maliyeti.
5. Yazı okunurluğu: hizalı satır tabanı ve aralık.
6. Kapı `calistir_olcek270` (60 sn).

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C270-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex270_yamalar/`.

Kapanış: `docs/drivers/codex270_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex270_ilerleme.md`, envanter `docs/drivers/codex270_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_olcek270 calistir_masa261 calistir_masa254 calistir_masa248 calistir_x86_masa100 calistir_masa139 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
