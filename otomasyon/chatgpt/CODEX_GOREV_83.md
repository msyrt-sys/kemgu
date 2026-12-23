# CODEX GÖREVİ 83 — Tek derleyiciyle iki kat koşan kapıları tekle + H6 masaüstü uygulama kâhinleri

**1.0 ölçütü: H1(d) (bölüm A–B) ve H6 (bölüm C)** (`belgeler/KEMGU_1.0_Hedefi.md`, D-984). Ölçüte bağlanamayan fikir
`codex83_bulgular.md`'de "1.0 sonrası" başlığına yazılır, UYGULANMAZ.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler: "rc=0 bir İDDİADIR", "Beklenmedik
sonuç önce ARACI şüpheli kılar", "Atlama SERT HATA olmalı".

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 75 dakikada ilerlemezse `codex83_bulgular.md`'ye kısa not yazıp geç.

**DALGA TABANI:** `h1/csiz` (PR 524; dalga 82 içindedir, birazdan main'e girer). Bu dalga sırasında başka Codex oturumu YOK, ama
Claude aynı makinede derleyici üzerinde çalışır. Tam takımlar kilitle sıraya girer (bekleme normaldir; `~/kemgu-bin/make` kilidi
KENDİSİ alır, dışına ikinci `flock` SARMA). Süre ölçümü `OLCULEMEDI` olabilir. Teslimden önce `git merge origin/main`; rebase YOK.

**Bağlam (başlamadan ÖLÇEREK doğrula):**
- D-1018 ile C derleyicisi (`src/`) kalktı. `build/kemgu` ile `build/codegen` artık AYNI ikilidir (`cmp`). Buna rağmen ~90 betik/mk
  dosyası "iki derleyici" için iki tur koşuyor (`for d in kemgu codegen`, `("kemgu", "codegen")`, `_c_`/`_self_` ikiz hedefleri).
  `tools/kosucu/sureler.tsv` toplamı ~12.300 sn; bunun yaklaşık yarısı aynı işin tekrarı (LOOP G80).
- Bu tekrar eskiden iki derleyiciyi ölçüyordu; bugün hiçbir şey ölçmüyor. Kaldırmak kapsam KAYBI değildir, ama yanlışlıkla başka bir
  boyutu (senaryo, aygıt, RAM, tur sayısı) düşürmek kayıptır.

**DOKUNMA:** `selfhost/`, `tohum/`, `stdlib/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`,
`test/check_korpus`, `test/cg_korpus`, `test/moduller`, `test/gomulu_korpus`, `test/altin`, `test/c_mirasi`, `test/lsp_korpus`,
`tools/altin/`, `tools/derleme/`, `tools/lsp/`, `tools/tohum/`, `tools/belge/`, `tests/derleyici/`, `belgeler/dil/**`,
`belgeler/KEMGU_1.0_Hedefi.md`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. Derleyici kusurunu DÜZELTME: **C83-xxx** (en küçük örnek,
beklenen, gelen).

**KAPSAM:** `test/*_harness.sh`, `test/*.sh`, `tests/**`, `Makefile`, `tools/kapi/**`, `tools/kosucu/**`, `test/kapi_haritasi.d/**`,
`test/olcum/**`, `test/kapi_butce.tsv`, `drivers/**` ve `test/ornekler/**` ile `test/kullanici/**` (yalnız bölüm C'nin gerektirdiği
masaüstü/uygulama kodu), `belgeler/KEMGU_OS_*.md`, `docs/**`, `otomasyon/chatgpt/**`, üretilen haritalar.
**Bu KAPSAM satırı `AGENTS.md` "İzin verilen alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı; Dalga 31-82 aynı düzenle yürüdü).
PR kapsam denetimini bu satıra göre yap ve draft PR'ı aç.** Kapsam DIŞI: fiziksel makine, G6, root/sudo, dış ağ, indirme.

## Çalışma biçimi
- Bölümler sırayla; her bölüm ayrı commit'ler + `docs/drivers/codex83_ilerleme.md` notu.
- Bölümler arası SEÇİCİ doğrulama: `make test_secili TABAN=<önceki bölümün son commit'i>` + bölümün kendi kapıları; tam takım KOŞMA.
- **TAM TAKIM YALNIZ BİR KEZ:** teslimden önce, `git merge origin/main` sonrasında. Artıkları önce temizle (`build/*.??????`,
  `build/kemgu-py.*`, `build/surec.*`, `build/nic.*`, `build/nic_gunluk.*`, `__pycache__`).
- Yeni kapı KÖK `test_tumu`'ya bağlanır; `make calistir_kapi_kayit` doğrular. Windows: `$(EXE)`, UTF-8, CRLF, `abort` çıkışı 127.
- Python standart kitaplığı; yeni bağımlılık YOK.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga83`. Dal adını değiştirme, yeni dal açma, rebase,
  auto-merge, ready YOK.

## A. Envanter (değiştirmeden önce)
1. `docs/drivers/codex83_tekrar.tsv`: derleyici boyutu taşıyan her kapı için satır: hedef, betik, derleyici boyutunun yeri (döngü ·
   ortam değişkeni · ikiz hedef), öteki boyutlar (senaryo/aygıt/RAM/tur) ve bugünkü kâhin çağrısı sayısı
   (`tools/kapi/kapsam_listesi.py`'yi bütün iki turlu kapılara genişlet). Bu dosya A'nın kanıtı, B'nin ölçütüdür.
2. İki turu gerçekten FARKLI olan yer var mı (farklı bayrak, farklı kaynak, ikinci turda önbellek/kalıcı disk durumu)? Varsa yaz; o
   farkı koruyan biçimde tekle.

## B. Tekleme
3. Derleyici boyutunu kaldır: tek tur, `build/codegen`. `_c`/`_self` ikiz hedefler tek hedef olur (ad sonek almaz). Çağrıyı saran ortam
   değişkenleri (`SUREC_DERLEYICILER`, `NIC_DERLEYICILER`, …) ve artık okunmayan dallar SİLİNİR; "belki lazım olur" bırakma.
4. Önce/sonra ölçütü: öteki boyutların kâhin çağrısı kümesi AYNI kalmalı (derleyici sütunu dışında `diff` boş). Tablolar
   (`kapsam_taban`, `kapsam40`, bütçe, süre, harita) yeniden üretilir; kayıt/kapsam/seçici/bütçe kapıları yeşil.
5. Mutasyon denetimi: en az beş kapıda (süreç, ağ, disk, masaüstü, istisna) kâhin beklentisini boz, kapının kırmızı verdiğini göster.
6. Süre raporu: aynı makinede tek başına ölçülmüş eski/yeni toplam CPU süresi ve en uzun on kapı (`docs/drivers/codex83_sure.md`).
   Ölçemediğin değeri yazma.

## C. H6: uygulama başına piksel kâhini (QEMU)
7. Bugün var olan masaüstü uygulamalarının (terminal, dosya yöneticisi, metin düzenleyici, resim görüntüleyici, ayarlar, sistem
   izleyici) listesini koddan çıkar: hangisi var, hangisinin piksel kâhini var, hangisi yok (`docs/drivers/codex83_masaustu.md`).
   Olmayan uygulamayı YAZMA (uygulama seti sahibinin kararını bekliyor), "yok" diye yaz.
8. Var olup kâhini olmayan her uygulama için kâhin: aç → bir gerçek iş yap (ör. dosya kopyala, metin yaz-kaydet-yeniden aç) → ekran
   bölgesinin karması + kalıcı sonucun (dosya içeriği/ayar) denetimi → kapat, bellek başlangıç düzeyine döner.
9. Pencere yöneticisi ölçütleri (aç/kapat/taşı/döşe/odak, klavye kısayolları) için eksik kâhin varsa ekle.
10. Yeni kapıların toplamı ≤ 5 dk; tek açılışta birden çok uygulama ölçülebilir.

## D. Teslim
11. `git merge origin/main` → `## Son tam takım` (önceki takımla süre karşılaştırması); `codex83_ilerleme.md`, `codex83_bulgular.md`
    (C83-xxx önem sırasıyla; "1.0 sonrası"; önerilen LOOP metni); draft PR.

## Ek havuz (yalnız 1–11 bittiyse)
1. LOOP G73: `calistir_x86_bolum_kesinti` KVM'de TCG'den yavaş; nedenini QEMU sayaçlarıyla ölç (G6 YOK, x86 KVM bu makinede yok:
   yalnız TCG tarafı ve kod okuması; kanıtsız sonuç yazma).
2. Üçten çok kapının ayrı ayrı kurduğu aynı disk/ESP imajını tek make ürününe bağla (içerik karması aynı kalmalı).
