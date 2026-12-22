# CODEX GÖREVİ 79 — H1: C derleyicisi emekli olmadan önce kara kutu kâhinleri (LSP, gerçek zaman, CLI, altın dosya, tohum)

**1.0 ölçütü: H1** (`belgeler/KEMGU_1.0_Hedefi.md`, D-984; madde a, b, c, e). Ölçüte bağlanamayan fikir `codex79_bulgular.md`'de
"1.0 sonrası" başlığına yazılır, UYGULANMAZ.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler: "rc=0 bir İDDİADIR", "Beklenmedik
sonuç önce ARACI şüpheli kılar", "Parite kapısı iki tarafı EŞİT bozan değişikliğe kördür".

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 75 dakikada ilerlemezse `codex79_bulgular.md`'ye kısa not yazıp geç.

**DALGA TABANI:** `cc6233b2` (origin/main). **Dalga 77 AYNI ANDA ayrı bir oturumda koşuyor; 76 ve 78 entegrasyon sırasında.** Tam
takımlar Spark'ta kilitle sıraya girer (bekleme normaldir; `~/kemgu-bin/make` kilidi KENDİSİ alır, dışına ikinci `flock` SARMA).
Makinede başka işler de koşuyor: süre ölçen kapılar yük altında kırmızı verebilir; eşiği DEĞİŞTİRME, tek başına yeniden koş ve yaz.
Teslimden önce `git merge origin/main`; rebase YOK.

**Bağlam (başlamadan ÖLÇEREK doğrula):**
- Depoda iki derleyici var: `build/kemgu` (C, `src/`) ve `build/codegen` (KEMGU ile yazılmış, `selfhost/codegen.kem`). 1.0'da C
  derleyicisi emekli olacak. Bugün C çoğu kapının KÂHİNİDİR; gidince onun davranışını koruyan bir şey kalmalı.
- KEMGU derleyicisinde henüz olmayanlar: `--lsp` (C: `src/lsp.c`, `src/json.c`), en kötü çalışma süresi denetimi (`src/wcet.c`, RT
  tanıları), `--no-verify`. Claude bunları derleyiciye yazacak; **bu dalga onların KÂHİNİNİ yazar**: derleyiciyi dışarıdan, komut
  satırı ve standart akışlarla sınayan, HANGİ derleyiciye karşı koşacağı parametre olan sınamalar.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/kdl_runtime*.c`, `test/*_harness.sh` (mevcutlar), `test/check_korpus`,
`test/cg_korpus`, `test/moduller`, `test/gomulu_korpus`, `tools/derleme/`, `belgeler/kitap/**`, `belgeler/KURULUM.md`,
`belgeler/SURUM_NOTLARI_1.0.md`, `tools/belge/**`, `tools/g6/**`, `belgeler/KEMGU_1.0_Hedefi.md`, `LOOP.md`, `DECISIONS_LOG.md`,
`CLAUDE.md`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`. Derleyici kusuru bulursan DÜZELTME: `codex79_bulgular.md`'ye
**C79-xxx** (en küçük tekrar üretimi + C çıktısı + KEMGU derleyicisi çıktısı).

**KAPSAM:** `test/lsp_korpus/**`, `test/rt_korpus/**`, `test/cli_korpus/**`, `test/altin/**`, `tohum/**`, `tools/lsp/**`,
`tools/altin/**`, `tools/tohum/**`, `tests/drivers/mk/79-*`, `tests/derleyici/**`, `docs/**`, `otomasyon/chatgpt/**`, `Makefile`
(yalnız `include` satırı), `test/kapi_haritasi.d/79-*`, `test/olcum/kapi_disarida.tsv`, `tools/kosucu/bellek.tsv`, üretilen haritalar.
**Bu KAPSAM satırı `AGENTS.md` "İzin verilen alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı; Dalga 31-78 aynı düzenle yürüdü).
PR kapsam denetimini bu satıra göre yap ve draft PR'ı aç.** Kapsam DIŞI: fiziksel makine, G6/AMT/PXE sunucusu/`10.57.0.0/24`,
root/sudo, dış ağ, gerçek aygıtlar, kullanıcının `~/.ssh`'i, indirme.

## Çalışma biçimi
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi (kâhinin yakalaması gereken bir hata; derleyici kaynağını değiştirmek
  yerine ÇIKTIYI bozan bir ara betik ya da `build/` altındaki geçici kopya kullan) + ayrı commit + `docs/drivers/codex79_ilerleme.md`
  notu. Mutasyonun gerçekten uygulandığını `grep -c` ile say. POZİTİF şekil de olsun.
- **Bölümler arası SEÇİCİ doğrulama:** `make test_secili TABAN=<bir önceki bölümün son commit'i>` + bölümün kendi kapıları.
  Seçici "eşlenmeyen dosya" yüzünden `test_tumu` seçerse tam takım KOŞMA; dosyayı `test/kapi_haritasi.d/79-*.tsv`'ye ekle.
- **TAM TAKIM YALNIZ BİR KEZ:** teslimden önce, `git merge origin/main` sonrasında. Kırmızıdan sonra kapıları tek başına düzelt.
  Takımdan önce `build/*.??????`, `build/kemgu-py.*`, `build/surec.*`, `build/nic.*`, `build/nic_gunluk.*` ve `__pycache__` temizlenir.
- **Yeni kapı KÖK `test_tumu`'ya bağlanmalı** (`tests/drivers/mk/79-*.mk` + kök `Makefile`'da `include`; örnek 76-masaustu.mk).
  Doğrula: `make calistir_kapi_kayit`. Yeni kapıların toplam süresi ≤ 4 dk. Windows CI'da da koşarlar: `/dev/fd`, `termios`,
  sinyal çıkış kodu, `fork` YOK; ikili akış ve UTF-8 yolları açıkça ele al; koşamayanı BİLDİREREK atla.
- Kâhinler Python standart kitaplığıyla; yeni bağımlılık YOK.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga79`. Dal adını değiştirme, yeni dal açma, rebase,
  auto-merge, ready YOK.

## A. LSP kâhini
1. **Envanter:** `src/lsp.c`'nin karşıladığı her istek/bildirim, alan ve hata kodu; hangi durumda hangi yanıt. LSP 3.17 ile çelişen
   davranışları ayrı listele (C79-xxx); kâhin C'nin BUGÜNKÜ davranışını dondurur, çelişen satırlar işaretlenir.
2. **İstemci `tools/lsp/istemci.py`:** `--derleyici <yol>` ile süreci başlatır, `Content-Length` çerçevesiyle konuşur, zaman aşımı ve
   temiz kapanış uygular. Senaryolar veri dosyasıdır (`test/lsp_korpus/*.json`: gönderilen iletiler + beklenen yanıtlar; değişken
   alanlar için açık joker).
3. **Senaryolar (en az 40):** başlatma/kapanış sırası, açma/değiştirme/kapama, tanılar (Türkçe karakterden sonra konum: UTF-16
   sütun), tamamlama, üzerine gelme, tanıma gitme, belge simgeleri ve C'nin karşıladığı öbürleri; bozuk JSON, eksik/yanlış
   uzunluk, parça parça gelen ileti, art arda gelen iki ileti, bilinmeyen yöntem, kapanıştan sonra istek, 5 000 satırlık belge,
   aynı belgenin 200 ardışık değişikliği (bellek düz).
4. Kapı `calistir_lsp_kahin` (C'ye karşı). `python3 tools/lsp/kos.py --derleyici build/codegen` bugün kırmızıdır; çıktısı senaryo
   başına GEÇTİ/KALDI tablosudur ve sıfırdan farklı döner. Claude bunu ilerleme ölçüsü olarak kullanacak.

## B. Gerçek zaman (WCET) kâhini
5. `belgeler/`daki Realtime belgesi + `src/wcet.c` + `test/test_wcet.c` okunur: her RT tanısı ve maliyet kuralı için
   `test/rt_korpus/` altında ayrı .kem (geçerli + geçersiz; sınırın tam üstünde ve tam altında ikiz; iç içe döngü, özyineleme, dolaylı
   çağrı, mimari farkı `--mimari x86_64` / `arm64`). Beklenen çıktı C'den dondurulur (`beklenen.tsv`: dosya, mimari, kod, satır, sütun).
6. Kapı `calistir_rt_kahin` (C'ye karşı) + `--derleyici` parametresi. Sınır ikizleri mutasyonun kanıtıdır: maliyeti ±1 değiştiren
   bozulma en az bir satırı kırmızı yapmalı (C kopyasını `build/` altında derleyerek göster; `src/` değişmez).

## C. Komut satırı kâhini
7. İki derleyicinin bütün modları kara kutu olarak: `--token --parse --ast --check --checkdump --llvm --arayuz --bagimliliklar
   --birim* --tahliye* --no-verify --mimari --tip-atla --help`, bayraksız çağrı, standart girdiden okuma, bilinmeyen bayrak, eksik
   argüman, olmayan dosya, dizin verilmesi, boş dosya, BOM, CRLF, Türkçe ve boşluklu yol, çok büyük tek satır. Ölçülen: çıkış kodu,
   standart çıktı ve hata akışının AYRI içeriği.
8. `test/cli_korpus/` + kapı `calistir_cli_kahin`: C davranışı dondurulur; KEMGU derleyicisinin bugün farklı olduğu satırlar
   `fark.tsv`'de tek tek ve gerekçeli durur; liste YALNIZ küçülebilir (yeni fark kırmızı, kapanan fark satırı bayatsa kırmızı).

## D. Altın dosya aracı
9. `tools/altin/uret.py` ve `denetle.py`: verilen derleyicinin bir korpus kümesi üzerindeki çıktılarını (`--checkdump`, `--ast`,
   `--llvm`; hedef üçlüsü sabitlenerek) dosya başına özetle tek tabloya yazar; denetleyici başka bir derleyiciyi bu tabloya karşı
   koşar ve ilk ayrışan dosya için okunur fark basar. Tablo biçimi: kaynak özeti + çıktı özeti + çıktı satır sayısı; kaynak değişince
   satırın "bayat" olduğu ayrı bildirilir (yanlış yeşil YOK). Boyut ve süre ölçümü (bütün korpuslar için) bulgulara yazılır.
10. Kapı `calistir_altin_denetim`: küçük, sabit bir örnek kümeyle (≤ 30 dosya, her korpustan) araç sınanır. Mutasyonlar: tek bayt
    değişen çıktı, eksik dosya, fazladan dosya, bayat kaynak, boş tablo. **Asıl dondurmayı Claude yapacak**; bütün korpusun
    tablosunu commit'leme.

## E. Tohum aracı
11. `tools/tohum/uret.sh`: KEMGU derleyicisinin LLVM IR'ını hedef üçlüsü başına üretir (`codegen.<üçlü>.ll`; bu konakta aarch64-linux,
    ayrıca x86_64-linux ve x86_64-windows-gnu). `tools/tohum/dogrula.sh <tohum> <karma>`: TEMİZ bir geçici ağaçta (yalnız izlenen
    dosyalar) C derleyicisi HİÇ derlenmeden `clang` + tohum + çalışma zamanı → aşama 1 → aşama 2; aşama 1 ve 2'nin IR'ı bayt bayt
    aynı; `src/`'den hiçbir dosyanın okunmadığı kanıtlanır (dosyayı ağaçtan çıkararak). Ölç: süre, tohum boyutu ham/sıkıştırılmış.
12. Kapı `calistir_tohum_prova` (yalnız konak üçlüsü; tohumu `build/` altında üretir, depoya KOYMAZ). Yabancı üçlüler için `opt
    -passes=verify` (varsa) ve bildirilen üçlü satırı. Mutasyon: tohumda tek karakter değişirse karma denetimi, IR'da davranış
    değişirse aşama karşılaştırması kırmızı.
13. **C bağımlılık envanteri:** `Makefile` + `tests/**/*.mk` + betiklerde `build/kemgu`'yu ve `src/*.c` birim testlerini kullanan her
    hedef: `docs/drivers/codex79_c_bagimlilik.tsv` (hedef, kullanım yeri, tür: üretim aracı / fark kâhini / birim testi / yalnız ad,
    önerilen geçiş). Sayılar iki bağımsız yolla (metin taraması ve `make -pn`) karşılaştırılır.

## F. Teslim
14. `git merge origin/main` → `## Son tam takım`; `codex79_ilerleme.md`, `codex79_bulgular.md` (C79-xxx, "1.0 sonrası", önerilen LOOP
    metni, Claude'un LSP/WCET/CLI/altın/tohum için koşacağı komutlar); draft PR.

## Ek havuz (yalnız 1–14 bittiyse)
1. LSP için rastgele ama yeniden üretilebilir ileti karıştırıcı (tohumlu); çökme ve asılma aranır, bulgular C79-xxx.
2. Altın denetimin koşu süresini yarıya indiren paralel yürütme (sonuç sırası sabit).
