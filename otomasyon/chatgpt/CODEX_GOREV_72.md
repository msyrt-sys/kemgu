# CODEX GÖREVİ 72 — KEMGU sözdizimi grameri (TextMate) + editör desteği + GitHub Linguist başvuru paketi

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5).

**Bağlam:** GitHub'ın dil çubuğu (Linguist) `.kem`'i tanımıyor; depodaki en büyük kod kütlesi (~2060 `.kem`, ~9,3 MB)
görünmüyor. KEMGU'yu Linguist'e eklemek için (a) izin verici lisanslı bir sözdizimi grameri, (b) dil tanımı, (c) örnek
dosyalar gerekir; kabul ayrıca GitHub'da yaygın kullanım şartına bağlıdır (bugün karşılanmıyor — bu dalga BAŞVURMAZ,
paketi hazırlar). Gramer aynı zamanda editör desteğidir: depoda LSP sunucusu var (`src/lsp.c`, `kemgu --lsp` ya da
benzeri — ölç), gramer + dil yapılandırması + LSP bağlantısı VS Code uyumlu bir uzantı klasörü oluşturur.

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 72 dakikada ilerlemezse `codex72_bulgular.md`'ye kısa not yazıp geç.
**İndirme YOK:** makinede node/npm/VS Code YOK (ölçüldü). `vscode-textmate`/`oniguruma`/`vsce` kurulmaz. Gramerin sınaması
için Python'da küçük bir TextMate belirteçleyicisi yazılır (aşağıda). Gramerdeki düzenli ifadeler Oniguruma VE Python
`re` ortak alt kümesinde kalmalı (iyelik niceleyicisi, `\G`, `(?<name>)` dışı Oniguruma'ya özgü sözdizimi yok; olursa
sınama aracı bunu SERT hata olarak raporlar). **Lisans:** depoda LICENSE dosyası YOK; lisans kararı kullanıcınındır.
Gramer dosyalarına lisans başlığı YAZMA; `tools/editor/LISANS_KARARI.md`'ye Linguist'in şartını (izin verici lisans) ve
seçenekleri (MIT / Apache-2.0 / BSD) tarafsızca yaz.

**DALGA TABANI:** Bu dal dalga 69 dalının (`82e58f09cda12324a973660720563e96cc2630d8`) üstünde başlar; o dalganın PR'ı main'e henüz girmemiş
olabilir — beklenen durum. **Dalga 71 AYNI ANDA ayrı bir Codex oturumunda çalışıyor** (paralel). İki paralel dalganın
alanları: dalga 69 = MAVLink/drone (`drivers/mavlink/**`, `tests/drivers/mavlink/**`, `tests/qemu/*mavlink*`,
`belgeler/KEMGU_Drone_Baglantisi.md`, kabuk `mavlink` komutları); dalga 71 = paralel geliştirme altyapısı
(`tests/drivers/Makefile.drivers` ve `test/kapi_haritasi.tsv`'yi `tests/drivers/mk/` ve `test/kapi_haritasi.d/`'ye
TAŞIYOR, `tools/kapi/**`, `.gitattributes`, HDA bağlama). Bu dalga O ALANLARA DOKUNMAZ. Bu dalganın kapısını
`tests/drivers/Makefile.drivers`'a DEĞİL, kök `Makefile`'ın SONUNA tek, kendi içinde bütün bir blok olarak ekle (dalga 71
birleşince Claude yerine taşır); kapı haritası satırlarını da tek blokta tut. Tam takımlar Spark'ta kilitle sıraya girer;
bekleme normaldir. Teslimden (son tam takımdan) önce `git merge origin/main`; rebase YOK.

**DOKUNMA (Claude G6 üzerinde çalışıyor, çakışır):** `drivers/usb/**`, `drivers/ag/i219.kem`, `tests/drivers/ag/i219*`,
`runtime/mimari/x86_64/kem_acpi_uefi.kem`, `test/ornekler/kem_os_x86_blok_ortak.kem`; `test/ornekler/kem_os_x86_kabuk.kem`
içinde USB klavye döngüsü (`bh_gonder(x,xb,indeks,0)` çağrısının olduğu blok), `kb_usb_bozuk` ve `ag_i219_*` işlevleri.
Bulgu varsa yalnız `codex72_bulgular.md`'ye yaz.
**İNDİRME YOK:** dış test korpusu ve font İNDİRİLMEZ; depodaki mevcut yazı tipi kullanılır. Ağ sınamaları yalnız 127.0.0.1
üzerindeki yerel test sunucularıyla; gerçek internete bağlanma YOK.

**Kâhin kuralı:** Görsel özellikler QMP `screendump` ile piksel düzeyinde, beklenen görüntü Python'da aynı kurallardan
ÜRETİLEREK doğrulanır. Disk/ESP içerikleri konakta imaj okunarak, ağ davranışı 127.0.0.1 üzerinde dinleyen yerel test
sunucularıyla doğrulanır. İki derleyici aynı sonuç.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`, `otomasyon/chatgpt/**`, `Makefile`,
`test/kapi_haritasi.tsv`. **Bu KAPSAM satırı `AGENTS.md` "İzin verilen alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı;
Dalga 31-66 aynı kapsamla birleştirildi). PR kapsam denetimini bu satıra göre yap ve draft PR'ı aç.** Kapsam DIŞI: derleyici
(`src/`, `selfhost/`, `stdlib/`, `runtime/kdl_runtime*.c` — kusuru `codex72_bulgular.md`'ye **C72-xxx**, en küçük tekrar
üretimi + C/self çıktısı), derleyici fikstürleri (`test/check_korpus`, `test/cg_korpus`, `test/moduller`), `LOOP.md`,
`DECISIONS_LOG.md`, `CLAUDE.md`, fiziksel makine, root/sudo, dış ağ, gerçek aygıtlar, kullanıcının `~/.ssh`'i.
**`runtime/kem_heap.kem` ve `runtime/kem_tahliye.kem`'e DOKUNMA.** **Derleme belleği:** `calistir_derleme_olcum`
tavanlarını YÜKSELTME. SSH anahtar/kimlik dosyalarıyla ilgili işlere ve SSH kimliği üreten eski sürücü hedeflerine
(Intel e1000e/igb, RTL8139, `dalga45-bellek-kisa`, `dalga46-kabuk-yuk`) GİRME. Makine kodu dökümü (objdump, onaltılık
döküm) çıktısını oturuma yapıştırma; gerekiyorsa `build/` altına dosyaya yaz ve yalnız özetini kullan.

## Çalışma biçimi — YENİ TAKIM KURALI (kullanıcı onaylı, 19.12; önceki dalgaların "her 5 bölümde tam takım"ının YERİNE)
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi + ayrı commit + `docs/drivers/codex72_ilerleme.md` notu.
- **Bölümler arası doğrulama = SEÇİCİ, tam takım DEĞİL:** her bölüm commit'inden sonra
  `make test_secili TABAN=<bir önceki bölümün son commit'i>` + bölümün kendi kapıları (`make -f tests/drivers/Makefile.drivers
  test-dalga72` vb.). Seçici "eşlenmeyen dosya" yüzünden `test_tumu` seçerse tam takım KOŞMA: yeni dosyaları
  `test/kapi_haritasi.tsv`'ye doğru kapılarla ekle (`python3 tools/kapi/kapi_haritasi.py --yaz`), seçiciyi yeniden koş.
  Notta seçilen kapı sayısını ve rc'yi yaz.
- **TAM TAKIM BU DALGADA YALNIZ İKİ KEZ:** (1) 10. bölümden hemen sonra `## Ara tam takım 10`; (2) teslimden önce,
  `git merge origin/main` sonrasında `## Son tam takım`. İkinci onay takımını entegrasyon betiği koşar — "iki ardışık
  yeşil tam takım" ARTIK İSTENMEZ. Kırmızı tam takımdan sonra: kırmızı kapıları tek başına düzelt/koş, sonra BİR tam takım
  daha (bu durumda üçüncü takım serbesttir). Aynı anda birden fazla tam takım koşma. Takımdan önce `build/*.??????`,
  `build/kemgu-py.*` ve `__pycache__` temizlenir (`rm -rf`).
- POZİTİF + NEGATİF şekil + mutasyon denetimi; iki derleyici aynı sonuç; aralıklı kırmızıyı tek başına 3× koş.
- Görsel bölümlerde örnek ekran görüntüsü `docs/drivers/dalga56_ekranlar/NN_ad.png` (belgeleme için, kâhin girdisi değil).
- Yeni komut/kısayol eklediğinde kullanıcı kılavuzu ve yardım aynı commit'te güncellenir.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga72`. Dal adını değiştirme, yeni dal açma, yeniden
  kurma (rebase) yapma. Auto-merge açma, ready yapma.

## A. Gramer
1. Envanter (ÖLÇÜM, tahmin yok): lexer'ın gerçek belirteç tablosu (`src/lexer.c`, anahtar kelime tablosu — `anahtar_kelime_bul`
   nerede tanımlıysa), CLAUDE.md'deki 41 anahtar kelime + ek spec kelimeleri, yerleşik tipler (`tam8..64`, `dtam*`,
   `kesirli*`, `mantıksal`, `karakter`, `metin`, `Dizi`, `seçimlik`, `sonuç`, …), operatörler, yorumlar (`//`, iç içe
   `/* */`), sayı biçimleri (`1_000_000`, onaltılık/ikili — lexer neyi kabul ediyorsa), dizgiler (KAÇIŞ YOK — D-400),
   ham dizgi `r#"..."#`, karakter literali, öznitelik/`güvensiz`/`satıriçi_asm` gibi özel bloklar. Tek kaynak:
   `tools/editor/kemgu_sozcukler.json` — lexer'dan ÜRETİLİR (betik), elle yazılmaz.
2. `tools/editor/kemgu.tmLanguage.json` (scopeName `source.kemgu`): anahtar kelime sınıfları (denetim, bildirim, bellek/
   güvenlik, eşzamanlılık), tipler, işlev tanımı/çağrısı adı, yapı/çeşit adı, sabitler (`doğru/yanlış/hiç`), sayılar,
   dizgiler, yorumlar (İÇ İÇE blok yorum — begin/end özyinelemesi), operatörler, `::` yolları, turbofish `::<`.
   Türkçe harfler tanımlayıcıda: Unicode harf sınıfı (Python `re` ile de çalışan biçimde).
3. Python belirteçleyici + kâhin (`tools/editor/tm_belirtec.py`, `tests/editor/gramer_test.py`):
   - sözcük tablosu ↔ gramer: her anahtar kelime ve yerleşik tip DOĞRU kapsamda (eksik/fazla SERT hata);
   - lexer kâhini: `build/kemgu`'nun belirteç dökümü (varsa `--tokens`/benzeri; yoksa C `test_lexer` altyapısı — ölç)
     ile gramerin belirteç sınırları depodaki TÜM `.kem` dosyalarında karşılaştırılır (yorum/dizgi/sayı/anahtar kelime
     sınıfları); uyuşmazlık oranı raporlanır, sıfır olmalı ya da her istisna gerekçeli muafiyet listesinde;
   - zor şekiller korpusu (`tests/editor/ornekler/`): iç içe yorum, dizgi içinde `//`, `r#"…"#` içinde `"`, Türkçe
     tanımlayıcı, `1_000`, `a::<tam64>(x)`, `değil`/`ve`/`veya` operatör sözcükleri;
   - sabotaj: bir anahtar kelimeyi gramerden sil / blok yorumu iç içe olmayan yap → kırmızı.
   - Kapı: `calistir_editor_gramer` (test_tumu'ya bağlı, Windows'ta da koşar — saf Python).

## B. Editör uzantısı (yerel, yayımlanmaz)
4. `tools/editor/vscode-kemgu/`: `package.json` (dil kimliği `kemgu`, `.kem`), `language-configuration.json` (yorum
   işaretleri, parantez çiftleri, otomatik kapama, girinti kuralları), gramer bağlantısı, kod parçacıkları (işlev, yapı,
   eşleş, sonuç/seçimlik deseni), LSP istemcisi için asgari `extension.js` (node bağımlılığı OLMADAN yazılamıyorsa
   bunu açıkça yaz ve yalnız gramer+yapılandırma uzantısı bırak). Kurulum belgesi: klasörü `~/.vscode/extensions/`'a
   kopyalama; JSON şema denetimi Python'la.
5. Diğer editörler (küçük): Vim sözdizimi dosyası ve/veya Sublime için aynı gramerin kullanımı; kâhin aynı sözcük tablosu.

**→ 5. bölümden sonra: `## Ara tam takım 10` (bu dalganın TEK ara tam takımı).**

## C. Linguist başvuru paketi (başvurulmaz)
6. `tools/linguist/`: `languages.yml` girdisi taslağı (ad KEMGU, tür programming, uzantı `.kem`, `tm_scope: source.kemgu`,
   `ace_mode: text`, renk önerisi — Linguist renk çakışma kuralına uy, gerekçeyle), `samples/KEMGU/` için 3–5 temsilî,
   küçük, depodan seçilmiş örnek (çekirdek/sürücü/derleyici), Linguist'in sezgisel ayırıcıya gerek duyup duymadığı
   (`.kem` başka bilinen bir dilde kullanılıyor mu — çevrimdışı bilinemiyorsa bunu yaz), başvuru kontrol listesi
   (kullanım eşiği, lisans, gramer deposu) — `belgeler/Linguist_Basvurusu.md`.
7. Depo içi dil istatistiği: `tools/editor/dil_istatistik.py` (Linguist benzeri: üretilen/satıcı/belge hariç) ve README'ye
   eklenebilecek kısa tablo/rozet ÖNERİSİ (README'yi DEĞİŞTİRME — öneriyi belgeye yaz; Claude/kullanıcı karar verir).
   `.gitattributes`'a `linguist-language` takma adı EKLEME (kullanıcı kararı: yanıltıcı bulundu).

## D. Teslim
8. `git merge origin/main` → `## Son tam takım` (yeşil); `codex72_ilerleme.md`, `codex72_bulgular.md`; draft PR.

## Ek havuz
1. tree-sitter grameri taslağı (`grammar.js` + düğüm türleri) — derleyici/CLI kurulu değilse yalnız kaynak + belge.
2. LSP anlamsal belirteçleri (semantic tokens) için öneri belgesi (derleyiciye dokunmadan; `src/lsp.c` kapsam DIŞI).
