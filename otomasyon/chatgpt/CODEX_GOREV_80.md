# CODEX GÖREVİ 80 — H5: ortak diskte yalnız kendi bölümüne yazan KEMGU + USB girdi dayanımı (QEMU)

**1.0 ölçütü: H5** (`belgeler/KEMGU_1.0_Hedefi.md`, D-984). Ölçüte bağlanamayan fikir `codex80_bulgular.md`'de "1.0 sonrası"
başlığına yazılır, UYGULANMAZ.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı). `CLAUDE.md` kalıcı dersler:
"rc=0 bir İDDİADIR", "Beklenmedik sonuç önce ARACI şüpheli kılar".

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 75 dakikada ilerlemezse `codex80_bulgular.md`'ye kısa not yazıp geç.

**DALGA TABANI:** Bu dal dalga 78 dalının (`c5c22bd0`) üstünde başlar; 78'in PR'ı (#514) henüz main'e girmemiş olabilir. **Dalga 79
AYNI ANDA ayrı bir oturumda koşuyor.** Tam takımlar Spark'ta kilitle sıraya girer (bekleme normaldir; `~/kemgu-bin/make` kilidi
KENDİSİ alır, dışına ikinci `flock` SARMA). Makinede başka işler de koşuyor: süre ölçümü `OLCULEMEDI` olabilir (dalga 78 kuralı).
Teslimden önce `git merge origin/main`; rebase YOK.

**Bağlam (başlamadan ÖLÇEREK doğrula):**
- H5'in "kendi yazılabilir alanı" maddesi iki parça: ağdan RAM diski (dalga 73, var) ve KEMGU'ya ayrılmış bir disk bölümü (yok).
  Hangi fiziksel diskin kullanılacağına SAHİBİ karar verecek; o karara kadar gerçek diske yazma YASAK. Bu dalga, karar verildiğinde
  güvenle açılabilecek yazılımı QEMU'da hazırlar ve kanıtlar.
- Gerçek makinede iç diskte bugün Linux kurulu. En kötü sonuç KEMGU'nun yabancı bir bölüme tek bayt yazmasıdır; bütün dalga bu
  sonucun olamayacağını gösterme üzerine kuruludur.
- `drivers/disk/{bolum,bolum_kimlik,guid,kurulum}.kem`, `kur` komutu, FAT32/ext2/ext3 yazma yolları ve güç kesintisi deneyleri var.
  Hangilerinin hangi yazma yolunu kullandığını kodu okuyarak çıkar.

**DOKUNMA:** dalga 79'un dosyaları (`test/lsp_korpus/**`, `test/rt_korpus/**`, `test/cli_korpus/**`, `test/altin/**`, `tohum/**`,
`tools/lsp/**`, `tools/altin/**`, `tools/tohum/**`, `tests/drivers/mk/79-*`, `tests/derleyici/**`, `test/kapi_haritasi.d/79-*`),
dalga 77'nin belgeleri (`belgeler/kitap/**`, `belgeler/KURULUM.md`, `belgeler/SURUM_NOTLARI_1.0.md`, `tools/belge/**`),
`belgeler/KEMGU_1.0_Hedefi.md`. `kem_os_x86_kabuk.kem` ortak dosyadır: değişikliğini küçük ve yerel tut.

**G6 (gerçek donanım):** G6'ya, AMT'ye, PXE sunucusuna ve `10.57.0.0/24` ağına ERİŞME. **Konaktaki gerçek blok aygıtlarına
(`/dev/nvme*`, `/dev/sd*`) hiçbir komut VERME**; yalnız `build/` altındaki imaj dosyaları. İNDİRME YOK.

**KAPSAM:** `test/ornekler/*.kem`, `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`, `test/kullanici/**`, `tools/**`,
`belgeler/**`, `boot/**`, `docs/**`, `otomasyon/chatgpt/**`, `Makefile`, `test/kapi_haritasi.d/**`, `test/olcum/kapi_disarida.tsv`.
**Bu KAPSAM satırı `AGENTS.md` "İzin verilen alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı; Dalga 31-78 aynı kapsamla
yürüdü). PR kapsam denetimini bu satıra göre yap ve draft PR'ı aç.** Kapsam DIŞI: derleyici (`src/`, `selfhost/`, `stdlib/`,
`runtime/kdl_runtime*.c` — kusuru `codex80_bulgular.md`'ye **C80-xxx**, en küçük tekrar üretimi + C/self çıktısı), derleyici
fikstürleri (`test/check_korpus`, `test/cg_korpus`, `test/moduller`, `test/gomulu_korpus`), `LOOP.md`, `DECISIONS_LOG.md`,
`CLAUDE.md`, fiziksel makine, root/sudo, dış ağ, gerçek aygıtlar, kullanıcının `~/.ssh`'i. **`runtime/kem_heap.kem` ve
`runtime/kem_tahliye.kem`'e DOKUNMA.** `calistir_derleme_olcum` tavanlarını YÜKSELTME. SSH anahtar/kimlik işlerine GİRME.
Makine kodu dökümünü oturuma yapıştırma; `build/` altına yaz, yalnız özetini kullan.

## Çalışma biçimi
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi (kendi kodumuzda geçici bir hata → kendi testimiz kırmızı) + ayrı
  commit + `docs/drivers/codex80_ilerleme.md` notu. Mutasyonun gerçekten uygulandığını `grep -c` ile say. POZİTİF şekil de olsun.
- **Bölümler arası SEÇİCİ doğrulama:** `make test_secili TABAN=<bir önceki bölümün son commit'i>` + bölümün kendi kapıları.
  Seçici "eşlenmeyen dosya" yüzünden `test_tumu` seçerse tam takım KOŞMA; dosyayı `test/kapi_haritasi.d/80-*.tsv`'ye ekle.
- **TAM TAKIM YALNIZ BİR KEZ:** teslimden önce, `git merge origin/main` sonrasında. Kırmızıdan sonra kapıları tek başına düzelt.
  Takımdan önce `build/*.??????`, `build/kemgu-py.*`, `build/surec.*`, `build/nic.*`, `build/nic_gunluk.*` ve `__pycache__` temizlenir.
- **Yeni kapı KÖK `test_tumu`'ya bağlanmalı** (`tests/drivers/mk/80-*.mk` + kök `Makefile`'da `include`). Doğrula:
  `make calistir_kapi_kayit`. QEMU kapısına `tools/kosucu/bellek.tsv` satırı ekle. Yeni kapıların toplam süresi ≤ 8 dk.
  CI koşucusunda QEMU, OVMF ve PIL YOK: kâhin bunları İÇE AKTARMADAN ÖNCE denetleyip bildirerek atlar (`dalga76.py` başındaki kalıp);
  Windows'ta `termios` yoktur.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga80`. Dal adını değiştirme, yeni dal açma, rebase,
  auto-merge, ready YOK.

## A. Yazma yetkisi tek yerde
1. **Envanter:** çekirdekte bir blok aygıtına yazan HER yol (dosya sistemi, `kur`, güncelleme, rapor, takas/günlük, sınama
   komutları): çağıran, aygıt/bölüm denetimi nerede, atlanabilir mi. Tablo `docs/drivers/codex80_yazma_yollari.md`.
2. **Tek kapı:** blok katmanında aygıt + sektör aralığı izni. Açılışta HER kalıcı aygıt salt okunurdur; yalnız doğrulanmış KEMGU
   bölümünün sektör aralığı yazılabilir olur (RAM diski ve bugünkü USB kuralları aynen kalır; davranış değişikliği belgelenir).
   İzin aralığı dışına yazma isteği aygıta GİTMEDEN reddedilir, sayılır ve tek satırla bildirilir. Taşma ve sarma (son sektör, 2^32
   ve 2^63 yakınında aralık) sınanır.
3. Mutasyon: denetimi atlayan bir yazma yolu, aralığın bir sektör dışına taşan yazma, yanlış aygıt numarası — üçü de kırmızı.

## B. KEMGU bölümünün kimliği
4. Bölüm yalnız şu üçü birlikte doğruysa KEMGU'nundur: GPT tür GUID'i KEMGU'ya özgü (belgede sabit); bölümün başında imza + disk
   GUID'i + bölüm GUID'i + başlangıç/bitiş sektörü taşıyan, sağlamalı bir başlık; başlıktaki değerler GPT'dekilerle AYNI. Biri
   uymazsa bölüm salt okunur bile bağlanmaz ve nedeni yazılır.
5. **Konak aracı `tools/disk/kemgu_bolum.py`:** YALNIZ normal dosya (imaj) kabul eder; blok aygıtı verilirse reddeder. Var olan bir
   GPT'deki boş alana KEMGU bölümü ekler, başlığı yazar, birincil/yedek GPT'yi günceller, öbür bölümlerin tek baytını değiştirmez.
   Gerçek diske uygulanacak adımlar yalnız BELGE olarak yazılır (sahibinin kararı bekleniyor).
6. **Ortak disk deneyi:** imajda ESP + ext4 benzeri Linux bölümü + NTFS imzalı bölüm + KEMGU bölümü. KEMGU açılır, dosya yazar,
   siler, dolana kadar yazar, kapanır. Her adımdan sonra öbür bölümlerin, GPT'nin ve bölümler arası boşlukların SHA-256 özeti AYNI.
   İki derleyici; NVMe ve AHCI.
7. **Kötü niyetli/bozuk tablolar:** örtüşen bölümler, KEMGU türünde iki bölüm, disk sonunu aşan bölüm, bozuk CRC, yalnız yedek GPT
   geçerli, başlık başka diskten kopyalanmış (GUID uyuşmuyor), 4096 bayt sektör. Hepsinde yazma sayacı 0.

## C. Kalıcılık
8. **Güç kesintisi:** KEMGU bölümüne yazarken rastgele ama tohumlu 200 noktada QEMU öldürülür; açılışta dosya sistemi denetimi geçer,
   tamamlandığı bildirilmiş (`fsync` dönmüş) dosyalar aynen vardır, yarım kalan görünmez ya da eski hâliyledir. Kapıda 20 nokta.
9. **Aygıt önbelleği:** `cache=writeback` ve boşaltma isteklerini sayan/geciktiren bir QEMU yapılandırmasıyla (blkdebug ya da `blkverify`)
   boşaltma sırası kanıtlanır. Boşaltmayı kaldıran mutasyon kırmızı.
10. Kabuk komutu `bolum durum`: bölüm kimliği, boş/dolu, kabul/ret yazma sayaçları, son boşaltma. `tools/g6/kabul.py`'ye tek satır
    (varsayılan ÖLÇÜLMEDİ; bölüm yoksa ret sayacı 0 olmalı).

## D. USB girdi dayanımı
11. xHCI üzerinde klavye + fare: 100 tak/çıkar turu, tuş basılıyken çıkarma (takılı kalan tuş olmamalı), klavye ve fareyi aynı anda
    kullanma, uyku benzeri port askıya alma. Bellek, yuva ve halka sayaçları başlangıca döner. Türkçe Q tablosunda ölü tuşlar ve
    `ğüşıöçİ` büyük/küçük.
12. Bileşik aygıt (tek yuvada klavye + fare arayüzü) ve HID rapor kimliği taşıyan fare: QEMU'nun sunduğu aygıtlar + kayıtlı
    tanımlayıcı fikstürleri (`belgeler/KEMGU_OS_USB_Olaylari.md` düzeni).

## E. Teslim
13. `git merge origin/main` → `## Son tam takım`; `codex80_ilerleme.md`, `codex80_bulgular.md` (C80-xxx, "1.0 sonrası", önerilen LOOP
    metni, sahibinin karar vermesi için: gerçek diske bölüm açmanın adımları, riskleri ve geri alma yolu); draft PR.

## Ek havuz (yalnız 1–13 bittiyse)
1. ARM64 virt üzerinde A ve B'nin aynı kapıları.
2. Masaüstü dosya yöneticisinde KEMGU bölümünün adı ve doluluk göstergesi.
