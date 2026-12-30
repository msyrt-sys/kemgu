# CODEX GÖREVİ 223 — Açılış süresi ve boyut: güç düğmesinden masaüstüne

**1.0 ölçütü: H5 / H6**.

**Neden:** Çekirdeğin hangi açılış adımının kaç komut ve kaç ms tuttuğu bilinmiyor; kullanıcı programları statik ve büyük (masaüstü 1,37 MB).

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `tests/qemu/` içindeki açılış kâhinleri, `docs/drivers/codex102*`, `boot/`, `linker/`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.



**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `stdlib/`, `drivers/fs/`, `drivers/blok/`, `drivers/disk/`, `drivers/ag/`, `test/kullanici/masaustu.kem`, `test/kullanici/parcalar/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga223` dalının ilk commit'i (taban `h0/k118-onar`).
**KAPSAM:** `boot/**`, `linker/**`, `drivers/acpi/**`, `drivers/usb/**`, `test/ornekler/kem_os_*`, `tests/acilis223/**`, `tests/drivers/mk/223-*.mk`, `docs/drivers/codex223*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/223-*.tsv`, üretilen haritalar.

1. Ölçüm (ARM64 ve x86_64 konuk): açılışın her adımı için komut ve süre; bekleme döngüleri ayrı; bellek kullanımı.
2. Gereksiz sabit bekleme yerine olay ya da durum denetimi (zaman aşımı aynı kalır). Aygıt belirtiminin istediği en az beklemeyi KISALTMA; kaynağını yaz.
3. Birbirinden bağımsız aygıt başlatmalarını geciktir ya da araya al: masaüstü ağ ve ses beklemeden açılsın.
4. Boyut: çekirdek ve kullanıcı ELF'lerinde en büyük yirmi simge; ölü ve yinelenen kodun kaynağı; bağlayıcı seçenekleriyle ve kaynakta küçültme.
5. Açılış kaydı: adım adım süreyi gösteren kısa çıktı (yalnız istenince).
6. Kapı `calistir_acilis223` (60 sn'den kısa): komut ve boyut tavanı, bozmalar.

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C223-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex223_yamalar/`.

Kapanış: `docs/drivers/codex223_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex223_ilerleme.md`, envanter `docs/drivers/codex223_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_acilis223 calistir_acilis_karar calistir_kem_os_arm calistir_x86_bozuk_dosya calistir_surum143 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
