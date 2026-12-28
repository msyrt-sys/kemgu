# CODEX GÖREVİ 122 — Otuz gerçek program: KEMGU'yu ilk kez kullanan bir programcı ne yaşar?

**1.0 ölçütü: H2 (dil donar), H3 (dil ve derleyici doğruluğu), H8 (belgeler)** (`belgeler/KEMGU_1.0_Hedefi.md`). Ölçüte bağlanamayan fikir `codex122_bulgular.md`de "1.0 sonrası" başlığına yazılır.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Bir madde 150 dakikada bitmezse o anki sonucu yaz, sonrakine geç. Her on programda bir commit at.

**DALGA TABANI:** `codex/dalga122` dalının ilk commit'i. Teslimden önce `git merge entegre/113` ve `git merge origin/main`; rebase YOK. Auto-merge ve `gh pr ready` YOK. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA.
**MAKİNE PAYLAŞIMLI VE YÜKLÜ; Claude tam takım koşuyor:** `make` en çok -j2, QEMU yok, tam takım yok, `MemAvailable` 10 GB altındaysa derleme başlatma. Her program `systemd-run --user --scope -p MemoryMax=2G` ile koşar.
**DOKUNMA:** `selfhost/`, `tohum/`, `stdlib/`, `runtime/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. Kusur onarılmaz, en küçük programıyla **C122-xxx** kaydı olur.
**KAPSAM:** `test/ornekler/gunluk122/**`, `tools/derleme/gunluk122.py`, `tests/drivers/mk/122-*.mk`, `test/kapi_haritasi.d/122-*.tsv`, `belgeler/kitap/**`, `docs/drivers/codex122_*`, `otomasyon/chatgpt/**`, üretilen haritalar.

## A. Otuz program (H3)
1. Her biri 150–600 satır, bir programcının gerçekten yazacağı türden ve **derleyicinin iç yapısına bakmadan**, yalnız dil kitabı, dil tanımı ve standart kütüphane belgeleriyle yazılır. Konular birbirinden farklı olsun: hesap makinesi (öncelikli ayrıştırıcı), INI/CSV/JSON dönüştürücü, metin sarmalayıcı, kelime sayacı, takvim, banka defteri, stok takibi, öncelik kuyruklu görev planlayıcı, en kısa yol, sudoku, satranç hamle üretici, yaşam oyunu, matris çözücü, büyük tam sayı, kesirli hesap, Huffman, LZ sıkıştırma, durum makinesi, olay benzetimi, küçük sanal makine ve çeviricisi, düzenli ifade, şablon motoru, işaretleme dili → düz metin, resim (PGM/BMP) işleme, ses örneği işleme, istatistik raporu, görev ve kanal kullanan iş havuzu, modüllere bölünmüş üç program, generic kap kütüphanesi ve kullanımı, özellik (`özellik`/`uygula`) ağırlıklı şekil/çizim programı.
2. Dilin bütün parçaları birlikte kullanılsın: generic + özellik + kapanış + `eşleş` + `sonuç` + modül, 2^33 üstü `tam64`, dar türler, kesirli, Türkçe metin, büyük girdi. Alışılmış ama az denenen yazımları seç (zincirleme çağrı, iç içe kurucu, kapanış döndüren işlev, yapı içinde çeşit içinde dizi, desen koşulu).
3. Her programın beklenen çıktısı **Python'da bağımsız yazılmış eşinden** gelir (en az üç girdi: olağan, uç, büyük). Program ASan altında ve -O2'de aynı çıktıyı verir.
4. İlk yazışta derlenmeyen HER satırı kaydet (`docs/drivers/codex122_ilk_deneme.tsv`: program, satır, tanı kodu, neden: benim hatam / belge eksik ya da yanıltıcı / tanı iletisi anlaşılmaz / derleyici geçerli programı reddetti / derleyici kabul etti ama üretim ya da clang düştü). Bu tablo dalganın en değerli çıktısıdır: düzeltip geçme, önce yaz.
## B. Kusurlar
5. Derleyici ya da kütüphane kusurlarını en küçük programa indir, `C122-xxx` olarak yaz: beklenen, ölçülen, kaçınma yolu, olası kök (`dosya:satır`). Yanlış çıktı veren program en önemli bulgudur.
## C. Kitap ve tanılar (H2, H8)
6. "Belge eksik" dediğin her satır için kitabı düzelt (kapsamındaki dosyalar); örnekler kitap kapısında koşar.
7. En çok karşılaştığın on tanının iletisini değerlendir: programcı ne yapacağını anlıyor mu? Daha iyi Türkçe ileti önerisi (yalnız öneri tablosu, derleyiciye dokunma).
8. Dilde can sıkan on şey: her biri için gerçek programdan satır, bugünkü yazım, önerilen yazım, geriye uyumlu mu. Karar sahibinindir; kısa tut.
## D. Kalıcı kapı ve teslim
9. `calistir_gunluk122`: otuz programı derler, koşturur, Python eşinin **kayıtlı** çıktısıyla karşılaştırır; 60 saniyenin altında; tek karakterlik çıktı bozulmasını ve tek girdinin atlanmasını yakaladığını göster.
10. `calistir_uretilenler calistir_kapi_kayit calistir_kapi_kapsam calistir_belge_baglari calistir_kitap lint` yeşil. `docs/drivers/codex122_ilerleme.md`, `docs/drivers/codex122_bulgular.md` (en üstte üç cümle: kaç satır ilk yazışta derlenmedi, kaçı derleyicinin kusuru, dil bu programlar için hazır mı); taslak PR.
