# CODEX GÖREVİ 249 — HTTP sunucusu ve istemcisi: uçtan uca hız

**1.0 ölçütü: H0 / H5**.

**Neden:** TCP kısa bağlantıda %51, büyük aktarımda %10–21 ucuzladı. HTTP katmanı ve dosya sunma yolu yeniden ölçülmedi.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex236_bulgular.md`, `tests/ag236/`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

Yalnız QEMU iç ağı. Kripto ilkelleri ve TLS doğrulama kuralları değişmez.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `stdlib/kripto/**`, `drivers/fs/`, `drivers/nvme/`, `test/kullanici/masaustu.kem`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga249` dalının ilk commit'i (taban `h0/k119-onar`).
**KAPSAM:** `drivers/ag/**`, `stdlib/http*`, `stdlib/ag*`, `test/ornekler/*http*`, `tests/http249/**`, `tests/ag236/**`, `tests/drivers/mk/249-*.mk`, `docs/drivers/codex249*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/249-*.tsv`, üretilen haritalar.

1. Ölçüm: 1 KiB sayfa, 1 MiB dosya, 32 eşzamanlı bağlantı; istek başına komut ve kopya sayısı.
2. Başlık ayrıştırma ve üretme: tek geçiş, gereksiz ayırma yok.
3. Dosya sunma yolunda kopyayı azalt.
4. Bağlantıyı açık tutma ve art arda istek.
5. Bozuk ve parçalı istek eşliği: 100 bin rastgele girdi, eski/yeni aynı yanıt.
6. Kapı `calistir_http249` (60 sn).

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C249-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex249_yamalar/`.

Kapanış: `docs/drivers/codex249_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex249_ilerleme.md`, envanter `docs/drivers/codex249_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_http249 calistir_ag236 calistir_kem_os_arm_ag calistir_arm_http111 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
