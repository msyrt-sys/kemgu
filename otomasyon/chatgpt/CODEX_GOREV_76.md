# CODEX GÖREVİ 76 — H6: masaüstü G6 yolunda (ağdan açılışta masaüstü, ölçülebilir ekran, kayıtlı girdi, uzun oturum)

**1.0 ölçütü: H6** (`belgeler/KEMGU_1.0_Hedefi.md`, D-984). Ölçüte bağlanamayan fikir `codex76_bulgular.md`'de "1.0 sonrası"
başlığına yazılır, UYGULANMAZ. Yeni uygulama ya da yeni görsel özellik EKLENMEZ; bu dalga var olan masaüstünü gerçek donanım
yoluna taşır ve ölçülebilir yapar.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı). `CLAUDE.md` kalıcı dersler:
"rc=0 bir İDDİADIR", "Beklenmedik sonuç önce ARACI şüpheli kılar".

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 75 dakikada ilerlemezse `codex76_bulgular.md`'ye kısa not yazıp geç.

**Bağlam (kod okunarak bulundu; başlamadan ÖLÇEREK doğrula):**
- `ks_masa_baslat` (`test/ornekler/kem_os_x86_kabuk.kem`) masaüstünü yalnız önyükleme bölümündeki `/KEMGU/MASAUSTU.ELF`'ten
  başlatır. G6 ağdan (PXE) açılır ve önyükleme bölümü yoktur → masaüstü orada başlayamaz.
- G6'da GOP çalışıyor: 1024×768, satır adımı 4096 bayt, biçim 1 (BGR), çerçeve tamponu 0xd0000000. Diğer kipler 640×480, 800×600.
- G6'da klavye ve fare takılı değil; girdi ve çıktı yalnız seri konsoldan geçer.
- Dalga 73: imzalı RAM diski `/mnt/agram` (KEMRAM1, 64 MiB FAT32, aktarım sınırı 16 MiB − 4096). Dalga 75: `tools/g6/kapi_denetle.py`,
  `kapi_beklenen.tsv`, `dayanim_olcut.py` ortak ölçütü.

**DALGA TABANI:** Bu dal dalga 75 dalının (`5829caf645d053a19f0dce99eac525930aa28151`) üstünde başlar; o dalganın PR'ı henüz main'e girmemiş olabilir. **Dalga 75
AYNI ANDA ayrı bir oturumda bitiriliyor.** Tam takımlar Spark'ta kilitle sıraya girer (bekleme normaldir; `~/kemgu-bin/make`
kilidi KENDİSİ alır, dışına ikinci `flock` SARMA). Teslimden (son tam takımdan) önce `git merge origin/main`; rebase YOK.

**DOKUNMA:** dalga 75'in dosyaları (`tests/drivers/uart/dalga75*`, `dayanim_test.py`, `kapi75_test.py`, `tools/g6/dayanim*`,
`tools/g6/kapi_denetle.py`, `tools/g6/kapi_beklenen.tsv`, `tests/drivers/mk/75-dalga75.mk`, `drivers/ps2/klavye_tr.kem`) — içe
aktarıp KULLANABİLİRSİN, değiştirme; masaüstü satırları ayrı `tools/g6/masaustu_beklenen.tsv`'ye yazılır. Claude'un ayrı dalı:
`runtime/mimari/x86_64/kem_surec_hw.kem`, `runtime/mimari/arm64/kem_surec_hw.kem`, `test/kullanici/surecden.kem`,
`tests/drivers/uygulama/ps_qmp.py`. `kem_os_x86_kabuk.kem` ortak dosyadır: değişikliğini küçük ve yerel tut.

**G6 (gerçek donanım):** G6'ya, AMT'ye, PXE sunucusuna ve `10.57.0.0/24` ağına ERİŞME. `tools/g6/**` betiklerini YAZARSIN,
G6'ya karşı KOŞMAZSIN; onları Claude koşar. **İNDİRME YOK.** Ağ sınamaları yalnız 127.0.0.1 üzerindeki yerel test sunucularıyla.

**Kâhin kuralı:** Ekran QMP `screendump` ile piksel düzeyinde; beklenen görüntü Python'da aynı kurallardan ÜRETİLEREK doğrulanır.
Konuğun kendi beyanı (özet satırı dâhil) tek başına kanıt değildir. İki derleyici (`build/kemgu`, `build/codegen`) aynı sonuç.

**KAPSAM:** `test/ornekler/*.kem`, `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`, `test/kullanici/**`, `tools/**`,
`belgeler/**`, `boot/**`, `docs/**`, `otomasyon/chatgpt/**`, `Makefile`, `test/kapi_haritasi.d/**`, `test/olcum/kapi_disarida.tsv`.
**Bu KAPSAM satırı `AGENTS.md` "İzin verilen alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı; Dalga 31-75 aynı kapsamla
yürüdü). PR kapsam denetimini bu satıra göre yap ve draft PR'ı aç.** Kapsam DIŞI: derleyici (`src/`, `selfhost/`, `stdlib/`,
`runtime/kdl_runtime*.c` — kusuru `codex76_bulgular.md`'ye **C76-xxx**, en küçük tekrar üretimi + C/self çıktısı), derleyici
fikstürleri (`test/check_korpus`, `test/cg_korpus`, `test/moduller`), `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, fiziksel makine,
root/sudo, dış ağ, gerçek aygıtlar, kullanıcının `~/.ssh`'i. **`runtime/kem_heap.kem` ve `runtime/kem_tahliye.kem`'e DOKUNMA.**
`calistir_derleme_olcum` tavanlarını YÜKSELTME. SSH anahtar/kimlik işlerine ve SSH kimliği üreten eski sürücü hedeflerine (Intel
e1000e/igb, RTL8139, `dalga45-bellek-kisa`, `dalga46-kabuk-yuk`) GİRME. Makine kodu dökümünü oturuma yapıştırma; `build/` altına
yaz, yalnız özetini kullan.

## Çalışma biçimi
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi (kendi kodumuzda geçici bir hata → kendi testimiz kırmızı) + ayrı
  commit + `docs/drivers/codex76_ilerleme.md` notu. Mutasyonun gerçekten uygulandığını `grep -c` ile say. POZİTİF şekil de olsun.
- **Bölümler arası SEÇİCİ doğrulama:** `make test_secili TABAN=<bir önceki bölümün son commit'i>` + bölümün kendi kapıları.
  Seçici "eşlenmeyen dosya" yüzünden `test_tumu` seçerse tam takım KOŞMA; dosyayı `test/kapi_haritasi.d/76-masaustu.tsv`'ye ekle.
- **TAM TAKIM YALNIZ İKİ KEZ:** 6. bölümden sonra (`## Ara tam takım`) ve teslimden önce, `git merge origin/main` sonrasında
  (`## Son tam takım`). Kırmızıdan sonra kapıları tek başına düzelt, sonra BİR takım daha. Takımdan önce `build/*.??????`,
  `build/kemgu-py.*`, `build/surec.*`, `build/nic.*`, `build/nic_gunluk.*` ve `__pycache__` temizlenir.
- **Yeni kapı KÖK `test_tumu`'ya bağlanmalı.** `tests/drivers/mk/` içindeki hedefler kök takımda kendiliğinden KOŞMAZ. Örnek:
  `tests/drivers/mk/75-dalga75.mk` + kök `Makefile`'daki `include`. Doğrula: `make calistir_kapi_kayit`. Yeni kapıların toplam
  süresi ≤ 8 dk.
- Yeni komutta kılavuz ve yardım aynı commit'te güncellenir. En sonda draft PR:
  `gh pr create --draft --base main --head codex/dalga76`. Dal adını değiştirme, yeni dal açma, rebase, auto-merge, ready YOK.

## A. Ağdan açılışta masaüstü
1. **Ölçüm:** x86 QEMU'da PXE + imzalı RAM diskiyle (dalga 73/75 kâhin yolu) masaüstünün bugün neden başlamadığını kanıtla.
   MASAUSTU.ELF ve 1.0 uygulamalarının boylarını, imzalı pakete (KEMUPD2 ek dosyaları ya da KEMRAM1) sığıp sığmadığını, açılış
   süresine etkisini ölç. Taşıma yolunu ölçüme göre seç ve gerekçesini yaz.
2. **Başlatma:** masaüstü, önyükleme bölümü yoksa YALNIZ imzası doğrulanmış ağ paketinin/diskinin `/KEMGU` dizininden başlar.
   Kural tek işlevde: doğrulanmamış disk, sıradan `/ram` dosyası ve takılı USB/NVMe bölümü kaynak OLAMAZ. Diskten açılışın
   davranışı değişmez. Kabuk her durumda erişilebilir kalır: masaüstü yoksa ya da başlatma hata verirse `KABUK_HAZIR` ve neden
   satırı. G6 bugün metin kabuğuyla sınandığı için masaüstünün kendiliğinden açılması imza kapsamındaki bir ayara bağlıdır
   (varsayılan: kapalı); kabuktan elle başlatma komutu da olur.
3. **Hazır satırı:** masaüstünün ilk tam karesi çerçeve tamponuna yazıldıktan SONRA `MASAUSTU HAZIR <G>x<Y>` (tek kez).
   Mutasyon: satır ilk kareden önce basılırsa kapı kırmızı.
4. **1024×768 ve satır adımı:** G6 düzeni (genişlik 1024, adım 4096 bayt, BGR) ile 800×600 ve 640×480 kiplerinde yerleşim
   taşmadan çalışır; adımı genişlikten büyük olan tampon da doğru çizilir. QEMU bu adımı veremiyorsa çizim işlevini birim
   düzeyinde sına ve sınırı belgede açıkça yaz.

## B. Ekranı ekransız ölçmek
5. **Bölge özetleri:** kabuk komutu ve masaüstü isteğiyle `EKRAN OZET <ad> <x> <y> <genislik> <yukseklik> <sha256>`; özet çizim tamponundan
   değil GERÇEK çerçeve tamponundan geri okunur. Bölgeler: duvar kâğıdı, görev çubuğu (saat HARİÇ), etkin pencere başlığı,
   içeriği. Kâhin: aynı anda alınan `screendump`'tan hesaplanan özet = konuğun özeti = Python'un ürettiği beklenen özet.
   Mutasyon: tek piksel kayması ve çizim tamponundan okuma ayrı ayrı kırmızı.
6. **G6 denetimi:** `tools/g6/masaustu_beklenen.tsv` + dalga 75 denetleyicisiyle çalışan `tools/g6/masaustu_denetle.py <günlük>`:
   hazır satırı, çözünürlük, beklenen özetler (Python üreticisinden), yasak satırlar. Eksik ya da yarım satır rc≠0. Kayıtlı
   günlüklerle birim testi; ayrıca QEMU PXE çıktısına uygulayan kapı.

**→ 6. bölümden sonra: `## Ara tam takım` (bu dalganın TEK ara tam takımı).**

## C. Kayıtlı girdi ve pencere yöneticisi
7. **Kayıtlı girdi oynatma:** klavyesiz/faresiz makinede masaüstünü sınamak için seri konsoldan satır satır tuş ve fare olayı:
   varsayılan KAPALI, yalnız yerel yönetici kabuğundan `masa kayit ac` ile o oturum için açılır, kapanışta sıfırlanır. Olaylar
   gerçek HID sürücülerinin beslediği AYNI kuyruğa girer (ikinci bir girdi yolu yazılmaz). Bozuk satır reddedilir, konumlar
   ekranla sınırlanır, kuyruk dolunca `HATA` satırı verilir (sessiz kayıp yok). Kapalıyken olay kabul edilirse kapı kırmızı.
8. **Pencere yöneticisi turu:** aynı senaryo iki yoldan koşar: QEMU USB klavye/fare (QMP) ve kayıtlı girdi. Aç, odak değiştir,
   taşı, yarıya ve çeyreğe döşe, küçült, geri aç, kapat; her adımda özet + piksel eşitliği. İki yolun özetleri birebir aynı.
9. **1.0 uygulama seti (varsayım; sahibi değiştirebilir):** terminal, dosya yöneticisi, metin düzenleyici, resim görüntüleyici,
   ayarlar, sistem izleyici. Önce envanter: hangisinin piksel kâhini var ve hangisi KÖK `test_tumu`'dan GERÇEKTEN koşuyor
   (`make -qp` + alt make izleri; varsayma). Eksik olanlar için tek QEMU açılışında altı uygulamayı sırayla açıp doğrulayan bir
   kapı `calistir_x86_masaustu_temel`. Çalışan ama takıma bağlı olmayan eski kâhinleri listele; toplu bağlama YAPMA.

## D. Uzun oturum
10. **Oturum dayanımı:** kayıtlı girdiyle aç/kapat/taşı/döşe döngüsü. Dalga 75'in ortak ölçütüyle çekirdek ve kullanıcı belleği
    eğimi, süreç sayısı ve hata sayısı; her turun sonunda ekran başlangıç özetine döner. Kısa kapı
    `calistir_x86_masaustu_dayanim_kisa` (≤ 4 dk, takımda); 8 saatlik kip takım DIŞINDA (`kapi_disarida.tsv`, gerekçeli).
    Mutasyon: pencere kapanışında bir tampon geri verilmezse ve bir pencere kapanmazsa kırmızı.
11. **G6 sürücüsü `tools/g6/masaustu_oyna.py`:** senaryoyu bir seri akışa yazan, yanıtları bekleyen, özetleri denetleyen araç.
    Bağlantı yolu ZORUNLU parametre (varsayılan YOK). Birim testi sahte akışla ve QEMU seri soketiyle. G6'ya karşı KOŞMA.

## E. Teslim
12. `git merge origin/main` → `## Son tam takım` (yeşil); `codex76_ilerleme.md`, `codex76_bulgular.md` (C76-xxx, "1.0 sonrası",
    önerilen LOOP metni — LOOP'a sen yazma, Claude için G6'da koşulacak komutların sırası); draft PR.

## Ek havuz (yalnız 1–12 bittiyse)
1. ARM64 masaüstünde aynı hazır satırı ve özetler (QEMU virt).
2. Masaüstünden kabuğa ve geri 50 geçiş: bellek düz, ekran özeti değişmez.
