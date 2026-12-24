# CODEX GÖREVİ 85 — 1.0 belgeleri: komutları gerçekten koşan kurulum, kullanıcı ve program yazma kılavuzları

**1.0 ölçütü: H8** (`belgeler/KEMGU_1.0_Hedefi.md`, D-984); F bölümü H6. Ölçüte bağlanamayan fikir `codex85_bulgular.md`'de
"1.0 sonrası" başlığına yazılır, UYGULANMAZ.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler: "Test sayılarını belgeye gömme",
"rc=0 bir iddiadır", "Atlama SERT HATA olmalı".

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 75 dakikada ilerlemezse `codex85_bulgular.md`'ye kısa not yazıp geç.

**DALGA TABANI:** `codex/dalga84`ün son hâli (main'e girmek üzere). Claude aynı makinede derleyici üzerinde çalışır; tam takımlar kilitle
sıraya girer (`~/kemgu-bin/make` kilidi KENDİSİ alır, dışına ikinci `flock` SARMA). Teslimden önce `git merge origin/main`; rebase YOK.

**Bağlam (başlamadan ÖLÇEREK doğrula):**
- C derleyicisi depodan çıktı (D-1018); tek derleyici `selfhost/codegen.kem`, kurulum depodaki tohumdan (`tohum/`). `README.md` kurulumu
  hâlâ büyük ölçüde Windows/MSYS2 ve eski düzene göre anlatıyor.
- Dalga 77 `calistir_kurulum`/`calistir_kurulum_qemu` kapılarını kurdu (`tests/drivers/mk/77-belge.mk`): bunları genişlet, ikincisini kurma.
- `belgeler/KEMGU_OS_Kullanici_Kilavuzu.md` ~4000 satır: dalga dalga eklenmiş; okur sırası yok, eskimiş satır olabilir.
- `belgeler/dil/**` H2 işidir ve Claude'undur; buraya yalnız BAĞLANTI ver.

**DOKUNMA:** `selfhost/`, `tohum/`, `stdlib/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`,
`test/check_korpus`, `test/cg_korpus`, `test/moduller`, `test/gomulu_korpus`, `test/altin`, `test/c_mirasi`, `test/lsp_korpus`,
`tools/altin/`, `tools/derleme/`, `tools/lsp/`, `tools/tohum/`, `tools/belge/`, `tests/derleyici/`, `belgeler/dil/**`,
`belgeler/KEMGU_1.0_Hedefi.md`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. Derleyici kusurunu DÜZELTME: **C85-xxx** (en küçük örnek,
beklenen, gelen).

**KAPSAM:** `README.md`, `CONTRIBUTING.md`, `BADGES.md`, `BARE_METAL_DESTEK.md`, `NOTES_TRACK_B.md`, `PROGRESS.md`, `KIRMIZI_QUEUE.md`,
`belgeler/*.md` (yukarıdaki istisna dışında), `docs/**`, `tests/**`, `test/*_harness.sh`, `Makefile`, `tools/kapi/**`, `tools/kosucu/**`,
`tools/g6/**`, `test/kapi_haritasi.d/**`, `test/olcum/**`, `drivers/**`, `test/ornekler/**`, `test/kullanici/**`, `otomasyon/chatgpt/**`,
üretilen haritalar.
**Bu KAPSAM satırı `AGENTS.md` "İzin verilen alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı; Dalga 31-84 aynı düzenle yürüdü).
PR kapsam denetimini bu satıra göre yap ve draft PR'ı aç.** Kapsam DIŞI: fiziksel makine, G6, root/sudo, dış ağ, indirme.

## Çalışma biçimi
- Bölümler sırayla; her bölüm ayrı commit'ler + `docs/drivers/codex85_ilerleme.md` notu.
- Bölümler arası SEÇİCİ doğrulama: `make test_secili TABAN=<önceki bölümün son commit'i>` + bölümün kendi kapıları; tam takım KOŞMA.
- **TAM TAKIM YALNIZ BİR KEZ:** teslimden önce, `git merge origin/main` sonrasında.
- Yeni kapı KÖK `test_tumu`'ya bağlanır; `make calistir_kapi_kayit` doğrular. Windows: `$(EXE)`, UTF-8, CRLF.
- Python standart kitaplığı; yeni bağımlılık YOK.
- Dil: Türkçe, kısa cümle, okurun yapacağı iş önce. Ölçüm sayısı, dalga numarası ve D-numarası kullanıcı belgesinde YOK.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga85`. Dal adını değiştirme, yeni dal açma, rebase,
  auto-merge, ready YOK.

## A. Kurulum (Linux ARM64, Linux x86_64, Windows)
1. `README.md`: ne olduğu, 5 dakikada ilk program, sonra bağlantılar. Kurulum ayrıntısı tek yerde: `belgeler/KEMGU_Kurulum.md`.
2. Kılavuzdaki komut blokları makinece ayrıştırılır (blok başında işaret) ve temiz bir `git clone --local` içinde, yalnız kılavuzda
   yazan paketlerin araçları `PATH`te olacak şekilde koşulur. Yanlış yazılmış bir komut kapıyı kırmızıya düşürmeli (sabotaj).
   Paket KURMA komutları koşulmaz; adları, `PATH`te gerçekten kullanılan araçlarla karşılaştırılır.

## B. KEMGU-OS kullanıcı kılavuzu
3. Yeniden düzenle: açılış → kabuk → dosyalar → ağ → masaüstü → uygulamalar → güncelleme → sorun giderme → başvuru. Kabuğun `yardım`
   çıktısındaki her komut ve masaüstündeki her uygulama tam bir kez anlatılır; belgede olup üründe olmayan (ya da tersi) KIRMIZI.
4. Kılavuzdaki her örnek kabuk oturumu QEMU'da tuşlanır ve belgedeki çıktı gerçek çıktıyla karşılaştırılır (değişken alanlar için açık
   işaret; genel joker YOK). Oturumları az açılışta topla: takımdaki süre ≤ 3 dk.

## C. Program yazma
5. `KEMGU_OS_Program_Yazma.md`: ilk konsol programı, dosya okuma, ağ istemcisi, pencereli program. Her örnek depoda gerçek kaynak
   (`test/kullanici/`), belge metni ondan üretilir; derlenir ve QEMU'da koşar.

## D. Eski belgeler
6. `docs/drivers/codex85_belgeler.tsv`: kök dizindeki ve `belgeler/`deki her .md: kime hitap eder, güncel mi (hangi ölçümle), karar
   (kalsın / birleştir / `belgeler/arsiv/`). Var olmayan dosya, hedef ya da komuta başvuran satırlar kapıyla yakalanır. Arşive giden
   dosyanın başına tek satır neden + güncel karşılığı.
7. Belgeden belgeye ve belgeden kaynağa bağlantı denetimi (çapa dâhil) kapıya bağlanır.

## E. Sürüm notları
8. `belgeler/Surum_Notlari_1.0.md` taslağı: ne var, ne yok (bilinen sınırlar), nasıl denenir. "Yok" bölümü 1.0 hedef belgesinin "1.0
   sonrası" listesiyle ve ürünün gerçek hâliyle çelişmemeli. Ölçülmemiş iddia yazma.

## F. H6: gerçek ekran kâhinine hazırlık (QEMU)
9. `tools/g6/masaustu_denetle.py` ve `kabul.py`nin QEMU'da G6'ya en yakın düzenle (q35, KVM varsa KVM, seri + GOP, 1920x1080) koşumu:
   altı uygulamanın aç/taşı/kapat turu ve bölge karmaları. G6'da Claude aynı komutu koşacak: komut satırını ve beklenen çıktıyı
   `belgeler/G6_Mini_Donanim.md`ye yaz.

## G. Teslim
10. `git merge origin/main` → `## Son tam takım`; `codex85_ilerleme.md`, `codex85_bulgular.md` (C85-xxx önem sırasıyla; "1.0 sonrası";
    önerilen LOOP metni); draft PR.

## Ek havuz (yalnız 1–10 bittiyse)
1. Kabuk hata iletilerinin tutarlılığı: aynı durum her komutta aynı iletiyi vermeli; kılavuzda tek tablo.
2. Masaüstünde yerleşik yardım: kılavuzun kısa hâli imaja dosya olarak girer ve metin düzenleyicide açılır.
