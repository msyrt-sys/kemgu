# CODEX GÖREVİ 212 — KEMGU-OS'ta dizin ve küçük dosya işlemleri: Linux vfat'ın hızına

**1.0 ölçütü: H0 / H2 (hız)**.

**Neden:** Dalga 209 ölçtü: 1000 dosya silmek ARM'da 12.795 milyon, PC'de 3.809 milyon komut; aynı iş Linux'ta 2.039 milyon. 1000 küçük dosya oluşturmak 21.591 / 8.433 / 4.576. Pay dizinde: ARM her silmede dizinin 33 sektörünü diskten yeniden okuyor, PC `fsy_sektor_ekle` ve `memcpy` ile bütün dizini kopyalıyor. ARM'da 16 klasör oluşturma dalga 209'da 166 → 191 milyona çıktı; nedeni bilinmiyor.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex209_bulgular.md`, `docs/drivers/codex197*`, `tests/yazma209/`.
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/kdl_runtime*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `editor/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok.
**DALGA TABANI:** `codex/dalga212` dalının ilk commit'i (taban `h0/k118-onar`).
**KAPSAM:** `drivers/fs/**`, `runtime/mimari/arm64/kem_vfs_hw.kem`, `runtime/mimari/arm64/kem_blok_hw.kem`, `test/ornekler/kem_os_x86_kabuk.kem`, `test/ornekler/kem_os_x86_*_ortak.kem`, `test/ornekler/kem_os_vfs_ortak.kem`, `tests/yazma209/**` (yeni satır), `tests/dizin212/**`, `tests/drivers/mk/212-*.mk`, `docs/drivers/codex212*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/212-*.tsv`, üretilen haritalar.

1. Ölçüm: `tests/yazma209/olcum.py` ile taban; listeleme (`ls` 1000 giriş), açma (var olan ve olmayan ad), oluşturma, silme, yeniden adlandırma. Komut, istek ve kopyalanan bayt.
2. Dizin araması bütün dizini kopyalamadan sektör sektör yürüsün; kopya yalnız değişecek sektör için alınsın. Eski ve yeni aramanın sonucu (ad, küçük harf, uzun ad, silinmiş giriş, sektör sınırı) en az 100 bin rastgele dizinde aynı.
3. ARM'da doğrulanmış dizin ve FAT sektörleri işlemler arasında salt okunur önbellekte kalsın: bağ nesli değişince, yazınca ve çıkarılan aygıtta geçersiz. Sınır açık, bellek tavanı yazılı.
4. Boş dizin yuvası ararken her seferinde baştan başlama; bağ nesline bağlı ipucu tut, ipucu yanlışsa tam arama.
5. ARM klasör oluşturmadaki %15 artışın nedenini bul ve gider.
6. Diske giden sıra, aşama ve boşaltma sayısı DEĞİŞMEZ: `calistir_yazma209` izi aynı kalır. Yeni dayanıklılık deneyi yazma; var olanlar yeter.
7. Kapı `calistir_dizin212` (60 sn'den kısa): komut sayısı tavanları, model eşliği, bozmalar.

Bulgu olursa C212-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex212_yamalar/`.

Kapanış: `docs/drivers/codex212_bulgular.md` (önce, sonra, Linux tablosu; kalanlar), `otomasyon/chatgpt/codex212_ilerleme.md`, envanter `docs/drivers/codex212_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_dizin212 calistir_yazma209 calistir_onbellek197 calistir_kem_os_arm calistir_kem_os_arm_ag calistir_x86_bozuk_dosya calistir_hizos173 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
