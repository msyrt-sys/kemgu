# CODEX GÖREVİ 81 — H2: "KEMGU Dil Tanımı 1.0" (tek sürümlü belge, her kural örnekli ve kapılı)

**1.0 ölçütü: H2** (`belgeler/KEMGU_1.0_Hedefi.md`, D-984). Ölçüte bağlanamayan fikir `codex81_bulgular.md`'de "1.0 sonrası"
başlığına yazılır, UYGULANMAZ.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler: "rc=0 bir İDDİADIR", "Beklenmedik
sonuç önce ARACI şüpheli kılar", "Test sayılarını belgeye gömme (D-492)".

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 75 dakikada ilerlemezse `codex81_bulgular.md`'ye kısa not yazıp geç.

**DALGA TABANI:** `b39c4ad8` (birleşik dal; dalga 77/78/79 ve Claude'un derleyici işi içinde, main'e birazdan girer). **Dalga 80
AYNI ANDA ayrı bir oturumda koşuyor.** Tam takımlar Spark'ta kilitle sıraya girer (bekleme normaldir; `~/kemgu-bin/make` kilidi
KENDİSİ alır, dışına ikinci `flock` SARMA). Makine dolu. Teslimden önce `git merge origin/main`; rebase YOK.

**Bağlam (başlamadan ÖLÇEREK doğrula):**
- Dilin tanımı bugün parça parça: `belgeler/` altında Lexer, Grammar (EBNF), Bellek Modeli, Linear, Sabitsüre, Realtime … ve
  `CLAUDE.md` "Dil Temelleri". Bir kısmı eskidir. Kitap (`belgeler/kitap/`) öğreticidir, tanım değildir.
- **Doğruluk kaynağı çalışan derleyicidir**, belge değil: `src/` (C) ve `selfhost/codegen.kem` (KEMGU). Belgeyle derleyici ayrışırsa
  derleyicinin davranışı yazılır, ayrışma **C81-xxx** bulgusu olur. İki derleyici ayrışırsa o da bulgudur.
- Diğer ajanlar için: `build/kemgu --check` / `build/codegen --check` okunur tanı ve çıkış kodu verir; `--checkdump` düz döküm.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/kdl_runtime*.c`, `runtime/kdl_bolge.*`, `test/*_harness.sh` (mevcutlar),
`test/check_korpus`, `test/cg_korpus`, `test/parse_korpus`, `test/moduller`, `test/gomulu_korpus`, `test/lsp_korpus`, `tools/lsp/`,
`tools/altin/`, `tools/tohum/`, `tests/derleyici/`, dalga 80'in alanı (`drivers/**`, `test/ornekler/**`, `tests/drivers/**`
mevcutları, `tools/disk/**`, `tools/g6/**`, `tests/qemu/**`), `belgeler/kitap/**`, `belgeler/KEMGU_1.0_Hedefi.md`, `LOOP.md`,
`DECISIONS_LOG.md`, `CLAUDE.md`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`. Derleyici kusurunu DÜZELTME: **C81-xxx**
(en küçük örnek + iki derleyicinin çıktısı).

**KAPSAM:** `belgeler/dil/**`, `test/dil_tanimi/**`, `tools/belge/dil_*`, `tests/belge/**` (yeni dosyalar), `tests/drivers/mk/81-*`,
`docs/**`, `otomasyon/chatgpt/**`, `Makefile` (yalnız `include` satırı), `test/kapi_haritasi.d/81-*`, `test/olcum/kapi_disarida.tsv`,
üretilen haritalar.
**Bu KAPSAM satırı `AGENTS.md` "İzin verilen alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı; Dalga 31-80 aynı düzenle yürüdü).
PR kapsam denetimini bu satıra göre yap ve draft PR'ı aç.** Kapsam DIŞI: fiziksel makine, G6, root/sudo, dış ağ, indirme.

## Çalışma biçimi
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi (belgede bir kuralı, örnekte bir beklentiyi geçici bozup kapının
  yakaladığını göstermek) + ayrı commit + `docs/drivers/codex81_ilerleme.md` notu.
- **Bölümler arası SEÇİCİ doğrulama:** `make test_secili TABAN=<bir önceki bölümün son commit'i>` + bölümün kendi kapıları.
  Eşlenmeyen dosyayı `test/kapi_haritasi.d/81-*.tsv`'ye ekle; tam takım KOŞMA.
- **TAM TAKIM YALNIZ BİR KEZ:** teslimden önce, `git merge origin/main` sonrasında. Takımdan önce `build/*.??????`,
  `build/kemgu-py.*`, `build/surec.*`, `build/nic.*`, `build/nic_gunluk.*` ve `__pycache__` temizlenir.
- **Yeni kapı KÖK `test_tumu`'ya bağlanmalı** (`tests/drivers/mk/81-*.mk` + kök `Makefile`'da `include`). Doğrula:
  `make calistir_kapi_kayit`. Yeni kapıların toplamı ≤ 2 dk. Windows'ta da koşar (`$(EXE)`, UTF-8, CRLF).
- Python standart kitaplığı; yeni bağımlılık YOK. Belgeler Türkçe, kısa cümleli; her bölüm önce kuralı, sonra örneği verir.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga81`. Dal adını değiştirme, yeni dal açma, rebase,
  auto-merge, ready YOK.

## A. İskelet ve kural numaraları
1. `belgeler/dil/KEMGU_Dil_Tanimi_1.0.md` (gerekirse bölüm başına dosya, tek dizin sayfası). Her normatif kural kararlı bir kimlik
   taşır: `DT-SOZ-012` gibi (SOZ sözcük, SÖZDIZIM, TIP, BEL bellek, ES eşzamanlılık, YER yerleşik, CAL çalışma zamanı, MOD modül).
2. Eski belgelerin durumu tabloda: hangisi yerini bu tanıma bırakıyor, hangisi gerekçe belgesi olarak kalıyor. Eski dosyaları
   SİLME; başlarına tek satırlık yönlendirme önerisini bulgulara yaz.

## B. İçerik (her kural derleyiciden doğrulanır)
3. **Sözcük yapısı:** UTF-8, yorumlar, sayılar, metin/ham metin/karakter (dizgi literalinde kaçış YOK), işleçler, anahtar sözcükler
   (liste derleyiciden ÜRETİLİR), bağlamsal sözcükler.
4. **Sözdizimi:** tam EBNF; iki derleyicinin kabul ettiği dilin aynısı. Öncelik tablosu.
5. **Tipler:** bütün tipler, dönüşümler, literal tipleme, çıkarsama, uyumluluk, generic ve özellik kuralları, desenler, `eşleş` tamlığı,
   modüller ve görünürlük, ad çözümü ve gölgeleme, ayrılmış yerleşikler.
6. **Bellek ve değer anlamı:** kopya/referans geçişi, bölge kuralları (kullanıcının gördüğü kadarıyla), lineer tipler, `güvensiz`.
7. **Eşzamanlılık, sabit süre, gerçek zaman:** görev/kanal, `sabitsüre`, `gerçekzamanlı`.
8. **Çalışma zamanı davranışı:** panik nedenleri ve iletileri, aritmetik taşma (sarar), bölme/kaydırma, dizi sınırı, çıkış kodları.
9. **Yerleşikler:** adı, imzası, anlamı; liste kaynaktan ÜRETİLİR.
10. **Tanı kodları:** kod, ileti, ilgili kural kimlikleri; liste kaynaktan ÜRETİLİR.

## C. Örnekler ve kapı
11. `test/dil_tanimi/<kural>.kem` ya da belgenin içindeki işaretli kod blokları: her kural için en az bir GEÇERLİ örnek (derlenir, koşar,
    beklenen çıktı/çıkış kodu) ve kural bir yasaksa bir GEÇERSİZ örnek (beklenen tanı kodu + satır).
12. Kapı `calistir_dil_tanimi`: (a) her kuralın örneği var, her örneğin kuralı var; (b) örnekler iki derleyicide de beklendiği gibi;
    (c) üretilen listeler güncel; (d) iç bağlantılar geçerli. Örneği olmayan kural kırmızıdır, istisna listesi YALNIZ küçülür.
13. **1.0 uyumluluk sözü** (taslak): 1.0 kaynağı 1.x'te derlenir; neyin söz kapsamında olduğu ve olmadığı. **Açık dil kararları**
    listesi: her biri için seçenekler ve öneri; karar VERME, sahibine bırak.

## D. Teslim
14. `git merge origin/main` → `## Son tam takım`; `codex81_ilerleme.md`, `codex81_bulgular.md` (C81-xxx; "1.0 sonrası"; önerilen LOOP
    metni); draft PR.

## Ek havuz (yalnız 1–14 bittiyse)
1. Tanımın terim sözlüğü ve dizini; kitap bölümlerinden kural kimliklerine bağlantı önerileri (kitabı değiştirme, listele).
2. EBNF'den Tree-sitter gramerine (`calistir_editor_gramer`) uyum denetimi: ayrışan kurallar listesi.
