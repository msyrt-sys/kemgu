# CODEX GÖREVİ 177 — Onaylanan dil kuralları yürürlükte: belge ve kapı

**1.0 ölçütü: H2** (dil tanımı derleyiciyle birebir aynı).

**Neden:** Dalga 171 yirmi kararı yazdı; dokuzu (4, 5, 6, 7, 9, 11, 12, 13, 15) "bekleyen" idi. Derleyici artık hepsini uyguluyor (D-1543…D-1551, `LOOP.md` sonu, `git log --grep "D-15"`). Bu dalga belgeyi ve `calistir_kural171`i buna taşır. KISA dalga: başka paket bunu bekliyor.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/`, `drivers/`, `tohum/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma.
**MAKİNE PAYLAŞIMLI:** `make` en çok -j2, QEMU ve tam takım yok.
**DALGA TABANI:** `codex/dalga177` dalının ilk commit'i (taban `entegre/paket117`).
**KAPSAM:** `belgeler/dil/**`, `belgeler/kitap/**`, `belgeler/Surum_Notlari_1.0.md`, `belgeler/KEMGU_1.0_Hedefi.md` (yalnız H2.2), `tests/kural171/**`, `docs/drivers/codex171_kararlar.tsv`, `docs/drivers/codex177*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `tools/belge/**`, `otomasyon/chatgpt/**`, üretilen haritalar.

1. Her kuralı ÖNCE güncel derleyiciyle ölç (olumlu, olumsuz, en az iki sınır örneği), sonra yaz. Ölçülen ile karar uyuşmazsa metne ölçüleni yaz ve bulgu aç.
2. Dokuz kural ilgili `dt-*` bölümüne kesin kural olarak girsin; `kos`/`ret` örnekleriyle. "Bekleyen kurallar" bölümü, bağları ve kitap sayfalarındaki "bekleniyor" cümleleri kalksın. Sürüm notunda "uygulandı" tablosuna taşınsın, taşıma örnekleri kalsın.
3. Kural 4 bütün yakalanan değerler için geçerli (metin, yapı alanı, dizinin yeniden atanması); tanım yalnız "sayı" diyor, düzelt. Yakalanan dizinin öğesine yazmanın davranışını ölçüp yaz. Kural 7'nin yeni kodu T054.
4. Uygulanmayan komşu durumlar (`LOOP.md` G550–G553) tanımda bugünkü davranışıyla, örnekli ve dürüstçe yazılsın; yeni ret vaat etme.
5. `tests/kural171`: dokuz satır güncel karar olsun, her birine hem ret hem kabul örneği ve ters beklenti. `bekleyen` mekanizması boş kalıyorsa kaldır. Kapı 2 dakikadan kısa.
6. H2.2 ölçütünde 41 yerine 46 (kullanıcı onayladı 29.12.2026); 267. satır civarındaki açık soru kapandı diye işaretlensin.
7. Kapanış: `docs/drivers/codex177_bulgular.md`, `codex177_ilerleme.md` (otomasyon/chatgpt), envanter `docs/drivers/codex177_belgeler.tsv`. Yeşil: `calistir_kural171 calistir_kural169 calistir_dil_tanimi calistir_kitap calistir_dilkural129 calistir_gramer150 calistir_belge154 calistir_belge_baglari calistir_kabul155 calistir_surum143 calistir_uretilenler calistir_sabotaj158 lint` (`git fetch` yapma).
