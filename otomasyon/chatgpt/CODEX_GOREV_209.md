# CODEX GÖREVİ 209 — KEMGU-OS'ta dosya yazma yolu: küçük dosya, ekleme, büyük yazma, silme

**1.0 ölçütü: H3 (işletim sistemi hızı, veri kaybı yok)**.

**Neden:** Dalga 193 ve 197 okumayı önbelleğe aldı; yazma yolu hiç ele alınmadı. Hedef, aynı QEMU diski üzerinde Linux'un vfat sürücüsüne yetişmek ve geçmek. Tek sınır veri güvenliği: bugün verilen hiçbir kalıcılık ve güç kesintisi sözü zayıflamaz.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex193_bulgular.md`, `docs/drivers/codex197_bulgular.md`, `docs/drivers/codex186_bulgular.md`, `drivers/fs/`, dosya önbelleği ve dosya çağrıları.
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya, 10.57.0.0/24'e, gerçek diske ve gerçek aygıta bağlanma; yalnız QEMU disk imajları.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı KOŞMA.
**DALGA TABANI:** `codex/dalga209` dalının ilk commit'i (taban `h0/k118-onar`).
**KAPSAM:** `drivers/fs/**`, `drivers/disk/**`, blok aygıtı sürücülerinin yazma yolu, dosya önbelleği ve dosya çağrılarının çekirdek tarafı, `test/ornekler/kem_os*` içinde yalnız bu yol, `tests/**`, `docs/drivers/codex209*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/209-*.tsv`, üretilen haritalar.

1. Söz listesi: bugünkü kod hangi anda neyi diskte garanti ediyor (yazma dönünce, kapatınca, eşitleme çağrısında, yeniden adlandırınca)? Kaynak satırıyla tablo. Bu liste değişmezdir.
2. Ölçü: 1000 küçük dosya oluşturma, 4 KiB'lık eklemeler, 64 MiB sıralı yazma, rastgele 4 KiB üstüne yazma, 1000 dosya silme, dizin oluşturma, yeniden adlandırma. ARM64 (KVM) ve x86_64 (TCG komut sayısı); sektör yazma, boşaltma ve sürücü isteği sayısı. Aynı imajda Linux vfat karşılaştırması (depodaki dalga 186 yöntemi).
3. Kök nedenler: tekrar yazılan FAT ve dizin sektörü, tek sektörlük istek, her işlemde boş küme araması, gereksiz boşaltma, kopya sayısı.
4. Onarım: çoklu sektör birleştirme, FAT kopyalarını sırasını koruyarak toplu yazma, boş küme ipucu, dizin sektörünü tek kez yazma. Yazma sırası kuralı (veri, FAT, dizin) ve boşaltma noktaları korunur.
5. Güç kesintisi: yazma sırasının her adımında kesip diski denetleyen mevcut sınamalar geçer; yeni yollar için aynı kesme sınaması eklenir (en az 500 kesme noktası, her noktada ya eski ya yeni içerik, zincir sağlam, sahipsiz küme sınırı bugünkünden kötü değil).
6. Eşlik: rastgele 20.000 dosya işlemi basit bir modelle ve `fsck.fat` ile karşılaştırılır (araç yoksa depodaki denetleyici).
7. Kural başına bozma: atlanan boşaltma, ters sıra, bayat ipucu, eksik ikinci FAT kopyası.

Kapanış: `calistir_yazma209` (60 sn'den kısa), `docs/drivers/codex209_bulgular.md` (önce, sonra, Linux tablosu; kalanlar), `otomasyon/chatgpt/codex209_ilerleme.md`, envanter `docs/drivers/codex209_belgeler.tsv`. Yeşil: `calistir_yazma209 calistir_onbellek197 calistir_uyg192 calistir_kem_os_arm calistir_kem_os_arm_ag calistir_bm_x86_v1_kesinti calistir_x86_bozuk_dosya calistir_hizos173 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
