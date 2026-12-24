# CODEX GÖREVİ 86 — Değişmezlik imzaları + ARM64 masaüstünün x86 ile eşliği + uzun ömürde bellek + bozuk dosyada düzgün hata

**1.0 ölçütü: A H3 · B H6 · C H4 · D H5** (`belgeler/KEMGU_1.0_Hedefi.md`, D-984). Ölçüte bağlanamayan fikir
`codex86_bulgular.md`'de "1.0 sonrası" başlığına yazılır, UYGULANMAZ.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 75 dakikada ilerlemezse `codex86_bulgular.md`'ye kısa not yazıp geç.

**DALGA TABANI:** `codex/dalga85`in son hâli (main'e girmek üzere). Claude aynı makinede derleyici üzerinde çalışır; tam takımlar kilitle
sıraya girer (`~/kemgu-bin/make` kilidi KENDİSİ alır, dışına ikinci `flock` SARMA). Teslimden önce `git merge origin/main`; rebase YOK.

**DOKUNMA:** `selfhost/`, `tohum/`, `stdlib/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`,
`test/check_korpus`, `test/cg_korpus`, `test/moduller`, `test/gomulu_korpus`, `test/altin`, `test/c_mirasi`, `test/lsp_korpus`,
`tools/altin/`, `tools/derleme/`, `tools/lsp/`, `tools/tohum/`, `tools/belge/`, `tests/derleyici/`, `belgeler/dil/**`,
`belgeler/KEMGU_1.0_Hedefi.md`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. Derleyici kusurunu DÜZELTME: **C86-xxx** (en küçük örnek,
beklenen, gelen).

**KAPSAM:** `drivers/**`, `runtime/**` (yukarıdaki istisnalar dışında), `boot/**`, `test/ornekler/**`, `test/kullanici/**`, `tests/**`,
`test/*_harness.sh`, `Makefile`, `tools/kapi/**`, `tools/kosucu/**`, `tools/yuk/**`, `test/kapi_haritasi.d/**`, `test/olcum/**`,
`docs/drivers/**`, `belgeler/KEMGU_OS_*.md`, `otomasyon/chatgpt/**`, üretilen haritalar.
**Bu KAPSAM satırı `AGENTS.md` "İzin verilen alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı; Dalga 31-85 aynı düzenle yürüdü).
PR kapsam denetimini bu satıra göre yap ve draft PR'ı aç.** Kapsam DIŞI: fiziksel makine, G6, root/sudo, dış ağ, indirme.

## Çalışma biçimi
- Bölümler sırayla; her bölüm ayrı commit'ler + `docs/drivers/codex86_ilerleme.md` notu.
- Bölümler arası SEÇİCİ doğrulama: `make test_secili TABAN=<önceki bölümün son commit'i>` + bölümün kendi kapıları; tam takım KOŞMA.
- **TAM TAKIM YALNIZ BİR KEZ:** teslimden önce, `git merge origin/main` sonrasında.
- Yeni kapı KÖK `test_tumu`'ya bağlanır; `make calistir_kapi_kayit` doğrular. Windows: `$(EXE)`, UTF-8, CRLF.
- Python standart kitaplığı; yeni bağımlılık YOK.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga86`. Dal adını değiştirme, yeni dal açma, rebase,
  auto-merge, ready YOK.

## A. Değişmezlik imzaları (H3) — ÖNCE BU, ayrı commit dizisi
Dilde `p: &T` salt okunurdur; `p.alan = x` ve `p[i] = x` T022 alır. `dizi_ekle(p, x)`, `dizi_yaz(p, i, x)` ve
`dizi_kapasite_ayarla(p, n)` ise bugün `&T` üzerinden de geçiyor. Claude derleyicide bunu kapatacak; önce kaynaklar düzelmeli.
1. `tools/` DIŞINDA küçük bir tarayıcı (`tests/drivers/imza_tara.py`): parametresi `&Dizi<..>` ya da `&Yapı` (`&değişken` DEĞİL) olup o
   parametre ya da alanı üzerinden bu üç yerleşikten birini çağıran her işlev. Kapsam `drivers runtime test/ornekler test/kullanici
   tests test/stdlib`; yerel takma ad (`değişken q = p;`) dâhil. Kapsam dışı dosyadaki bulguları yalnız raporla.
2. İmzayı `&değişken` yap, çağrı yerlerini düzelt (`&değişken x`); zaten yazmayan işlevi değiştirme. Davranış DEĞİŞMEZ: üretilen
   çekirdek ve kullanıcı ELF'lerinin karması önce/sonra aynı olmalı (`&` ile `&değişken` aynı IR'ı üretir); farklı çıkan her imaj
   bulgudur. 74 kullanıcı programının hepsi derlenir.
3. Tarayıcı kök takıma kapı olur: sonuç SIFIR; sabotaj (bir imzayı geri al) KIRMIZI.

## B. ARM64 masaüstü (H6)
4. x86 masaüstü kâhinlerinin (açılış, pencere taşıma, altı uygulama, kilit, arama, çöp kutusu) hangilerinin ARM64 `virt` RAMFB'de eşi
   yok? `docs/drivers/codex86_masaustu_eslik.tsv`: davranış, x86 kapısı, ARM64 kapısı ya da neden.
5. Eksik olanları aynı kâhin koduyla iki mimaride koş (kopya kâhin YAZMA; mimari parametre olsun). Mimariye özgü fark varsa ürün
   kusuru mu, donanım farkı mı ayır; ürün kusurunu düzelt. Takıma eklenen süre ≤ 4 dk.

## C. Uzun ömürde bellek (H4)
6. Masaüstünün ve kabuğun her uygulaması için N ve 4N tur aç/çalış/kapat: çekirdek yığını, sayfa sayısı, açık tanıtıcı. Büyüme
   turla orantılıysa kaynağını bul (hangi işlev, hangi bölge) ve ürün tarafındaysa düzelt; derleyici/runtime tarafındaysa C86-xxx.
7. Kapı: kısa sürüm (≤ 90 sn) kök takımda; uzun sürüm elle koşulur, komutu ve son sonucu belgede.

## D. Bozuk dosyada düzgün hata (H5)
8. `/ev`den açılan her dosya biçimi (resim, ses, metin, arşiv, ayar dosyaları) için: kesik dosya, sıfır bayt, yanlış başlık, aşırı büyük
   boyut alanı. Beklenen: anlaşılır tek satır ileti, sıfırdan farklı çıkış, kabuk/masaüstü ayakta, bellek geri verilmiş. Tablo +
   korpus + kapı. Panik ya da takılma ürün kusurudur; düzelt.

## E. Teslim
9. `git merge origin/main` → `## Son tam takım`; `codex86_ilerleme.md`, `codex86_bulgular.md` (C86-xxx önem sırasıyla; "1.0 sonrası";
   önerilen LOOP metni); draft PR.

## Ek havuz (yalnız 1–9 bittiyse)
1. `calistir_x86_bolum_kesinti` KVM'de TCG'den yavaş (LOOP G73): sebebini ölç.
2. Takımın en uzun beş kapısında bekleme süresi (uyku/yoklama) payı: olay beklemeye çevir, ayırt ediciliği sabotajla göster.
