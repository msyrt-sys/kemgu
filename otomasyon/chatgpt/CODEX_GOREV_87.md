# CODEX GÖREVİ 87 — Dolu diskte yalnız KEMGU bölümüne kurulum + Raspberry Pi imajında çok çekirdek + 24 saat kabul koşusunun provası

**1.0 ölçütü: A H5 · B H7 · C H5 ve H4** (`belgeler/KEMGU_1.0_Hedefi.md`, D-984). Ölçüte bağlanamayan fikir
`codex87_bulgular.md`'de "1.0 sonrası" başlığına yazılır, UYGULANMAZ.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 75 dakikada ilerlemezse `codex87_bulgular.md`'ye kısa not yazıp geç.

**DALGA TABANI:** `codex/dalga86`in son hâli (main'e girmek üzere). Claude aynı makinede derleyici üzerinde çalışır; tam takımlar kilitle
sıraya girer (`~/kemgu-bin/make` kilidi KENDİSİ alır, dışına ikinci `flock` SARMA). Teslimden önce `git merge origin/main`; rebase YOK.

**DOKUNMA:** `selfhost/`, `tohum/`, `stdlib/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`,
`test/check_korpus`, `test/cg_korpus`, `test/moduller`, `test/gomulu_korpus`, `test/altin`, `test/c_mirasi`, `test/lsp_korpus`,
`tools/altin/`, `tools/derleme/`, `tools/lsp/`, `tools/tohum/`, `tools/belge/`, `tests/derleyici/`, `belgeler/dil/**`,
`belgeler/KEMGU_1.0_Hedefi.md`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. Derleyici kusurunu DÜZELTME: **C87-xxx** (en küçük örnek,
beklenen, gelen).

**KAPSAM:** `drivers/**`, `runtime/**` (yukarıdaki istisnalar dışında), `boot/**`, `test/ornekler/**`, `test/kullanici/**`, `tests/**`,
`test/*_harness.sh`, `Makefile`, `tools/kapi/**`, `tools/kosucu/**`, `tools/yuk/**`, `test/kapi_haritasi.d/**`, `test/olcum/**`,
`docs/drivers/**`, `belgeler/KEMGU_OS_*.md`, `otomasyon/chatgpt/**`, üretilen haritalar.
**Bu KAPSAM satırı `AGENTS.md` "İzin verilen alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı; Dalga 31-86 aynı düzenle yürüdü).
PR kapsam denetimini bu satıra göre yap ve draft PR'ı aç.** Kapsam DIŞI: fiziksel makine, G6, root/sudo, dış ağ, indirme.

## Çalışma biçimi
- Bölümler sırayla; her bölüm ayrı commit'ler + `docs/drivers/codex87_ilerleme.md` notu.
- Bölümler arası SEÇİCİ doğrulama: `make test_secili TABAN=<önceki bölümün son commit'i>` + bölümün kendi kapıları; tam takım KOŞMA.
- **TAM TAKIM YALNIZ BİR KEZ:** teslimden önce, `git merge origin/main` sonrasında.
- Yeni kapı KÖK `test_tumu`'ya bağlanır; `make calistir_kapi_kayit` doğrular. Windows: `$(EXE)`, UTF-8, CRLF.
- Python standart kitaplığı; yeni bağımlılık YOK.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga87`. Dal adını değiştirme, yeni dal açma, rebase,
  auto-merge, ready YOK.

## A. Dolu diskte yalnız KEMGU bölümü (H5)
Bağlam: gerçek makinenin diskinde başka bir işletim sistemi var. KEMGU yalnız kendisine ayrılmış bölüme yazabilmeli. `drivers/disk/`
altındaki kurulum, bölüm ve kimlik kodu ile `calistir_kurulum_qemu`, `calistir_x86_bolum_kesinti` bugün ne yapıyor, ÖNCE oku ve ölç;
var olanı yeniden yazma. Hepsi `build/` altındaki imajlarda; gerçek disk YOK.
1. Sahne: NVMe ve AHCI'de GPT'li imaj; ESP + iki yabancı bölüm (rastgele içerikli) + boş alan. Kurulum yalnız boş alana KEMGU bölümü
   ekler. Kâhin (Python, imajı dışarıdan okur): yabancı bölümlerin SHA-256'sı ve GPT girdileri aynı; birincil ve yedek GPT'nin CRC'si
   geçerli; yeni girdi kimseyle çakışmıyor; ESP'deki yabancı dosyalar aynı.
2. Red yolları, her biri diskte SIFIR yazmayla: boş alan yok, bozuk birincil GPT, birincil ile yedek uyuşmuyor, MBR disk, 128 girdi dolu,
   onay verilmemiş. Her redde anlaşılır tek satır Türkçe ileti.
3. Çalışma sırasında: kabuk, masaüstü ve sistem çağrılarından KEMGU bölümü DIŞINA yazma denemesi reddedilir. Ret hem dönüş koduyla hem
   QEMU yazma iziyle (LBA aralığı) gösterilir. Sınırdaki son ve ilk LBA ayrıca denenir.
4. Kurulumun her FLUSH/FUA noktasında güç kesintisi: yeniden açılışta disk ya eski ya yeni düzende, yabancı bölümler hep aynı.
5. Kapılar kök takımda; sabotaj: LBA üst sınırını bir artır, yedek GPT yazımını atla, onay denetimini kaldır → her biri KIRMIZI.

## B. Raspberry Pi imajında çok çekirdek (H7)
Kabul ölçütü bir fiziksel kartta `smp_queue_arm` ve bariyer sabotajıdır. Bugün Pi imajı bakım kabuğuna açılıyor, ikincil çekirdekler
WFE'de bekliyor. Kart gelince beklenecek iş kalmasın.
6. `smp_queue_arm` deneyini Pi imajının kabuğuna komut olarak ekle (`kuyruk`): dört çekirdek, aynı kuyruk kodu (KOPYA YAZMA), sonuç
   tek satırda: tur sayısı, kayıp, yinelenen, sıra bozulması, süre. QEMU `raspi3b`de koşar.
7. Bariyersiz ikinci imaj derleme zamanı seçeneğiyle üretilir; ürün imajına girmez ve açılışta kendini belli eder. QEMU TCG zayıf bellek
   sıralamasını modellemez, yani QEMU'da yeşil kalması BEKLENİR; bunu kanıt diye yazma. QEMU kapısı yalnız iki imajın farkının tam olarak
   bariyer komutları olduğunu (nesne dökümü) ve deneyin koştuğunu denetler.
8. `belgeler/ARM64_Fiziksel_Donanim_Kontrol_Listesi.md` ve `belgeler/KEMGU_Raspberry_Pi.md`: SD kart hazırlığından sonucu okumaya kadar komut
   komut adımlar, seri ayarları, beklenen çıktı, sonuç tablosunun boş biçimi. Konakta koşan komutları kapıda gerçekten koştur;
   karta yazma komutu yalnız belgede kalır ve aygıt adını kullanıcı doldurur.

## C. 24 saat kabul koşusunun provası (H5, H4)
9. Gerçek makinede koşulacak 24 saatlik deneyin aracı: `tools/yuk/` ve `tools/kosucu/` içindekileri genişlet, yeni çatı kurma. İş yükü: SSH
   oturumu, HTTPS, dosya yazma/okuma/silme, süreç aç/kapat, masaüstü turu; her dakika bir satır JSONL (çekirdek yığını, boş çerçeve, açık
   tanıtıcı, TCP yuvası, sürecin CPU'su).
10. Karar kuralı araçta: ilk saat ısınma sayılır; sonrasında eğilim, örnekleme gürültüsüyle birlikte hesaplanır ve sınırı araç kendi
   deneyinden türetir. Yapay kayıtla iki yönü de göster: turda 64 bayt sızdıran kayıt KIRMIZI, sızdırmayan gürültülü kayıt YEŞİL.
11. Kesilen koşu kaldığı yerden sürer, ya da baştan başladığını açıkça yazar. Konuk yeniden açıldıysa sonuç KIRMIZI'dır.
12. QEMU'da 2 saatlik gerçek koşu; 10 dakikalık kısa sürüm kök takıma girmez, `test_secili` haritasına bağlanır. Kök takıma yalnız
   10. maddedeki yapay kayıt sınaması girer (≤ 5 sn).

## D. Teslim
13. `git merge origin/main` → `## Son tam takım`; `codex87_ilerleme.md`, `codex87_bulgular.md` (C87-xxx önem sırasıyla; "1.0 sonrası";
   önerilen LOOP metni); draft PR. Kök takıma eklenen toplam süre ≤ 4 dk.

## Ek havuz (yalnız 1–13 bittiyse)
1. `dalga39-https-olcum`: birleşik koşuda bir kez görülen ARM TCP bağlantı hatası (dalga 84 bulgusu). 50 bağımsız açılışta oran ve paket kaydı.
2. ESP tanısı açıkken ilk isteme kadar süre: aşama kayıtları, donanım raporu ve son günlük yazısı ayrı ayrı.
