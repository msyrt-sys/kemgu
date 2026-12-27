# CODEX GÖREVİ 113 — Kanıtlanmış hız kazançlarını standart kütüphaneye uygula; yavaş döngü biçimlerinin matrisi

**1.0 ölçütü: H0 (başarım), H4 (bellek), H6 (masaüstü)** (`belgeler/KEMGU_1.0_Hedefi.md`; numara uymuyorsa belgedeki karşılığını yaz). Ölçüte bağlanamayan fikir `codex113_bulgular.md`de "1.0 sonrası" başlığına yazılır, UYGULANMAZ.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Bir madde 120 dakikada bitmezse o anki sonucu yaz, sonrakine geç; yarım kalan madde ağacı kırık bırakmaz. Her bölüm bitince commit at.

**DALGA TABANI:** `codex/dalga113` dalının ilk commit'i (`entegre/113`den). `make test_secili TABAN=` için onu kullan. Teslimden önce `git merge origin/main`; rebase YOK. Auto-merge ve `gh pr ready` YOK. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA.

**MAKİNE PAYLAŞIMLI VE YÜKLÜ** (yük 45–60, 20 çekirdek): aynı anda en çok 3 QEMU, `make` en çok -j3. Dalga 109 `kc109`da çalışıyor; o ağaca dokunma. Tam takım KOŞMA. Elle koştuğun her üretilmiş program `~/sinirli.sh <komut>` ile koşar.

**DOKUNMA:** `selfhost/`, `tohum/`, `src/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. Derleyici kusuru onarılmaz, en küçük programıyla **C113-xxx** kaydı olur.

**KAPSAM:** (bu dalgaya özel istisna) `stdlib/**`, `test/stdlib/**`, `test/programlar110/**`, `tools/derleme/**`, `test/dilsinama/**`, `tests/qemu/**`, `tests/drivers/**`, `test/kullanici/**`, `test/ornekler/kem_os*`, `drivers/**`, `runtime/` içinde KEMGU-OS çekirdek ve mimari dosyaları (yukarıdaki yasaklar dışında), `tools/kapi/**`, `test/kapi_haritasi.d/113-*.tsv`, `tests/drivers/mk/113-*.mk`, `docs/drivers/codex113_*`, `belgeler/kitap/**`, `belgeler/Surum_Notlari_1.0.md`, `otomasyon/chatgpt/**`, üretilen haritalar.

## A. Standart kütüphane (ana teslim)
Dalga 112 (`docs/drivers/codex112_bulgular.md`) nedenleri ölçtü. Şimdi genel çözümü uygula; imza ve anlam DEĞİŞMEZ.
1. Dosyadan bayt bayt okuma: her baytta tutamaç doğrulanıp kilit alınıyor (1 GB'da 14,8 sn, C 2,2 sn). Runtime'a dokunmadan, var olan toplu okuma yerleşikleriyle `ikili_oku`, satır okuma ve benzeri işlevleri parça parça oku. Uygun yerleşik yoksa C113 kaydı: istenen yerleşiğin imzası, sözleşmesi (NUL, dosya sonu, hata, dizin açma, paylaşılan tutamaç) ve deneyle ölçülen kazancı; Claude ekler. Tutamacı kilitli tutarak süreyi kısaltan çözüm YASAK (paylaşılan dosyada davranışı değiştirir).
2. `bol_metin` ve akrabaları (`bol`, `kirp`, `satirlar`, `degistir`…): tek baytlık ayraçta ara konum dizisi kurmadan tara; çok baytlı, boş, art arda ayraç ve çok baytlı UTF-8 aynı kalır.
3. Yazma tarafı: bayt bayt yazan her stdlib yolu için tek seferde yazma; NUL içeren içerik bozulmaz.
4. Aynı tarama bütün `stdlib/`de: gereksiz tam kopya (`metin_baytlari` + `metin_kes` döngüleri), karesel birleştirme, her turda yeniden hesaplanan uzunluk. Her değişiklik için önce/sonra CPU ve tepe bellek; kazancı ölçülemeyen değişikliği GERİ AL.
5. Doğruluk: eski ve yeni sürümü aynı 10.000 rastgele + sınır girdisinde karşılaştıran diferansiyel sınama (boş, tek bayt, 64 KB sınırı ±1, NUL, bozuk UTF-8, dosya sonu satırsız). `calistir_std110`, `calistir_stdlib_check`, `calistir_program110` yeşil.
## B. Yavaş döngü biçimleri (derleyici için girdi)
6. `/home/msyrt/dizi_topla_ornek.kem`de ayrı işlevde yazılmış toplama döngüsünü LLVM vektörleştiriyor; dalga 112'nin `dizi` işi ise C'nin 4,3 katı sürüyor. Farkın NEDENİNİ bul: aynı işi yazım biçimlerine göre dene (ayrı işlev / `main` içi / iç içe döngü; `iken` / `için`; sınır `dizi_boyut(d)` her turda / değişkende / sabit; parametre / yerel / alan / kapanış; tam8…tam64, kesirli32/64; okuma / yazma / iki dizi; döngü içinde başka çağrı varken). En az 60 biçim: vektörleşti mi, C'ye oranı, LLVM'in verdiği neden (`-Rpass-missed`, `-Rpass-analysis`).
7. Her yavaş biçim için derleyicinin üretmesi gereken en küçük IR değişikliğini `build/` kopyasında göster: önce/sonra IR parçası, süre, çıktı aynı, sınır aşımında panik AYNI yerde. Derleyiciye yama yapma. Sonuç tablosu: biçim ailesi, neden, IR değişikliği, kazanç, kaç gerçek programı etkilediği.
## C. Sayı ve metin çevirme
8. `tam_oku` / `kesirli_oku` / sayı → metin yollarının maliyeti: kısa sayılarda (1–9 basamak) hızlı yol önerisi, taşma ve hata davranışı aynı. Runtime değişikliği gerekiyorsa yama metnini `docs/drivers/codex113_oneri.patch` olarak ver, uygulama.
## D. Teslim
9. Kapılar: `test_tumu`ya toplam en çok 40 sn, süre eşiği yok (sayaç ve çıktı eşitliği). `calistir_uretilenler calistir_kapi_kayit calistir_belge_baglari calistir_paylasim_denetimi calistir_editor_gramer calistir_kitap calistir_derleme_olcum lint` yeşil. Windows'ta satır sonu `\r\n` olabilir.
10. `docs/drivers/codex113_ilerleme.md`, `docs/drivers/codex113_bulgular.md` (en üstte tek tablo: iş, önce, sonra, C); sürüm notuna bir satır; taslak PR.
## E. Ek havuz (vakit kalırsa)
11. `test/programlar110` altı programını yeni kütüphaneyle yeniden ölç; kalan farkın en büyük üç nedenini ayır.
12. İki yeni gerçek program (en az 200'er satır, C karşılığıyla): günlük dosyası çözümleyici ve küçük şablon motoru. Kitap kurallarına uygun, kapıda çıktı eşitliği.
