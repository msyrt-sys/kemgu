# CODEX GÖREVİ 88 — Yük altında güvenilir takım + boş diske kurulum + ARM ağ gönderiminde gerçek süre

**1.0 ölçütü: A H5 (takımın güvenilirliği) · B H5 · C H5 ve H7 · D H5** (`belgeler/KEMGU_1.0_Hedefi.md`, D-984). Ölçüte bağlanamayan fikir
`codex88_bulgular.md`'de "1.0 sonrası" başlığına yazılır, UYGULANMAZ.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 75 dakikada ilerlemezse `codex88_bulgular.md`'ye kısa not yazıp geç.

**DALGA TABANI:** `codex/dalga85` (84 ve 85'i içerir). Claude aynı makinede derleyici üzerinde çalışır. Teslimden önce `git merge origin/main`; rebase YOK.

**DOKUNMA:** `selfhost/`, `tohum/`, `stdlib/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`,
`test/check_korpus`, `test/cg_korpus`, `test/moduller`, `test/gomulu_korpus`, `test/altin`, `test/c_mirasi`, `test/lsp_korpus`,
`tools/altin/`, `tools/derleme/`, `tools/lsp/`, `tools/tohum/`, `tools/belge/`, `tests/derleyici/`, `belgeler/dil/**`,
`belgeler/KEMGU_1.0_Hedefi.md`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. Derleyici kusurunu DÜZELTME: **C88-xxx** (en küçük örnek,
beklenen, gelen).

**KAPSAM:** `drivers/**`, `runtime/**` (yukarıdaki istisnalar dışında), `boot/**`, `test/ornekler/**`, `test/kullanici/**`, `tests/**`,
`test/*_harness.sh`, `Makefile`, `tools/kapi/**`, `tools/kosucu/**`, `tools/yuk/**`, `test/kapi_haritasi.d/**`, `test/olcum/**`,
`docs/drivers/**`, `belgeler/KEMGU_OS_*.md`, `otomasyon/chatgpt/**`, üretilen haritalar.
**Bu KAPSAM satırı `AGENTS.md` "İzin verilen alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı; Dalga 31-87 aynı düzenle yürüdü).
PR kapsam denetimini bu satıra göre yap ve draft PR'ı aç.** Kapsam DIŞI: fiziksel makine, G6, root/sudo, dış ağ, indirme.

## Çalışma biçimi
- Bölümler sırayla; her bölüm ayrı commit'ler + `docs/drivers/codex88_ilerleme.md` notu.
- Bölümler arası SEÇİCİ doğrulama: `make test_secili TABAN=<önceki bölümün son commit'i>` + bölümün kendi kapıları; tam takım KOŞMA.
- **TAM TAKIM YALNIZ BİR KEZ:** teslimden önce, `git merge origin/main` sonrasında.
- Yeni kapı KÖK `test_tumu`'ya bağlanır; `make calistir_kapi_kayit` doğrular. Windows: `$(EXE)`, UTF-8, CRLF.
- Python standart kitaplığı; yeni bağımlılık YOK.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga88`. Dal adını değiştirme, yeni dal açma, rebase,
  auto-merge, ready YOK.

## A. Konak yükü kapıyı kırmızı yapmasın (H5)
24.12 tam takımında (konak yükü 60–100, 20 çekirdek) ürün hatası olmadan şu yedi kapı düştü: `calistir_bm_x86_smp_kilit`,
`calistir_arm_zaman_orani`, `calistir_arm_mcs_ilerleme`, `calistir_bm_x86_ag_iki`, `calistir_tcp_coklu`, `calistir_dhcp_kira`,
`calistir_x86_surucu_ag`. Kayıtları: `/home/msyrt/Desktop/kg93/build/kosucu/run-*/yerel/make.log` (yalnız oku). Eskileri:
`calistir_bm_x86_tcp_kayip` (LOOP G50), `calistir_x86_usb_cikar_tak` (G56), `calistir_usb_yuk` ve benzerleri (G76), `calistir_arm_smp` (G90).
1. Her biri için kırmızının tam satırını ve kökünü yaz: konak saatine bağlı sınır mı, konuk saatine bağlı sınır mı, kâhinin okuma sırası mı,
   yoksa ürün hatası mı. Tahmin yazma; yükü kendin üret (`taskset` ile QEMU'yu ve bir meşgul döngüyü aynı çekirdeğe koy; en çok 2 QEMU).
2. Onarım kuralı: süre sınırını büyütmek ONARIM DEĞİLDİR. Kapı bir olayı bekler (seri satır, sayaç, durum); üst sınır yalnız asılmayı yakalar.
   Oran ölçen kapı konak zamanını değil konuk sayaçlarını (ya da `-icount`) kullanır. Konağın çaldığı süre ölçülebiliyorsa (KVM steal, vCPU
   iş parçacığının CPU süresi) sınır ona göre düzeltilir ve ham değer yazdırılır.
3. Kök ürün hatasıysa ürünü düzelt; kapıyı yumuşatma.
4. Kabul: her kapı 20 kez yük altında ve 5 kez boşta yeşil; sabotajı (kapının koruduğu davranışı boz) HÂLÂ KIRMIZI. Tabloyu ilerleme notuna yaz.
5. Birçok QEMU kapısı `kemgu` ve `codegen` için iki tur koşuyor; ikisi artık aynı ikili (LOOP G80). İkisinin baytı baytına aynı olduğunu ölç,
   tek tura indir, kazanılan süreyi yaz. İki farklı üretim yolunu (`--tahliye` gibi) ölçen turlara dokunma.

## B. Boş diske kurulum (H5)
6. C84-001: kurucu USB'den `kur nvme0 --evet` boş diskte ilk yazıda `BOLUM RET` alıyor, çünkü yazma izni yalnız doğrulanmış KEMGU bölümüne
   veriliyor. Sözleşme: diski ilk kez hazırlamak ayrı bir yetkidir; yalnız kullanıcı onayıyla, yalnız adı verilen diske, yalnız diskin boş
   olduğu (MBR/GPT yok, ilk ve son 1 MB sıfır) kurucu tarafından ölçüldükten sonra, yalnız kurulum süresince verilir. Bitince ya da hata
   olunca geri alınır; masaüstü, kabuk ve sistem çağrıları bu yetkiyi alamaz.
7. Dolu diskte bu yetki HİÇ verilmez (dalga 87'nin A bölümü "yalnız KEMGU bölümü" yolunu yapıyor; onun dosyalarını değiştirme).
8. C84-001'de sayılan kurulum senaryolarının hepsi olumlu beklentisiyle yeşil. Sabotaj: boşluk ölçümünü atla, yetkiyi geri alma → KIRMIZI.

## C. ARM ağ gönderiminde gerçek süre (H5, H7)
9. C84-004: `runtime/kem_virtio_net.kem` gönderimin tamamlanmasını 100.000.000 yoklama ile sınırlıyor; yavaş konakta sayı erken tükeniyor ve TCP
   bağlantısı kurulamıyor. **Bu dosya bu dalgada kapsam İÇİNDEDİR.** Sınırı mimari sayacıyla (süre) ver, beklerken kesme ya da bekleme
   komutu kullan; tükenince hata sayacı artsın ve paket yeniden denensin ya da çağırana açık hata dönsün. Aynı kalıbı (sabit sayıda yoklama)
   `drivers/` ve `runtime/`da ara; bulduklarının listesini çıkar, G6'da kullanılan sürücülerden (I219, NVMe, xHCI, AHCI) başlayarak düzelt.
10. Kabul: C84-004'teki 40 açılışlık deney aynı çekirdeğe bağlı QEMU ile hatasız; yalıtım gerekçesiyle konan çekirdek sabitlemesi kalkar.

## D. Açılış tanısının süresi (H5)
11. C84-002: ESP tanısı açıkken ilk isteme kadar süre 603 → 1174 ms. Aşamaları ayrı ölç (kayıt açma, tampon biriktirme, FAT ayırma, yazma, FLUSH).
    Kalıcılık sözleşmesini bozmadan yazmaları birleştir; hedef eş çift medyanında ≤ %5. Ulaşılamıyorsa hangi yazmanın neden zorunlu olduğunu göster.

## E. Teslim
12. `git merge origin/main`, varsa `origin/codex/dalga86` ve `87` → `codex88_ilerleme.md`, `codex88_bulgular.md`; draft PR.

## Ek havuz (yalnız 1–12 bittiyse)
1. LOOP G75'te sayılan, kök takıma bağlı olmayan `calistir_*` hedefleri: her biri koşar mı? Koşan ve değer katan `test_surucu_genis`e bağlanır,
   bayat olan gerekçesiyle kaldırılır.
2. LOOP G73: `calistir_x86_bolum_kesinti` KVM'de 83 sn, TCG'de 13 sn; nedeni ölç.
