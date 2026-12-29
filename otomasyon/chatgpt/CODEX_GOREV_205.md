# CODEX GÖREVİ 205 — KEMGU-OS kullanıcı programlarında vektör: bayrak kalksın, uygulamalar hızlansın

**1.0 ölçütü: H0 / H1.6 (hız)**.

**Neden:** Kitaplık (`stdlib/metin.kem`, `regex.kem`, `json.kem`, `matris.kem`, `kripto`) artık `vektör<…>` ile yazılı; konakta C'yi yakalıyor. Ama kullanıcı ELF'leri `-mgeneral-regs-only` ile derleniyor (`tests/qemu/surec_elf.py` `IR_BAYRAKLARI` ve benzerleri): vektör işlemleri bayt bayt açılıyor, bir işlevde (`stdlib.regex.rx_tara`, `calistir_uyg192`) LLVM 18 seçim aşamasında çöküyor. Oysa çekirdek her sürecin vektör durumunu zaten saklıyor: ARM64 `boot/start_aarch64.S` (süreç çerçevesi q0–q31, FPSR, FPCR), x86-64 FXSAVE64. Hedef: iki mimaride kullanıcı programları vektör yazmaçlarını kullansın; metin arama, düzenli ifade, JSON, çizim ve şifreleme ağırlıklı uygulamalarda en az 2 kat kazanç.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex192_bulgular.md`, `docs/drivers/codex200_bulgular.md`.
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`. ÇEKİRDEK kodu `-mgeneral-regs-only` ile derlenmeye devam eder; yalnız kullanıcı ELF'i değişir. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya, 10.57.0.0/24'e ve gerçek aygıta bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok.
**DALGA TABANI:** `codex/dalga205` dalının ilk commit'i (taban `h0/k118-onar`).
**KAPSAM:** `tests/qemu/surec_elf.py` ve kullanıcı ELF'i derleyen öteki test/araç betikleri (`tests/qemu/**`, `tests/uyg192/**`, `tests/cekirdek200/**`, `tools/disk/**`, `Makefile` yalnız kullanıcı ELF bayrağı), `boot/start_aarch64.S`, `boot/start_x86_64.S`, `runtime/mimari/**` (yalnız vektör durumunun kurulması, saklanması ve sıfırlanması), `test/kullanici/**` (yalnız gerekirse), `tests/vektor205/**`, `tests/drivers/mk/205-*.mk`, `docs/drivers/codex205*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/205-*.tsv`, `test/altin/` (yalnız araçla), üretilen haritalar.

1. Envanter: hangi programlar hangi bayrakla derleniyor, tek yerden okunuyor mu? Bayrağı tek kaynağa topla; çekirdek ve kullanıcı ayrı adla.
2. Durum denetimi, iki mimaride: yeni sürecin bütün vektör yazmaçları ve denetim yazmaçları tanımlı ilk değerle (sıfır) başlar; sistem çağrısı, kesme, çok çekirdekte geçiş, süreç çıkışı ve yeniden kullanılan kayıt sonrası değerler sahibinde kalır, başka sürece geçmez. Eksik varsa çekirdekte tamamla. Sınama: iki süreç ayrı desenle bütün yazmaçları doldurup uzun süre döner, araya kesme ve sistem çağrısı girer.
3. Bayrağı kaldır: ARM64 taban NEON, x86-64 taban SSE2 (AVX yok, `pshufb` yok). Yığın hizası 16. `lfence` için yapılan metin değiştirme gereksizleşiyorsa kaldır, çitin sayısı aynı kalsın.
4. Kapsam dışı kalan program varsa (küçük alan, erken açılış) nedeni yazılı.
5. Ölçüm: uygulama başına önce/sonra (KVM süre, TCG komut): `ara`, düzenleyici arama ve renklendirme, JSON, matris, masaüstü çizimi, TLS/SSH el sıkışması ve aktarım, PNG/JPEG çözme. ELF boyu farkı.
6. Süreç geçişinin vektör saklama payını ölç (boru gidiş dönüşü). Büyükse tembel saklama önerisini yalnız belgeye yaz, uygulama.
7. Kural başına bozma: ilk değer sıfırlanmaz, bir yazmaç çifti saklanmaz, denetim yazmacı geri yüklenmez.

Kapanış: `calistir_vektor205` (60 sn'den kısa), `docs/drivers/codex205_bulgular.md`, `otomasyon/chatgpt/codex205_ilerleme.md`, envanter `docs/drivers/codex205_belgeler.tsv`. Yeşil: `calistir_vektor205 calistir_cekirdek200 calistir_ag199 calistir_onbellek197 calistir_kem_os_arm calistir_kem_os_arm_ag calistir_arm_http111 calistir_masa176 calistir_altin_cikti calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari calistir_belge154 calistir_tarif_tasinabilir lint` ve `make -f Makefile -f tests/drivers/mk/192-uyg.mk calistir_uyg192` (`git fetch` yapma).
