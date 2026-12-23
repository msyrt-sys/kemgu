# CODEX GÖREVİ 84 — Takım dışındaki 132 sürücü kapısı + yük altında kararlı süre sınırları + 8 saatlik masaüstü oturumu

**1.0 ölçütü: H5 (bölüm A–C) ve H6 (bölüm D)** (`belgeler/KEMGU_1.0_Hedefi.md`, D-984). Ölçüte bağlanamayan fikir
`codex84_bulgular.md`'de "1.0 sonrası" başlığına yazılır, UYGULANMAZ.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler: "Var olan ama `test_tumu`'dan
çağrılmayan kapı, olmayan kapıdan tehlikelidir", "Atlama SERT HATA olmalı", "Muafiyet gerekçesi de bir iddiadır".

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 75 dakikada ilerlemezse `codex84_bulgular.md`'ye kısa not yazıp geç.

**DALGA TABANI:** `codex/dalga83`ün son hâli (main'e girmek üzere; bu dalganın geçmişinde). Claude aynı makinede derleyici üzerinde
çalışır; tam takımlar kilitle sıraya girer (`~/kemgu-bin/make` kilidi KENDİSİ alır, dışına ikinci `flock` SARMA). Teslimden önce
`git merge origin/main`; rebase YOK.

**Bağlam (başlamadan ÖLÇEREK doğrula):**
- LOOP G75: yalnız `tests/drivers/mk/`te tarifi olan ~132 `calistir_*` kapısı `test_tumu`'dan koşmuyor; `test/olcum/kapi_disarida.tsv`de
  dalga başına gerekçeleri var, ama yeşil olup olmadıkları ölçülmedi. `calistir_` ile başlamayan `dalgaNN-*` hedefleri kayıt
  denetiminin dışında.
- LOOP G76/G50/G56: bazı kapılar konak yükünde (yük 45-60, 20 çekirdek) sahte kırmızı veriyor. 23.12 takımında ölçülenler:
  `calistir_bm_x86_smp_bellek` (150 sn sınırı; boş x86 makinede geçti), `calistir_x86_masaustu_pxe` (`masa_gecis.py:15`),
  `calistir_x86_masaustu_temel` (`masa_temel.py:20`, metin henüz çizilmeden okunmuş olabilir), `calistir_kem_os_arm_ag` (`panik37-llvm`).
- Dalga 83 yinelenen derleyici turlarını kaldırdı; A'da açılan kapıların süresi oradan kazanılan payı YEMEMELİ (aşağıdaki sınır).

**DOKUNMA:** `selfhost/`, `tohum/`, `stdlib/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`,
`test/check_korpus`, `test/cg_korpus`, `test/moduller`, `test/gomulu_korpus`, `test/altin`, `test/c_mirasi`, `test/lsp_korpus`,
`tools/altin/`, `tools/derleme/`, `tools/lsp/`, `tools/tohum/`, `tools/belge/`, `tests/derleyici/`, `belgeler/dil/**`,
`belgeler/KEMGU_1.0_Hedefi.md`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. Derleyici kusurunu DÜZELTME: **C84-xxx** (en küçük örnek,
beklenen, gelen).

**KAPSAM:** `test/*_harness.sh`, `test/*.sh`, `tests/**`, `Makefile`, `tools/kapi/**`, `tools/kosucu/**`, `test/kapi_haritasi.d/**`,
`test/olcum/**`, `drivers/**`, `runtime/mimari/**`, `test/ornekler/**`, `test/kullanici/**`, `belgeler/KEMGU_OS_*.md`, `docs/**`,
`otomasyon/chatgpt/**`, üretilen haritalar.
**Bu KAPSAM satırı `AGENTS.md` "İzin verilen alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı; Dalga 31-83 aynı düzenle yürüdü).
PR kapsam denetimini bu satıra göre yap ve draft PR'ı aç.** Kapsam DIŞI: fiziksel makine, G6, root/sudo, dış ağ, indirme.

## Çalışma biçimi
- Bölümler sırayla; her bölüm ayrı commit'ler + `docs/drivers/codex84_ilerleme.md` notu.
- Bölümler arası SEÇİCİ doğrulama: `make test_secili TABAN=<önceki bölümün son commit'i>` + bölümün kendi kapıları; tam takım KOŞMA.
- **TAM TAKIM YALNIZ BİR KEZ:** teslimden önce, `git merge origin/main` sonrasında. Artıkları önce temizle (`build/*.??????`,
  `build/kemgu-py.*`, `build/surec.*`, `build/nic.*`, `build/nic_gunluk.*`, `__pycache__`).
- Yeni kapı KÖK `test_tumu`'ya bağlanır; `make calistir_kapi_kayit` doğrular. Windows: `$(EXE)`, UTF-8, CRLF, `abort` çıkışı 127.
- Python standart kitaplığı; yeni bağımlılık YOK.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga84`. Dal adını değiştirme, yeni dal açma, rebase,
  auto-merge, ready YOK.

## A. Takım dışındaki kapıların gerçek durumu
1. `docs/drivers/codex84_disarida.tsv`: 132 kapının (ve kayıt denetimi dışındaki `dalgaNN-*` hedeflerin) her biri: hedef, tek başına
   sonuç (yeşil/kırmızı/ölçülemez), süre, ölçtüğü şey, kök takımda aynı şeyi ölçen kapı (varsa adı + neden aynı olduğu).
2. Kırmızı olanı ayır: test bayat (düzelt) · ürün kusuru (düzelt, sürücü kapsamındaysa) · derleyici kusuru (C84-xxx).

## B. Takıma alma
3. Yeşil ve karşılığı olmayan kapıları şemsiye hedeflerle `test_tumu`'ya bağla, `kapi_disarida.tsv` satırını SİL. Karşılığı gerçekten olan
   (aynı girdi, aynı kâhin) kapıyı SİL ya da birleştir; "belki lazım olur" diye bırakma. Sonunda `kapi_disarida.tsv`de kalan her satırın
   gerekçesi ölçülmüş olmalı.
4. Süre sınırı: takıma eklenen toplam CPU süresi ≤ dalga 83'ün kazandığının yarısı. Aşıyorsa tek açılışta birden çok ölçüm yap; ölçüm düşürme.
5. `dalgaNN-*` hedeflerini kayıt denetimine al (sabotaj: bağlanmamış yeni hedef kırmızı vermeli).

## C. Yük altında kararlılık (sınırı büyütmek ÇÖZÜM DEĞİLDİR)
6. Bağlamdaki dört kapı + G50/G56/G76: yapay CPU yüküyle (`tests/drivers/dalga23_yuk.py` düzeni) yeniden üret, kök nedeni bul.
   Tercih sırası: konaktaki duvar saati yerine konuğun kendi ilerlemesini (tik/sayaç/olay satırı) bekle → ekranın KARARLI olduğunu
   bekle (çerçeve sayacı) → sınırı ölçülmüş konak hızıyla ölçekle. Üründe gerçek zaman sınırı varsa (USB 999 ms, S5 250 ms) donanım
   gereği mi, keyfî mi: belgele; keyfîyse düzelt.
7. Kanıt: her kapı yük altında 10/10, yüksüz 3/3; ve kâhin hâlâ gerçek kusuru yakalıyor (kapı başına bir mutasyon).

## D. H6: uzun masaüstü oturumu (QEMU)
8. Betikli fare/klavye girdisiyle masaüstü oturumu: altı uygulamayı aç-kullan-kapat döngüsü; ölçülenler: çekirdek/kullanıcı heap üst
   sınırı, boş çerçeve sayısı, açık dosya, ekran karması, panik/yasak satır. Takımdaki kısa hâl ≤ 3 dk; `SURE_DK` ile uzayan hâl.
9. Uzun hâli bir kez EN AZ 60 dakika koş (başka işle paralel olabilir) ve eğriyi `docs/drivers/codex84_uzun_oturum.md`ye yaz. Büyüyen bir
   sayaç bulursan kök nedeni ve düzeltmesi bu dalganın işidir. (8 saatlik koşumu G6'da Claude yapar.)

## E. Teslim
10. `git merge origin/main` → `## Son tam takım`; `codex84_ilerleme.md`, `codex84_bulgular.md` (C84-xxx önem sırasıyla; "1.0 sonrası";
    önerilen LOOP metni); draft PR.

## Ek havuz (yalnız 1–10 bittiyse)
1. En uzun on kapıda sürenin nereye gittiğini ölç (derleme/imaj/açılış/bekleme) ve bekleme payı en büyük üçünü kısalt; ölçüm azalmaz.
2. Ortak ESP/disk imajlarını tek make ürününe bağla (içerik karması aynı kalmalı).
