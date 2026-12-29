# CODEX GÖREVİ 142 — Derleyici: üstel denetim, üretici durması ve sığmayan literal

**1.0 ölçütü: H0 (derleyici hızı) ve H2 (dil)** (`belgeler/KEMGU_1.0_Hedefi.md`).

**Neden:** Ölçülmüş dört küçük kusur (`LOOP.md`de G390, G154, G400, G399; yalnız bu satırları `grep` ile oku). İkisi büyük generic programda süre ve belleği patlatıyor, biri denetimden geçen programda derleyiciyi durduruyor, biri hiçbir tipe sığmayan sayıyı kabul ediyor.

**DERLEYİCİ İZNİ (kullanıcı onayı 28.12; dalga 138 sınırlara uyduğu için sürüyor):** İzlenen `selfhost/codegen.kem` dosyasını kendi dalında değiştirebilirsin. Sınırları:
- Yalnız aşağıdaki dört madde. Maddelerin adını verdiği programlar dışında hiçbir programda tanı kodu, ileti, satır/sütun, çıkış kodu ya da `--llvm` çıktısı değişmez. Değişiyorsa değişiklik geri alınır; gördüğün başka kusuru C142-xxx yaz, ONARMA.
- Tip, sahiplik, bölge, tahliye, sınır denetimi ve görev kurallarına, bunların denetimlerini silen ya da atlayan hiçbir iyileştirmeye DOKUNMA.
- `tohum/` değişmez. Kaynak, tohumdaki eski derleyiciyle derlenebilir kalır (yeni sözdizimi ya da yerleşik kullanma).
- Her iyileştirme ayrı commit: önce ölçüm, sonra değişiklik, sonra aynı ölçüm. Kazancı ölçülemeyen değişiklik geri alınır, sayısı yazılır.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler, "Derleyici çalışma kuralları" ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma.

**DOKUNMA:** `src/`, `stdlib/`, `runtime/`, `tohum/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, altın tablolar, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga142` dalının ilk commit'i. Birleştirme, rebase, push ve PR YOK. G6'ya, AMT'ye, 10.57.0.0/24'e bağlanma.
**MAKİNE PAYLAŞIMLI:** `make` en çok -j2, QEMU yok, tam takım yok, `MemAvailable` 10 GB altındaysa derleme başlatma. Üretilen programları `systemd-run --user --scope -p MemoryMax=2G` altında koştur.
**KAPSAM:** `selfhost/codegen.kem` (yukarıdaki sınırlarla), `docs/drivers/codex142*`, `tools/derleme/*142*`, `test/kucuk142/**`, `tests/drivers/mk/142-kucuk.mk`, `test/kapi_haritasi.d/142-kucuk.tsv`, `otomasyon/chatgpt/**`, üretilen haritalar.

## A. Hız
1. **G390:** `ca(C2 { a: kg(|x| x, …), b: 1 })` 130 katta 2,7 GB (kübik); `krg(&C2 { a: krg(&C2 {..}), b: 1 })` 20 katta 2,1 GB (üstel). Aynı düğümün tipi kaç kez soruluyor, sayaçla göster; yanıtı sakla. Saklanan yanıt tip ortamı değişince geçersizdir (`tcag`, `Bel`; CLAUDE.md "Tam tip dizgisi"): bayat yanıt sessiz yanlış karar demektir, bunu özel olarak sına. Hedef: iki şekil de 128 kata dek doğrusala yakın, 200 MB altında.
2. **G154:** `generic` şekli n = 2000 → 8000'de 7,7 kat; hedef en çok 5.
## B. Doğruluk
3. **G400:** `(|| { ver kim((|| { ver kim(bir()); })()); })()` denetimden geçer, üretici `dizi sınır ihlali` ile durur. Doğru kod üret; tek katlı biçim (D-1349) örnektir. İki, üç ve beş kat; tam32, tam64, metin, kesirli64; sonuç ASan'da ve değerle doğrulanır.
4. **G399:** bağlamsız ve bağlamlı `-9223372036854775809` ile daha büyükleri T043 alır; `-9223372036854775808` ve `18446744073709551615` (dtam64 bağlamında) bugünkü gibi.
## C. Kanıt
5. Bütün izlenen `.kem` dosyalarında `--check`, `--checkdump`, `--llvm` taban derleyiciyle bayt bayt aynı (B maddelerinin yeni örnekleri dışında). `python3 -B -X utf8 tools/derleme/bozma_taramasi.py` tabanla aynı sonuç. Kendini derleme sabit noktası, ASan, 8 MiB yığın.
6. `calistir_kucuk142`: bellek ve iş sayacı eşikleri (süre değil), dört maddenin red ve geçerli örnekleri; 60 saniyenin altında. En az on sabotaj, biri bayat yanıtı geri vermek.
## D. Teslim
7. `codex142_ilerleme.md` (en üstte tablo: önce/sonra), `codex142_bulgular.md` (tutmayan denemeler sayılarıyla). `calistir_yukleyici138 calistir_modul_cifti calistir_kural_korpus calistir_kapi_kayit calistir_kapi_kapsam lint` yeşil (`git fetch` yapma).
