# CODEX GÖREVİ 156 — Ölçülmeyen on beş 1.0 ölçütüne kanıt

**1.0 ölçütü: H0–H8** (`tools/kabul/olcut.tsv`, `belgeler/KEMGU_1.0_Hedefi.md`).

**Neden:** Dalga 155'in `tools/kabul/durum.py` aracı 58 alt maddenin 15'ine "ölçülmüyor" diyor: H0.1–H0.4, H0.6, H1.6, H1.11, H1.12, H1.14, H2.3, H3.2, H3.3, H4.4, H5.11, H8.3. Ölçülmeyen ölçüt hiç karşılanmış sayılamaz. H2.2 de yanlış eşikle açık görünüyor: belge "en çok 41 anahtar sözcük" diyor, dilde 46 var.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/`, `tohum/`, `drivers/`, `editor/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `belgeler/` altında `KEMGU_1.0_Hedefi.md` dışındaki her şey (dalga 154 düzenliyor). Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga156` dalının ilk commit'i. Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA. Gerçek aygıt ve sistem ayarı yok.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, tam takım yok, QEMU yok. Süre ölçümü yük altında güvenilmez: duvar saati yerine tekrarların en küçüğü ve işlemci süresi; eşiği makine türüne göre ayrı tut.
**KAPSAM:** `tools/kabul/**`, `tests/kabul155/**`, `tests/kabul156/**`, `test/olcum/**`, `belgeler/KEMGU_1.0_Hedefi.md`, `tests/drivers/mk/155-kabul.mk`, `tests/drivers/mk/156-kabul.mk`, `docs/drivers/codex156*`, `otomasyon/chatgpt/**`, üretilen haritalar.

1. Her madde için: ölçütün cümlesi, neden ölçülmüyordu, kullanılabilecek var olan kapı ya da kayıt. Önce var olanı bağla; yeni kapı ancak hiçbiri ölçmüyorsa.
2. H0 oranları: C derleyicisi kaldırıldı, son C ölçümü depoda kayıtlı. Oran o kayda göre, aynı makine türünde ölçülür; makine türü farklıysa "ölçülemedi" denir, uydurma katsayı yok.
3. H3.2/H3.3 ve H2.3: dil tanımındaki garanti cümleleri, `inceleme`/`garanti` korpusu ve `LOOP.md` açık G maddeleri birbirine bağlanır; açık sessiz yanlışı olan garanti "açık" görünür.
4. H1.11, H1.14, H8.3, H5.11 gibi dışarıdan doğrulanan maddeler için kanıt kaydı biçimi: etiket adı, CI koşu kimliği, fiziksel kayıt satırı. Kaydı elle doldurma; boşsa "ölçülmüyor" kalsın ve kimin neyi yapması gerektiğini tek cümleyle yaz.
5. H2.2: belge ile gerçek liste arasındaki farkı göster (hangi 5 sözcük). Eşiği kendin değiştirme; "kullanıcı kararı" yap.
6. Kayıt tarafı: tam takım çıktısı `--takim` ile verildiğinde H maddelerinin hangilerinin kapandığını örnek bir takım kaydıyla (sentetik, testte) sına.
7. Kapı `calistir_kabul156` ya da var olan `calistir_kabul155` genişletmesi; 2 dakikadan az; en az 10 sabotaj.
8. `codex156_ilerleme.md`, `docs/drivers/codex156_bulgular.md`. `calistir_kabul155 calistir_belge_baglari calistir_kapi_kayit calistir_kapi_kapsam calistir_uretilenler lint` yeşil (`git fetch` yapma).
