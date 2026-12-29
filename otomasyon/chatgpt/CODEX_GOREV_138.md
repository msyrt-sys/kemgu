# CODEX GÖREVİ 138 — Derleyici: modül yükleyicide bellek ve süre (derleyiciyi DOĞRUDAN değiştiren ilk dalga)

**1.0 ölçütü: H0 (derleyici hızı)** (`belgeler/KEMGU_1.0_Hedefi.md`).

**Neden:** Dalga 130'un yükleyici önbelleği (taban dalında var) çok modüllü programlarda süreyi %9–22 azalttı, ama kabuk IR üretiminde tepe belleği 119.628 → 206.588 KiB'ye çıkardı ve bazı sığ grafikler yavaşladı. Kazancı koruyup belleği geri al.

**DENEME İZNİ (kullanıcı onayı 28.12):** Bu dalgada izlenen `selfhost/codegen.kem` dosyasını kendi dalında doğrudan değiştirebilirsin. Sınırları:
- Yalnız SÜRE ve BELLEK. Hiçbir programda tanı kodu, ileti, satır/sütun, `--check` çıkışı ya da `--llvm` çıktısı değişmez. Değişiyorsa o değişiklik geri alınır; gördüğün kusuru C138-xxx yaz, ONARMA.
- Tip, sahiplik, bölge, tahliye, sınır denetimi ve görev kurallarına, bunların denetimlerini silen ya da atlayan hiçbir iyileştirmeye DOKUNMA.
- `tohum/` değişmez. Kaynak, tohumdaki eski derleyiciyle derlenebilir kalır (yeni sözdizimi ya da yerleşik kullanma).
- Her iyileştirme ayrı commit: önce ölçüm, sonra değişiklik, sonra aynı ölçüm. Kazancı ölçülemeyen değişiklik geri alınır, sayısı yazılır.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler, "Derleyici çalışma kuralları" ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma.

**DOKUNMA:** `src/`, `stdlib/`, `runtime/`, `tohum/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, altın tablolar, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga138` dalının ilk commit'i. Birleştirme, rebase, push ve PR YOK. G6'ya, AMT'ye, 10.57.0.0/24'e bağlanma.
**MAKİNE PAYLAŞIMLI:** `make` en çok -j2, QEMU yok, tam takım yok, `MemAvailable` 10 GB altındaysa derleme başlatma. Üretilen programları `systemd-run --user --scope -p MemoryMax=2G` altında koştur.
**KAPSAM:** `selfhost/codegen.kem` (yukarıdaki sınırlarla), `docs/drivers/codex138*`, `tools/derleme/*138*`, `test/yukleyici138/**`, `tests/drivers/mk/138-yukleyici.mk`, `test/kapi_haritasi.d/138-yukleyici.tsv`, `otomasyon/chatgpt/**`, üretilen haritalar.

## A. Ölçüm
1. Kabuk, çekirdek, stdlib ve en büyük beş çok modüllü program için `--check` ve `--llvm`: süre (dönüşümlü çiftler), tepe bellek, önbellekte tutulan ağaç/imza/metin baytlarının dökümü. Önbellek öncesi (`codex/dalga130`un tabanı) ile bugünkü hâl yan yana.
## B. Bellek
2. Önbellek girişinin son kullanımından sonra bırakılması, ağacın yerine yalnız gereken imzanın tutulması, aynı metnin iki kopyası, dizilerin fazla kapasitesi. Hedef: kabuk IR üretiminde tepe bellek en çok 135 MB, süre kazancının en az dörtte üçü yerinde.
3. Dalga 130'da yavaşlayan sığ grafikler: tek modüllü ve modülsüz programda bugünkü hâle göre ek maliyet ölçüm gürültüsünün içinde kalsın.
## C. Doğruluk
4. Bütün izlenen `.kem` dosyalarında `--check`, `--checkdump` ve `--llvm`, taban derleyiciyle bayt bayt aynı. Kendini derleme sabit noktası, ASan, 8 MiB yığın, 400 modüllük zincir.
5. `calistir_yukleyici138`: tepe bellek ve iş sayacı eşikleri (süre eşiği değil), 60 saniyenin altında. En az sekiz sabotaj; her biri kapıyı ya da bayt karşılaştırmasını kırmızı yapmalı.
## D. Teslim
6. `codex138_ilerleme.md` (en üstte tablo: önce/sonra süre ve bellek), `codex138_bulgular.md` (tutmayan denemeler sayılarıyla). `calistir_modulhiz130 calistir_modul_cifti calistir_check_kapisi calistir_kapi_kayit calistir_kapi_kapsam lint` yeşil (`git fetch` yapma).
