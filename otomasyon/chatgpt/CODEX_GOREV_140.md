# CODEX GÖREVİ 140 — Uzun ömürlü kullanıcı programlarında belleğin sabit kalması

**1.0 ölçütü: H4 (bellek ilkesi) ve H5 (günlük kullanım)** (`belgeler/KEMGU_1.0_Hedefi.md`).

**Neden:** Bölge tahliyesi (`--tahliye`) kullanıcı programlarından yalnız `sunucu`da açık (LOOP G245). Saatlerce açık kalan masaüstü, düzenleyici, `tarayici`, `nc` ve `ssh -L`nin bellek eğimi ya hiç ölçülmedi ya da yalnız kısa ölçüldü. Dalga 111 ayrıca x86_64 masaüstünde açıklanmamış 128 KiB'lik kalıcı bir çekirdek farkı gördü (`docs/drivers/codex111_bulgular.md`, C111-001).

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her madde bitince commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `tohum/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `belgeler/dil/`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. `test/kullanici/masaustu.kem` ve altı masaüstü uygulamasının çizim kodu dalga 139'da: yalnız ölç, gereken değişikliği bulguya yaz. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga140` dalının ilk commit'i. Birleştirme, rebase, push ve PR YOK. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA. Gerçek diske yazma. Ağ yalnız 127.0.0.1 ve QEMU içi.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda en çok 1 QEMU, tam takım yok, `MemAvailable` 10 GB altındaysa derleme başlatma.
**KAPSAM:** `test/kullanici/**` (masaüstü çizimi dışında), Makefile'daki `TAHLIYELI` listesi, `drivers/ag/**` ve `test/ornekler/kem_os_*` (yalnız ölçümün gösterdiği yer), `tests/drivers/omur140/**`, `tests/drivers/mk/140-omur.mk`, `test/kapi_haritasi.d/140-omur.tsv`, `docs/drivers/codex140*`, `otomasyon/chatgpt/**`, üretilen haritalar.

## A. Ölçüm
1. Uzun ömürlü her kullanıcı programı (masaüstü, düzenleyici, terminal, dosyalar, izleyici, `tarayici`, `nc`, `ssh -L`, `sunucu`) için iş birimi başına bellek: kullanıcı yığını, çerçeve, çekirdek canlı baytı. En az 1000 iş birimi ya da 20 dakika; ilk ısınmadan sonraki doğrunun eğimi ve en büyük sapma. x86_64 ve ARM64. Tablo: bugün, tahliyeli.
2. C111-001'deki kalıcı farkın sahibi: hangi tahsis noktası, bir kez mi yoksa iş sayısıyla mı büyüyor? Ölçüm betiğinin kendisinin tuttuğu yeri ayır.
## B. Tahliye
3. Tahliye değer taşır, ham adresi düzeltmez. Aday her programda saklanan ham adresleri bul (`sis_metin_adres`, `sis_dizi_adres`, `güvensiz` işaretçiler, çekirdeğe verilip çağrıdan sonra da kullanılan tamponlar) ve tabloya yaz: nerede alınıyor, ne kadar yaşıyor, tahliye noktasını geçiyor mu.
4. Yalnız adresleri güvenli çıkan ve eğimi olan programları `TAHLIYELI` listesine al; her biri ayrı commit, önce/sonra aynı ölçüm. En uzun duraklamayı yaz (hedef: masaüstünde en çok 8 ms). Kazancı ölçülemeyen programı listeye alma, nedenini yaz.
## C. Kapı
5. `calistir_omur140`: kısa biçim (120 saniyenin altında, eşikler bayt/iş birimi, süre değil) test_tumu'ya; uzun biçim `test_dayaniklilik` sınıfına. En az on sabotaj: listeden çıkarma, her işte bilerek tutulan tampon, tahliye noktasını geçen adres, iş sayacının ilerlememesi; hepsi kırmızı.
## D. Teslim
6. `codex140_ilerleme.md` (en üstte tablo), `codex140_bulgular.md` (en üstte üç cümle). `calistir_hizmet111 calistir_bellek111 calistir_kapi_kayit calistir_kapi_kapsam calistir_uretilenler lint` yeşil (`git fetch` yapma).
