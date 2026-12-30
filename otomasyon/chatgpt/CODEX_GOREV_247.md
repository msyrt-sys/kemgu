# CODEX GÖREVİ 247 — Küçük disk isteği ve virtio

**1.0 ölçütü: H0**.

**Neden:** Dalga 238 büyük isteklerde sürücü maliyetini %80 düşürdü. NVMe 4 KiB okuma %11 arttı (bekleme 2 turdan 6 tura), virtio ise hiç değişmedi.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex238_bulgular.md`, `tests/aygit238/`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

Boşaltma (FLUSH) sayısı ve sırası, istek sırası ve kalıcılık sözü AYNEN kalır. Fiziksel aygıta yazma yok, yalnız QEMU.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `stdlib/`, `drivers/ag/`, `test/kullanici/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga247` dalının ilk commit'i (taban `h0/k119-onar`).
**KAPSAM:** `drivers/nvme/**`, `drivers/ahci/**`, `drivers/usb/**`, `drivers/virtio/**`, `drivers/fs/**`, `test/ornekler/kem_os_x86_kabuk.kem`, `tests/aygit247/**`, `tests/aygit238/**`, `tests/drivers/mk/247-*.mk`, `docs/drivers/codex247*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/247-*.tsv`, üretilen haritalar.

1. 4 KiB okuma ve yazmada adım adım döküm: hazırlama, kapı zili, bekleme, tamamlanma.
2. Bekleme döngüsünde aygıt yazmacı okumasını azalt.
3. Virtio-blk: halka kurma, bildirim bastırma, toplu tamamlanma.
4. Küçük dosya okuma ve dizin listeleme uçtan uca.
5. İz eşliği: 100 bin rastgele istekte aynı veri, sıra ve boşaltma.
6. Kapı `calistir_aygit247` (60 sn).

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C247-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex247_yamalar/`.

Kapanış: `docs/drivers/codex247_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex247_ilerleme.md`, envanter `docs/drivers/codex247_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_aygit247 calistir_aygit238 calistir_kem_os_arm calistir_bm_x86_disk calistir_bm_x86_kabuk_tahliye calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
