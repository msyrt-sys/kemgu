# CODEX GÖREVİ 213 — KEMGU-OS ağ aktarımı: tek TCP akışında Linux konuğunun hızına

**1.0 ölçütü: H0 / H2 (hız)**.

**Neden:** Dalga 207 geri döngü TCP'sini 12 kat hızlandırdı. Gerçek ağ kartından geçen akış (virtio-net, e1000) Linux konuğuyla hiç yan yana ölçülmedi. İndirme, tarayıcı ve SSH bu yolu kullanıyor.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex207_bulgular.md`, `tests/cekirdek207/`, `docs/drivers/codex173*`, `docs/drivers/codex186*`.
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/kdl_runtime*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `editor/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok.
**DALGA TABANI:** `codex/dalga213` dalının ilk commit'i (taban `h0/k118-onar`).
**KAPSAM:** `drivers/ag/**`, `drivers/e1000/**` ve öteki ağ kartı sürücü dizinleri, `drivers/virtio/**` (yalnız ağ), `runtime/kem_virtio_net*.kem`, `runtime/mimari/*/kem_ag*.kem`, `test/ornekler/kem_os_vfs_ortak.kem`, `test/ornekler/kem_os_x86_kabuk.kem` (yalnız ağ yolu), `tests/aktarim213/**`, `tests/drivers/mk/213-*.mk`, `docs/drivers/codex213*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/213-*.tsv`, üretilen haritalar.

1. Ölçüm: aynı QEMU, aynı konak sunucusu (yerel, `restrict=on`), 16 MiB indirme ve gönderme, 1 bayt gidiş dönüş, 1000 kısa bağlantı. KEMGU ve en küçük Linux konuğu (dalga 210'daki `tests/surec210/linux.py` yöntemi). Bayt başına konuk komutu, kesme, zil ve kopya sayısı.
2. Alış: bir kesmede hazır bütün tanımlayıcıları işle; halkayı toplu doldur; zil sayısını azalt. Paket sırası ve düşürme davranışı aynı.
3. Sağlama toplamı sözcük sözcük (ya da vektörle) hesaplansın; tek geçişte kopya ve toplam. Eski işlevle en az 1 milyon rastgele uzunluk ve hizada bit bit aynı. Kart sağlama yetisi sunuyorsa yalnız anlaşılmışsa kullan.
4. Gönderme: Nagle ayarı ve pencere kuralları aynı kalarak dolu parça üret, onayları RFC 1122 sınırında geciktir; küçük yazmada gecikme artmasın.
5. Alış penceresi ve ölçeği uygulamanın okuma hızına göre açılsın, bellek tavanı yazılı ve sabit.
6. Arabellek sahipliği ve ömrünü değiştirme. Kopyasız kullanıcı eşlemesi yok.
7. Kapı `calistir_aktarim213` (60 sn'den kısa): bayt başına komut tavanı, içerik özeti, kayıp ve yeniden sıralama altında aynı içerik, bozmalar.

Bulgu olursa C213-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex213_yamalar/`.

Kapanış: `docs/drivers/codex213_bulgular.md` (önce, sonra, Linux tablosu; kalanlar), `otomasyon/chatgpt/codex213_ilerleme.md`, envanter `docs/drivers/codex213_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_aktarim213 calistir_ipc207 calistir_kem_os_arm_ag calistir_kem_os_arm calistir_hizos173 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
