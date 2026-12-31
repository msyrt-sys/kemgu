# CODEX GÖREVİ 230 — Ağ yığını: paket başına kopya ve uçtan uca hız

**1.0 ölçütü: H0 / H5**.

**Neden:** Dalga 227 AES'i 6 kat hızlandırdı ama TCP alış yerinde saydı: paket başına bağ yapısı, kapsam dışında kalan çekirdek ağ dosyalarında kopyalanıyor.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex227_bulgular.md`, `tests/ag227/`, LOOP.md içinde yalnız G672 ve D-1704 satırları.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

Davranış değişmez: kayıp, sırasız, yinelenen paket ve pencere sınamaları aynı kalır. Bellek tavanı yazılı.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `stdlib/`, `drivers/fs/`, `drivers/disk/`, `test/kullanici/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga230` dalının ilk commit'i (taban `h0/k119-onar`).
**KAPSAM:** `drivers/ag/**`, `test/ornekler/kem_os_*ag*`, `test/ornekler/kem_os_x86_ks_ag*`, `runtime/mimari/arm64/kem_ag*`, `tests/ag230/**`, `tests/drivers/mk/230-*.mk`, `docs/drivers/codex230*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/230-*.tsv`, üretilen haritalar.

1. Ölçüm: ARP, UDP, TCP alış/gönderim, TLS ve SSH için işlev başına komut dökümü; ARM64 ve x86_64; Linux oranı.
2. Bağ yapısı kopyasını kaldır: bağ tablosunda yerinde güncelleme.
3. Sağlama toplamı: sekiz baytlık toplama; bölünmüş tamponda aynı sonuç.
4. Sürücü halkası: toplu alım ve gönderim, gereksiz bildirim yazmasını birleştir.
5. Uçtan uca 16 MB aktarım ve 1000 küçük istek önce/sonra.
6. Kapı `calistir_ag230` (60 sn): komut tavanı, 100 bin rastgele paketle eski/yeni eşlik, bozmalar.

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C230-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex230_yamalar/`.

Kapanış: `docs/drivers/codex230_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex230_ilerleme.md`, envanter `docs/drivers/codex230_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_ag230 calistir_ag227 calistir_aktarim213 calistir_ag104 calistir_ag105 calistir_ag199 calistir_kem_os_arm_ag calistir_arm_oturum104 calistir_x86_surucu_ag calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
