# CODEX GÖREVİ 229 — Küçük ve dağınık disk yazmasında işlemci yükü

**1.0 ölçütü: H0 / H5**.

**Neden:** 32 rastgele yazmada konuk komutu Linux'un 7 katı (ARM 20,5 M / 2,9 M), 16 eklemede 2 katı; dosya taşıma 5 katı. Yazma ve boşaltma sayısı kullanıcının kararıdır, bu dalgada değişmez.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce LOOP.md içinde yalnız D-1720…D-1724 ve G670 satırları (`grep -n`), `tests/yazma209/`, `tests/dizin212/`, `tests/oshiz220/`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

Diske giden sıra, içerik, istek ve boşaltma sayısı DEĞİŞMEZ (`calistir_yazma209` izi aynı). Güç kesintisi deneyi yazma; var olan kapılar yeter.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `stdlib/`, `drivers/ag/`, `test/kullanici/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga229` dalının ilk commit'i (taban `h0/k119-onar`).
**KAPSAM:** `drivers/fs/**`, `drivers/blok/onbellek.kem`, `drivers/disk/**`, `drivers/ortak/bayt.kem`, `runtime/mimari/arm64/kem_vfs_hw.kem`, `runtime/mimari/arm64/kem_blok_hw.kem`, `test/ornekler/kem_os_vfs_ortak.kem`, `test/ornekler/kem_os_x86_blok_ortak.kem`, `test/ornekler/kem_os_x86_kabuk.kem`, `tests/yazma229/**`, `tests/drivers/mk/229-*.mk`, `docs/drivers/codex229*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/229-*.tsv`, üretilen haritalar.

1. Ölçüm: işlev başına komut dökümü (32 rastgele yazma, 16 ekleme, taşıma, 1 MB sıralı yazma); en pahalı on işlev.
2. Plan kurma, sektör kopyası, küme zinciri yürüyüşü, günlük kaydı hazırlama: gereksiz kopya ve yinelenen aramayı kaldır.
3. Zincir konumu önbelleği (bağ nesline bağlı, bellek tavanı yazılı): dosyanın ortasına yazmak baştan yürümesin.
4. Her değişiklik için eski yolla 100 bin rastgele işlemde disk imajı bayt bayt aynı.
5. NVMe, AHCI ve USB'de ayrı sayı.
6. Kapı `calistir_yazma229` (60 sn): komut tavanı, imaj eşliği, bozmalar.

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C229-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex229_yamalar/`.

Kapanış: `docs/drivers/codex229_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex229_ilerleme.md`, envanter `docs/drivers/codex229_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_yazma229 calistir_yazma209 calistir_dizin212 calistir_oshiz220 calistir_onbellek197 calistir_kem_os_arm calistir_x86_bozuk_dosya dalga43-kilit calistir_bm_x86_kabuk_tahliye calistir_arm_kabuk_tahliye calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
