# CODEX GÖREVİ 78 — H5: G6 kabul koşusu tek komutta + yük altında güvenilir süre kapıları

**1.0 ölçütü: H5** (`belgeler/KEMGU_1.0_Hedefi.md`, D-984). Ölçüte bağlanamayan fikir `codex78_bulgular.md`'de "1.0 sonrası"
başlığına yazılır, UYGULANMAZ.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı). `CLAUDE.md` kalıcı dersler:
"rc=0 bir İDDİADIR", "Beklenmedik sonuç önce ARACI şüpheli kılar".

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 75 dakikada ilerlemezse `codex78_bulgular.md`'ye kısa not yazıp geç.

**DALGA TABANI:** Bu dal dalga 76 dalının (`e687edbd5798ca450e8ebfddd75b4840b892c7ba`) üstünde başlar; dalga 75 (#511) ve 76'nın (#513) PR'ları henüz main'e
girmemiş olabilir. **Dalga 77 AYNI ANDA ayrı bir oturumda koşuyor.** Tam takımlar Spark'ta kilitle sıraya girer (bekleme
normaldir; `~/kemgu-bin/make` kilidi KENDİSİ alır, dışına ikinci `flock` SARMA). Makinede başka işler de koşuyor: süre ölçen
kapılar yük altında kırmızı verebilir; eşiği DEĞİŞTİRME, tek başına yeniden koş ve sonucu yaz. Teslimden önce
`git merge origin/main`; rebase YOK.

**Bağlam (başlamadan ÖLÇEREK doğrula):**
- Dalga 73 ağdan RAM diski, dalga 75 `tools/g6/dayanim*.py` + `kapi_denetle.py`, dalga 76 `masaustu_oyna.py` + `masaustu_denetle.py`
  yazdı. Hepsi ayrı ayrı koşuluyor; H5'in kabul listesini uçtan uca koşturan tek komut yok.
- 22.12'de üç tam takımda kırmızı olan tek kapılar süre ölçenlerdi: `calistir_arm_smp_paralel` (KVM hızlanma 0,84–1,49, eşik 1,50),
  `calistir_bm_x86_acilis_suresi` (medyan 852 ms, eşik 650), `calistir_arm_smp_kilit` (20 sn sınırı), `calistir_bm_x86_boru` (15 sn
  bekleme sınırı). Konakta başka işler 20 çekirdeğin ~11'ini kullanıyordu; tek başına koşulunca geçiyorlar. Bu kapıların sessizlik
  beklemesi takımı 20–30 dakika uzatıyor ve sonuç yine kırmızı oluyor.

**DOKUNMA:** dalga 77'nin dosyaları (`belgeler/kitap/**`, `belgeler/KURULUM.md`, `belgeler/SURUM_NOTLARI_1.0.md`, `tools/belge/**`,
`tests/drivers/mk/77-*`, `test/kapi_haritasi.d/77-*`), `belgeler/KEMGU_1.0_Hedefi.md`. `kem_os_x86_kabuk.kem` ortak dosyadır:
değişikliğini küçük ve yerel tut. Claude aynı anda derleyicide çalışıyor (`src/`, `selfhost/`, `test/*_harness.sh`).

**G6 (gerçek donanım):** G6'ya, AMT'ye, PXE sunucusuna ve `10.57.0.0/24` ağına ERİŞME. `tools/g6/**` betiklerini YAZARSIN, G6'ya karşı
KOŞMAZSIN; onları Claude koşar. **İNDİRME YOK.** Ağ sınamaları yalnız 127.0.0.1 üzerindeki yerel test sunucularıyla.

**KAPSAM:** `test/ornekler/*.kem`, `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`, `test/kullanici/**`, `tools/**`,
`belgeler/**`, `boot/**`, `docs/**`, `otomasyon/chatgpt/**`, `Makefile`, `test/kapi_haritasi.d/**`, `test/olcum/kapi_disarida.tsv`.
**Bu KAPSAM satırı `AGENTS.md` "İzin verilen alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı; Dalga 31-75 aynı kapsamla
yürüdü). PR kapsam denetimini bu satıra göre yap ve draft PR'ı aç.** Kapsam DIŞI: derleyici (`src/`, `selfhost/`, `stdlib/`,
`runtime/kdl_runtime*.c` — kusuru `codex78_bulgular.md`'ye **C78-xxx**, en küçük tekrar üretimi + C/self çıktısı), derleyici
fikstürleri (`test/check_korpus`, `test/cg_korpus`, `test/moduller`), `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, fiziksel makine,
root/sudo, dış ağ, gerçek aygıtlar, kullanıcının `~/.ssh`'i. **`runtime/kem_heap.kem` ve `runtime/kem_tahliye.kem`'e DOKUNMA.**
`calistir_derleme_olcum` tavanlarını YÜKSELTME. SSH anahtar/kimlik işlerine ve SSH kimliği üreten eski sürücü hedeflerine (Intel
e1000e/igb, RTL8139, `dalga45-bellek-kisa`, `dalga46-kabuk-yuk`) GİRME. Makine kodu dökümünü oturuma yapıştırma; `build/` altına
yaz, yalnız özetini kullan.

## Çalışma biçimi
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi (kendi kodumuzda geçici bir hata → kendi testimiz kırmızı) + ayrı
  commit + `docs/drivers/codex78_ilerleme.md` notu. Mutasyonun gerçekten uygulandığını `grep -c` ile say. POZİTİF şekil de olsun.
- **Bölümler arası SEÇİCİ doğrulama:** `make test_secili TABAN=<bir önceki bölümün son commit'i>` + bölümün kendi kapıları.
  Seçici "eşlenmeyen dosya" yüzünden `test_tumu` seçerse tam takım KOŞMA; dosyayı `test/kapi_haritasi.d/78-*.tsv`'ye ekle.
- **TAM TAKIM YALNIZ BİR KEZ:** teslimden önce, `git merge origin/main` sonrasında (`## Son tam takım`). Kırmızıdan sonra kapıları
  tek başına düzelt; ikinci takım koşma (ikinci onay takımını entegrasyon betiği koşar). Takımdan önce `build/*.??????`,
  `build/kemgu-py.*`, `build/surec.*`, `build/nic.*`, `build/nic_gunluk.*` ve `__pycache__` temizlenir.
- **Yeni kapı KÖK `test_tumu`'ya bağlanmalı** (`tests/drivers/mk/78-*.mk` + kök `Makefile`'da `include`; örnek 76-masaustu.mk).
  Doğrula: `make calistir_kapi_kayit`. QEMU kapısına `tools/kosucu/bellek.tsv` satırı ekle. Yeni kapıların toplam süresi ≤ 8 dk.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga78`. Dal adını değiştirme, yeni dal açma, rebase,
  auto-merge, ready YOK.

## A. Süre kapıları: ölçülemeyen sonuç kırmızı ya da yeşil SAYILMAZ, ama GÖZDEN de kaçmaz
1. **Envanter:** hangi kapılar duvar saatine ya da hızlanma oranına bağlı karar veriyor (`tests/qemu/cpu_cekisme.py` kullananlar ve
   sabit saniye sınırı taşıyanlar). Tablo: kapı, ölçü, eşik, yükte ne oluyor, işlevsel kısmı ne. Kod okuyarak + 20 meşgul süreçle
   KONTROLLÜ yükte koşarak ölç (yükü kendin üret ve sonunda kapat; başkasının sürecine dokunma).
2. **İşlev ile başarımı ayır:** işlevsel kâhin (doğru toplam, kayıpsız kilit, doğru çıktı) HER ZAMAN karar verir ve yükten etkilenmez:
   sabit "15 sn" yerine ilerleme ölçülür (konuk ilerliyorsa beklenir, ilerleme durursa kırmızı; üst sınır yine var). Mutasyon:
   gerçekten takılan konuk kırmızı kalmalı; bilet kilidinde bir artış kaybolursa kırmızı kalmalı.
3. **Başarım kısmı:** konuk CPU süresiyle ölçülebilen her şey ona geçer. Yalnız duvar saatiyle anlamlı olanlar (hızlanma, açılış
   süresi) makine sessiz değilse `OLCULEMEDI <kapı> <neden> <değer>` yazar ve ayrı bir listeye düşer.
4. **OLCULEMEDI sessiz atlama DEĞİLDİR (D-486):** tam takım sonunda liste ve sayı basılır; aynı kapı art arda 5 takımda
   ölçülemediyse kırmızı (sayaç `build/` dışında, konağa özgü ve git'e girmeyen bir dosyada; yolu belgelenir). Sessiz makinede eşik
   AYNEN geçerlidir. Mutasyon: eşiği bozan gerçek yavaşlama sessiz makinede kırmızı; "her zaman ölçülemedi" diyen hata kırmızı.
5. Sessizlik beklemesinin toplam bütçesi: takım başına en çok 5 dakika, kapılar arasında ORTAK. Kazancı ölç ve yaz.

## B. G6 kabul koşusu
6. **`tools/g6/kabul.py`:** H5 listesini sırayla koşar ve tek tablo üretir: açılış satırları · RAM diski yazılabilir · DHCP · TCP
   aktarımı (veri özeti) · ad çözümleme ve saat · Türkçe klavye tablosu (seri yoldan) · masaüstü hazır + özetler · kısa dayanım ·
   iç diske ve USB belleğe yazma YAPILMADI kanıtı (konuk aygıt sayaçları). Her satır: GEÇTİ / KALDI / ÖLÇÜLMEDİ + kanıt satırı.
   ÖLÇÜLMEDİ varken genel sonuç GEÇTİ olamaz. Bağlantı yolu, adres ve portlar ZORUNLU parametre; varsayılan YOK.
7. **Prova kapısı `calistir_g6_kabul_prova`:** aynı betik QEMU PXE konuğuna karşı, iki derleyici. Yalnız donanımda anlamlı satırlar
   ÖLÇÜLMEDİ kalır ve sayıları sabittir. Mutasyon: RAM diski salt okunur, bozuk TCP verisi, eksik hazır satırı, iç diske bir yazma —
   dördü de doğru satırda KALDI.
8. **Kesinti ve sürdürme:** seri bağlantı kopunca betik asılmaz; biten satırları saklar, `--surdur` kaldığı yerden devam eder.
9. **24 saat koşusu için plan:** `tools/g6/kabul.py --uzun <saat>` dalga 75 dayanımını ve dalga 76 masaüstü turunu dönüşümlü sürer;
   her saat bir özet satırı ve eğim. Takım DIŞINDA (`kapi_disarida.tsv`, gerekçeli); kısa kipi takımda.

## C. Ağ dayanımı (I219 yolu, QEMU e1000e ile)
10. Bağlantı kopup gelince (QMP `set_link`) DHCP kirası, açık TCP bağlantısı ve bekleyen gönderim: beklenen davranış belgeyle aynı
    mı. Sızıntı ölçümü: 50 kopma sonunda bağlantı, tampon ve bellek sayaçları başlangıca döner.
11. Kabul koşusunun bulduğu sürücü/çekirdek kusurlarını düzelt; her biri ayrı commit + fikstür.

## D. Teslim
12. `git merge origin/main` → `## Son tam takım`; `codex78_ilerleme.md`, `codex78_bulgular.md` (C78-xxx, "1.0 sonrası", önerilen LOOP
    metni, Claude'un G6'da koşacağı komutlar sırasıyla); draft PR.

## Ek havuz (yalnız 1–12 bittiyse)
1. ARM64 kabuğunda aynı kabul betiğinin donanımdan bağımsız satırları (QEMU virt).
2. Tam takımın en uzun on kapısı için profil ve davranışı değiştirmeyen kısaltma.
