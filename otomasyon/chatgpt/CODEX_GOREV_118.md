# CODEX GÖREVİ 118 — Derleyicinin on beş açık kusuru için denenmiş yama önerileri

**1.0 ölçütü: H3 (dil ve derleyici doğruluğu)** (`belgeler/KEMGU_1.0_Hedefi.md`). Ölçüte bağlanamayan fikir `codex118_bulgular.md`de "1.0 sonrası" başlığına yazılır.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Bir madde 90 dakikada bitmezse o anki sonucu yaz, sonrakine geç. Her madde bitince commit at.

**BİÇİM (önemli):** depodaki `selfhost/`, `tohum/`, `stdlib/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md` DEĞİŞMEZ. Çıktı her madde için bağımsız bir **öneri**dir: Claude okuyup uygular. Denemeyi izlenmeyen kopyada yap: `build/oneri/GNNN/` altına `selfhost/` klasörünün kopyası (içindeki `konak.kem` dahil), orada düzenle, `build/codegen --llvm build/oneri/GNNN/selfhost/codegen.kem` ile IR üret, clang ile bağla (`make -n build/codegen` satırlarına bak). Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
Her öneri üç dosyadır, `docs/drivers/codex118/` altında: `GNNN.patch` (`git apply --check` tabanda geçer, en az satır), `GNNN_*.kem` örnekler (kusuru gösteren + GEÇERLİ ikizi; ilk satırda beklenen tanı/çıkış), `GNNN.md` (en çok 25 satır: kök dosya:satır, neden bu onarım, denenen kaçış yolları, ölçüm).

**DALGA TABANI:** `codex/dalga118` dalının ilk commit'i (`entegre/113`). Teslimden önce `git merge entegre/113` ve `git merge origin/main`; rebase YOK. Auto-merge ve `gh pr ready` YOK. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA.
**MAKİNE PAYLAŞIMLI VE YÜKLÜ:** `MemAvailable` 10 GB altındaysa derleme BAŞLATMA, bekle. Derleyici kopyası aynı anda en çok bir tane derlenir, `make` en çok -j3, QEMU yok, tam takım yok. Üretilen her programı bellek sınırıyla koştur (`systemd-run --user --scope -p MemoryMax=2G`).

## Her öneri için zorunlu ölçüt
1. Kusurlu örnek eskiyle yanlış, yeniyle doğru; geçerli ikiz ikisinde de geçer ve ASan altında koşar.
2. Yeni derleyici kendini derler ve ikinci kuşak IR birincisiyle aynıdır.
3. `test/cg_korpus`, `test/check_korpus`, `test/moduller`, `test/ornekler`, `stdlib`, `kütüphane` üzerinde `--check` çıktısı tabandakiyle birebir aynı; değişen her satır gerekçeli. Bunun için bir karşılaştırma betiği yaz (`tools/derleme/oneri118.py`: iki derleyici, dosya listesi, fark).
4. Bir reddi GEVŞETEN öneride tabandaki derleyicinin G006, L002, T008 dediği hiçbir korpus programı kabul edilmez; ayrıca gevşemenin kaçırabileceği en az beş ihlal programı yazılıp hâlâ reddedildiği gösterilir. Bu sağlanmazsa öneri verilmez, neden yazılır.

## A. `--check` geçiyor, üretim ya da clang düşüyor (LOOP'ta G numarasıyla ara)
5. G274 (bildirimsiz `x = bir()`), G284 (varsayılan gövdede `bir()` / `+`), G298 (`G<G<U>>` hedefli `uygula`), G299 (`(*q)(41)`), G272'nin birinci maddesi, G257.
## B. Yanlış ret
6. G264 (adaş iç modül), G265 (desenden bağlanan alıcı), G296 (iç modül adı), G297 (`al(&[1])`), G285 (ilgisiz `modül ic`).
## C. Sessiz kabul ve sessiz kırpma
7. G282 (varsayılan metodun dönüşü), G295 (iki tip parametresiyle `a + b`), G300 (özelliğin argüman sayısı), G301 (`G { v: 8589934592 }.v`), G294.
G258, G261, G286, G289, G324, G340–G346 bu dalganın DIŞINDA (başkası çalışıyor).

## D. Birleşik deneme ve teslim
8. Bütün önerileri tek kopyada üst üste uygula; çakışanları sırala, birleşik derleyiciyle 1–4 ölçütünü yeniden koştur. `docs/drivers/codex118/SIRA.md`: uygulama sırası, her birinin satır sayısı, riski (düşük/orta/yüksek).
9. `calistir_uretilenler calistir_kapi_kayit calistir_kapi_kapsam calistir_belge_baglari lint` yeşil. `docs/drivers/codex118_ilerleme.md`, `docs/drivers/codex118_bulgular.md` (en üstte üç cümle: kaç öneri hazır, hangisi en riskli, hangisi yapılamadı ve neden); taslak PR.
