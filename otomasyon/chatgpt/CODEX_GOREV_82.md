# CODEX GÖREVİ 82 — H1(e): C derleyicisi emekli olunca kaybolacak sınamaların yerini doldurma

**1.0 ölçütü: H1(d) ve H1(e)** (`belgeler/KEMGU_1.0_Hedefi.md`, D-984). Ölçüte bağlanamayan fikir `codex82_bulgular.md`'de "1.0
sonrası" başlığına yazılır, UYGULANMAZ.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler: "rc=0 bir İDDİADIR", "Beklenmedik
sonuç önce ARACI şüpheli kılar", "Yeni kural = korpusa ayırt edici örnek + pozitif şekil".

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 75 dakikada ilerlemezse `codex82_bulgular.md`'ye kısa not yazıp geç.

**DALGA TABANI:** `f676834b` (`h1/tek`; main + Claude'un son derleyici işi, birazdan main'e girer). Bu dalga sırasında başka Codex
oturumu YOK, ama Claude aynı makinede derleyici üzerinde çalışır. Tam takımlar kilitle sıraya girer (bekleme normaldir;
`~/kemgu-bin/make` kilidi KENDİSİ alır, dışına ikinci `flock` SARMA). Süre ölçümü `OLCULEMEDI` olabilir. Teslimden önce
`git merge origin/main`; rebase YOK.

**Bağlam (başlamadan ÖLÇEREK doğrula):**
- İki derleyici var: C (`src/`) ve KEMGU ile yazılmış olan (`selfhost/codegen.kem` → `build/codegen`). 1.0'da C emekli olur.
- `make KEMGU_TEK=1 …` yeni kiptir: `build/kemgu` KEMGU derleyicisidir, C yalnız karşılaştırma kapılarında `build/kemgu_c` olarak
  durur. Bütün çekirdek/sürücü/QEMU kapıları bu kipte yeşil ölçüldü (23.12).
- C gidince iki şey kaybolur: (1) `test/test_*.c` birim testlerinin `src/`yi doğrudan sınayanları (sözcük, ayrıştırıcı, tip
  denetimi, kaçış, bölge, IR, sabit süre, lineer, SIMD, …); (2) "C ne diyorsa o" karşılaştırmaları (`checker_diff`, `codegen_diff`,
  `codegen_genis`, `modul_codegen`, `yapi_diff`, `ct_bariyer`, `bolge_operand`, `baremetal_diff` …).
- `test/gomulu_korpus/` C testlerine gömülü kaynakların bir kısmını `.kem` olarak zaten çıkarır (`tools/derleme/`); tekrar etme, ölç.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/`, `test/*_harness.sh` (mevcutlar), `test/test_*.c`, `test/check_korpus`,
`test/cg_korpus`, `test/moduller`, `test/gomulu_korpus`, `test/lsp_korpus`, `tools/derleme/`, `tools/lsp/`, `tools/tohum/`,
`tests/derleyici/`, `drivers/**`, `test/ornekler/**`, `tests/qemu/**`, `belgeler/kitap/**`, `belgeler/dil/**`,
`belgeler/KEMGU_1.0_Hedefi.md`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. Derleyici kusurunu DÜZELTME: **C82-xxx** (en küçük örnek +
iki derleyicinin çıktısı + hangisi yanlış, neden).

**KAPSAM:** `test/c_mirasi/**`, `test/altin/**`, `tools/altin/**`, `tests/altin/**`, `tests/drivers/mk/82-*`, `docs/**`,
`otomasyon/chatgpt/**`, `Makefile` (yalnız `include` satırı), `test/kapi_haritasi.d/82-*`, `test/olcum/kapi_disarida.tsv`,
`tools/kosucu/bellek.tsv`, üretilen haritalar.
**Bu KAPSAM satırı `AGENTS.md` "İzin verilen alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı; Dalga 31-81 aynı düzenle yürüdü).
PR kapsam denetimini bu satıra göre yap ve draft PR'ı aç.** Kapsam DIŞI: fiziksel makine, G6, root/sudo, dış ağ, indirme.

## Çalışma biçimi
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi (derleyici kaynağını değil, `build/` altındaki çıktıyı ya da tabloyu bozup
  kapının yakaladığını göstermek; uygulandığını SAY) + ayrı commit + `docs/drivers/codex82_ilerleme.md` notu.
- **Bölümler arası SEÇİCİ doğrulama:** `make test_secili TABAN=<bir önceki bölümün son commit'i>` + bölümün kendi kapıları.
  Eşlenmeyen dosyayı `test/kapi_haritasi.d/82-*.tsv`'ye ekle; tam takım KOŞMA.
- **TAM TAKIM YALNIZ BİR KEZ:** teslimden önce, `git merge origin/main` sonrasında. Takımdan önce `build/*.??????`,
  `build/kemgu-py.*`, `build/surec.*`, `build/nic.*`, `build/nic_gunluk.*` ve `__pycache__` temizlenir.
- **Yeni kapı KÖK `test_tumu`'ya bağlanmalı** (`tests/drivers/mk/82-*.mk` + kök `Makefile`'da `include`). Doğrula:
  `make calistir_kapi_kayit`. Yeni kapıların toplamı ≤ 3 dk (Linux), Windows'ta ≤ 2 dk. Windows: `$(EXE)`, UTF-8, CRLF, `abort` çıkışı
  127 (POSIX'te 134), `/dev/fd` ve sinyal kodu varsayımı YOK.
- Python standart kitaplığı; yeni bağımlılık YOK.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga82`. Dal adını değiştirme, yeni dal açma, rebase,
  auto-merge, ready YOK.

## A. Envanter: ne kaybolur
1. **`docs/drivers/codex82_c_testleri.tsv`:** `src/`yi bağlayan her `test/test_*.c` dosyasındaki HER sınama için bir satır: dosya, satır,
   ad, sınadığı davranış (kısa), türü (`denetim` · `çalışma` · `IR` · `iç yapı`), bugünkü KEMGU düzeyi karşılığı (korpus dosyası/kapı) ya
   da `YOK`. Liste araçla üretilir; karşılık yalnız ÖLÇÜLEREK yazılır (aynı şekil KEMGU derleyicisinde sınanıyor mu).
2. Çalışma zamanı ve sürücü birim testleri (`src/` bağlamayanlar) C emekliliğinden ETKİLENMEZ: ayrı işaretle.

## B. Karşılığı olmayanları `.kem`e taşıma
3. **`test/c_mirasi/`:** karşılığı `YOK` olan her `denetim`/`çalışma` davranışı için küçük `.kem` program ve yanında beklenti (tanı kodu +
   satır:sütun ya da çıkış kodu + stdout). Birden çok sınamayı tek programa sıkıştırma; adından ne sınadığı anlaşılsın.
4. `IR` sınamaları: metin eşitliği yerine YAPI beklentisi (ör. "bu işlevde `volatile` yük sayısı 2", "sınır denetimi var", "bariyer
   sayısı"). Beklenti KEMGU derleyicisinin çıktısına karşı ölçülür ve C'de de doğru olmalıdır (bugün ikisi de elimizde).
5. `iç yapı` sınamaları (arena, sembol tablosu iç işlevi …) KEMGU'da anlamsızsa gerekçeyle "taşınmaz" yaz; gerekçe satır başına.
6. Kapı `calistir_c_mirasi`: `--derleyici` parametreli; bugün iki derleyiciyle, C gidince biriyle koşar.

## C. Altın sonuçlar: "C ne diyorsa o"nun yerine
7. **`tools/altin/sonuc.py`:** `test/cg_korpus`, `test/moduller`, `codegen_genis`in program listesi için {dosya, kaynak karması, çıkış
   kodu, stdout karması + ilk satırlar} ve `test/check_korpus` + `test/gomulu_korpus` için {dosya, kaynak karması, tanı listesi}
   tablosu. Üretim iki derleyici AYNI sonucu verdiğinde yazar; ayrışan satır yazılmaz, C82-xxx olur ya da mevcut açık listeyle eşlenir.
8. **`test/altin/sonuc.tsv`** + kapı `calistir_altin_sonuc`: yalnız KEMGU derleyicisini tabloya karşı sınar. Kaynağı değişen dosya
   "tazele" der (sessiz geçmez), silinen/eklenen dosya kırmızı. Yenileme komutu farkı satır satır gösterir ve elle onay bayrağı ister.
9. **Yapı altınları:** `yapi_diff`, `ct_bariyer`, `bolge_operand`, `baremetal_diff`in bugün C'den aldığı SAYILARI (betikleri okuyarak) KEMGU
   derleyicisinden ölçülen ve bugün C ile eşit olan bir tabloya bağla. Kapı aynı tabloda. Betikleri DEĞİŞTİRME; nasıl
   bağlanacaklarını `codex82_bulgular.md`'de Claude'a yaz.

## D. Teslim
10. `docs/drivers/codex82_gecis.md`: C kaldırılınca silinecek/kalacak her kapının listesi, her silinenin yerini neyin tuttuğu, yeri
    dolmayanlar (varsa) ve kaybın büyüklüğü.
11. `git merge origin/main` → `## Son tam takım`; `codex82_ilerleme.md`, `codex82_bulgular.md` (C82-xxx önem sırasıyla; "1.0 sonrası";
    önerilen LOOP metni); draft PR.

## Ek havuz (yalnız 1–11 bittiyse)
1. `KEMGU_TEK=1` kipinde koşan kapıların süre tablosu: iki derleyiciyle koşan QEMU kâhinlerinden hangileri C'siz yarı sürede biter
   (yalnız ölçüm ve öneri, betik değişikliği yok).
2. Altın tabloların boyutunu küçültme (aynı içerikli satırlar, sıkıştırma YOK, git farkı okunur kalmalı).
