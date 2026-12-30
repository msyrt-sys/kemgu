# CODEX GÖREVİ 242 — Süreç başlatma, sistem çağrısı ve bağlam değişimi

**1.0 ölçütü: H0 / H5**.

**Neden:** Disk ve ağ yolu hızlandı. Kısa komut çalıştırmanın süresi süreç kurma, ELF yükleme ve çıkış maliyetine kaldı; güncel sayı yok.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `tests/cekirdek207/`, `docs/drivers/codex207_bulgular.md` özeti.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

Adres uzayı ayrımı, izin bitleri, sayfa sıfırlama ve TLB boşaltma kuralları AYNEN kalır; bunları azaltan öneriyi uygulama, bulgu yaz.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `stdlib/`, `drivers/`, `test/kullanici/masaustu.kem`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga242` dalının ilk commit'i (taban `h0/k119-onar`).
**KAPSAM:** `runtime/mimari/arm64/*surec*`, `runtime/mimari/arm64/*sis*`, `runtime/mimari/x86_64/*surec*`, `runtime/mimari/x86_64/*sis*`, `test/ornekler/kem_os_x86_kabuk.kem`, `test/ornekler/kem_os_*surec*`, `tests/surec242/**`, `tests/drivers/mk/242-*.mk`, `docs/drivers/codex242*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/242-*.tsv`, üretilen haritalar.

1. Ölçüm: boş program çalıştır-bekle, 1 MB ELF, boş sistem çağrısı, boru turu, bağlam değişimi; ARM64 ve x86_64; Linux oranı.
2. İşlev başına komut dökümü; en pahalı on kalem.
3. ELF yükleme: gereksiz kopya ve yinelenen doğrulamayı kaldır (doğrulamanın kendisi kalır).
4. Kabuk komut yolu: ayrıştırma, arama, çıktı toplama.
5. Eski/yeni eşlik: 10 bin rastgele komut dizisi.
6. Kapı `calistir_surec242` (60 sn).

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C242-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex242_yamalar/`.

Kapanış: `docs/drivers/codex242_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex242_ilerleme.md`, envanter `docs/drivers/codex242_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_surec242 calistir_ipc207 calistir_cekirdek207 calistir_kem_os_arm calistir_arm_kabuk_tahliye calistir_bm_x86_kabuk_tahliye calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
