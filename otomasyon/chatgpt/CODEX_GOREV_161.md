# CODEX GÖREVİ 161 — "Ölçülmüyor" kalan 1.0 ölçütleri kayda bağlansın

**1.0 ölçütü: H1, H5, H8** (H1.6, H1.11, H1.14, H5.11, H8.3; `tools/kabul/olcut.tsv`).

**Neden:** Dalga 156'dan sonra beş ölçüt hâlâ "ölçülmüyor". Beşi de makinenin dışındaki bir kanıta bakıyor: CI koşusu, yayımlanmış etiket, her main birleşmesinden sonraki G6 açılışı, G6'da geçen takım, kılavuzla yapılan açılış. Bu kanıtları kaydedecek ve denetleyecek araç yok, bu yüzden 1.0'a uzaklık okunamıyor.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/`, `tohum/`, `drivers/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `editor/`, `tests/drivers/**` (yeni .mk dışında), `tools/kabul/fiziksel.tsv` içine satır yazma. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga161` dalının ilk commit'i. Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, QEMU tek tek, tam takım ve geniş takım yok.
**KAPSAM:** `tools/kabul/**`, `tests/kabul155/**`, `tests/kabul161/**`, `tests/drivers/mk/161-kanit.mk`, `tests/drivers/mk/110-mk-takim.mk` (tek satır), `belgeler/KEMGU_1.0_Hedefi.md` (yalnız üretilen tablo), `belgeler/` içinde yeni tek sayfa `Kabul_Kaydi.md` ve `belgeler/README.md` satırı, `tools/kosucu/bellek.tsv`, `docs/drivers/codex161*`, `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/161-*.tsv`, üretilen haritalar.

1. Beş ölçütün her biri için: kanıt nedir, kim üretir, hangi alanlar zorunlu (commit, tarih, koşu kimliği, sonuç, günlük karması), hangi değişiklikten sonra bayatlar. Var olan kayıt biçimlerini (`fiziksel.tsv`, `--takim`) kullan; yeni biçim ancak gerekirse.
2. Çevrimdışı ekleyiciler: CI koşusunu anlatan JSON dosyası (GitHub Actions `runs` ve `jobs` yanıtının kaydedilmiş hâli), `git show-ref --tags` çıktısı, G6 açılış günlüğü, G6 takım özeti (`HH:MM ağaç commit rc=N süre=Ndk (G6)` ve `*** ... Error` satırları). Araç ağa çıkmaz, girdi dosyasını okur, kayıt satırı önerir. Kaydı yazma ayrı ve açık bir bayraktır.
3. Ret gereken girdiler: başarısız ya da iptal edilmiş koşu, tek işletim sistemi, commit'i eksik ya da depoda olmayan kayıt, başka deponun koşusu, gelecekteki tarih, yinelenen kimlik, yarım günlük, kırmızı satırı olan ama rc=0 yazan özet, atlanan kapıyı geçti sayan özet.
4. H5.11 "her main birleşmesinde": main'in birleşme listesiyle kayıtları karşılaştır, eksik birleşmeleri adıyla yaz. Kaç ardışık birleşmenin yeterli olduğuna sen karar verme; eşik kayıtlı değilse "kullanıcı kararı" de.
5. `durum.py` bu beş satırı artık kayıttan okur. Örnek girdiler sınama dizininde kalır, gerçek kayda hiçbir satır girmez. Kanıt yokken durum "ölçülmüyor" değil "açık · kayıt bekleniyor" ve eksik alan adıyla görünür.
6. `Kabul_Kaydi.md`: sorumlu kişi 1.0 kanıtını hangi üç komutla kaydeder. Komutlar sınamada gerçekten koşar.
7. Bozmalar, beklenen iletiyle kırmızı: commit denetimini kaldır, sonuç alanını yok say, bayatlamayı kapat, eksik birleşmeyi gizle.
8. Kapı `calistir_kanit161` (20 saniyeden az, ağ ve QEMU yok, `test_tumu`na bağlı). `codex161_ilerleme.md`, `docs/drivers/codex161_bulgular.md`. `calistir_kanit161 calistir_kabul155 calistir_kapi_kayit calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler lint` yeşil (`git fetch` yapma).
