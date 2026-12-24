# CODEX GÖREVİ 89 — Masaüstünün 1.0 kabulü: uygulama başına piksel kâhini, 8 saatlik oturum, klavyeyle tam kullanım

**1.0 ölçütü: A H6 · B H6 · C H6 · D H6 ve H5** (`belgeler/KEMGU_1.0_Hedefi.md`, D-984). Ölçüte bağlanamayan fikir
`codex89_bulgular.md`'de "1.0 sonrası" başlığına yazılır, UYGULANMAZ.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 75 dakikada ilerlemezse `codex89_bulgular.md`'ye kısa not yazıp geç.

**DALGA TABANI:** `codex/dalga86` (parametre imzaları ve ortak piksel denetimi hazır). Claude aynı makinede derleyici üzerinde çalışır. Teslimden önce `git merge origin/main`; rebase YOK.

**DOKUNMA:** `selfhost/`, `tohum/`, `stdlib/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`,
`test/check_korpus`, `test/cg_korpus`, `test/moduller`, `test/gomulu_korpus`, `test/altin`, `test/c_mirasi`, `test/lsp_korpus`,
`tools/altin/`, `tools/derleme/`, `tools/lsp/`, `tools/tohum/`, `tools/belge/`, `tests/derleyici/`, `belgeler/dil/**`,
`belgeler/KEMGU_1.0_Hedefi.md`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. Derleyici kusurunu DÜZELTME: **C89-xxx** (en küçük örnek,
beklenen, gelen).

**KAPSAM:** `drivers/**`, `runtime/**` (yukarıdaki istisnalar dışında), `boot/**`, `test/ornekler/**`, `test/kullanici/**`, `tests/**`,
`test/*_harness.sh`, `Makefile`, `tools/kapi/**`, `tools/kosucu/**`, `tools/yuk/**`, `test/kapi_haritasi.d/**`, `test/olcum/**`,
`docs/drivers/**`, `belgeler/KEMGU_OS_*.md`, `otomasyon/chatgpt/**`, üretilen haritalar.
**Bu KAPSAM satırı `AGENTS.md` "İzin verilen alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı; Dalga 31-87 aynı düzenle yürüdü).
PR kapsam denetimini bu satıra göre yap ve draft PR'ı aç.** Kapsam DIŞI: fiziksel makine, G6, root/sudo, dış ağ, indirme.

## Çalışma biçimi
- Bölümler sırayla; her bölüm ayrı commit'ler + `docs/drivers/codex89_ilerleme.md` notu.
- Bölümler arası SEÇİCİ doğrulama: `make test_secili TABAN=<önceki bölümün son commit'i>` + bölümün kendi kapıları; tam takım KOŞMA.
- **TAM TAKIM YALNIZ BİR KEZ:** teslimden önce, `git merge origin/main` sonrasında.
- Yeni kapı KÖK `test_tumu`'ya bağlanır; `make calistir_kapi_kayit` doğrular. Windows: `$(EXE)`, UTF-8, CRLF.
- Python standart kitaplığı; yeni bağımlılık YOK.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga89`. Dal adını değiştirme, yeni dal açma, rebase,
  auto-merge, ready YOK.

## A. Uygulama başına kabul tablosu (H6)
1.0 uygulama seti: terminal, dosya yöneticisi, metin düzenleyici, resim görüntüleyici, ayarlar, sistem izleyici.
1. Bugünkü durumu ÖLÇ: her uygulama × (aç, asıl iş, kaydet/uygula, hata yolu, kapat) için hangi kapı hangi kâhinle sınıyor? Tablo
   `docs/drivers/codex89_kabul.md`. Boş hücre = iş.
2. Boş hücreleri doldur: ortak piksel denetimiyle (dalga 86 A), ARM64 ve x86'da aynı senaryo dosyasından. Kâhin beklenen görüntüyü kendi
   kurallarıyla üretir; "ekran değişti" bir kâhin DEĞİLDİR.
3. Çözünürlükler: 1024×768, 1920×1080, 2560×1440 (GOP kip değişimi dâhil). Taşan, kesilen metin ve üst üste binen denetim kâhinle yakalanır.
4. Türkçe: başlık, menü, dosya adı ve düzenleyicide `ğüşıöçİ` yazma, silme, imleç ilerletme, arama; iki baytlı harf ortadan bölünmez.

## B. Klavyeyle ve fareyle tam kullanım (H6)
5. Fare olmadan: her uygulama açılır, her denetime sekmeyle ulaşılır, odak görünürdür, pencere değiştirme/taşıma/boyutlandırma/kapama kısayolları
   çalışır. Fareyle: aynı işler. İki yol aynı son duruma gelir (durum karması).
6. Fare ve klavye birlikte hızlı gelirse (500 olay/sn, 60 sn) olay kaybı sayılır ve sıfırdır; kuyruk taşarsa taşma görünür biçimde sayılır.
7. Pencere yöneticisi düşmanca sırayla: 32 pencere, üst üste açma/kapama, sürüklerken kapatma, odaktaki pencerenin çökmesi. Tohumlu rastgele
   2.000 adım; değişmezler (z sırası tekil, odak görünür pencerede, çerçeve bellek sayacı) her adımda denetlenir. Kısa sürüm kök takımda.

## C. 8 saatlik oturum aracı (H6)
8. Betikli fare/klavye turu (dalga 87'nin 24 saat aracının kayıt biçimini ve karar kuralını KULLAN; `origin/codex/dalga87`den oku, ikinci çatı
   kurma). Her turda altı uygulama açılır, iş yapılır, kapanır; tur başına yığın, çerçeve, tanıtıcı ve kare süresi kaydedilir.
9. QEMU'da 1 saatlik gerçek koşu; sızıntı bulunursa kaynağı ayıklanıp düzeltilir, bulgu tablosu yazılır. G6 için komut satırı ve beklenen seri
   çıktı hazır olur (fiziksel koşu Claude ve kullanıcınındır).

## D. Akıcılık (H6, H5)
10. Kare süresi: pencere sürükleme, metin kaydırma, büyük klasör açma, 4 MB metin dosyası açma; p50/p95/en kötü. Önce ölç, sonra en pahalı üç
    yolu düzelt (yalnız değişen bölgeyi çizme, satır önbelleği gibi). Kazancı olmayan değişikliği geri al ve sayıyla yaz.
11. Boşta masaüstü işlemciyi uyutur: 60 sn boşta vCPU kullanımı ölçülür, zamanlayıcı dışında uyanma yoktur.

## E. Teslim
12. `git merge origin/main`, varsa `origin/codex/dalga85`, `87` → `codex89_ilerleme.md`, `codex89_bulgular.md`; draft PR.

## Ek havuz (yalnız 1–12 bittiyse)
1. Dosya yöneticisinde kopyalama ortasında iptal, dolu disk, salt okunur bölüm: yarım dosya kalmaz, ileti anlaşılırdır.
2. Ayarların bozuk ya da eksik dosyayla açılışı: varsayılana döner, bozuk dosyayı yedekler, kullanıcıya bir kez bildirir.
