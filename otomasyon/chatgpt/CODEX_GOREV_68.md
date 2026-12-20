# CODEX GÖREVİ 68 — Kararlılık ve kalıcılık: diske kurulum, çökme günlüğü, uzun süre çalışma, ağ sağlamlığı

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı). İlgili mevcut altyapı:
çekirdek yuvaları A/B (`boot/efi/stub.c` `cekirdek_yuvasi=`), imzalı güncelleme (`drivers/disk/guncelleme.kem`,
`tools/g6/imaj.py`), NVMe/AHCI/FAT32/ext2 sürücüleri, kabuk `donanim rapor`.

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Kullanıcının "bitti"
ölçütüne doğru: KEMGU gerçek bir makinede (HP G6, klavyesiz, seri konsollu) kendi başına kurulabilmeli, çökerse nedenini
bir sonraki açılışta söyleyebilmeli, günlerce açık kalabilmeli ve ağ kesintilerinden kendiliğinden toparlanabilmelidir.
Bu dalga YALNIZ QEMU'da sınanır; gerçek G6'nın NVMe'si şu an Linux koşucusudur — kurulum kodu hiçbir gerçek diske
YAZMAZ, kâhinler QEMU disk imajlarıyla çalışır.

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 68 dakikada ilerlemezse `codex68_bulgular.md`'ye kısa not yazıp geç.

**DALGA TABANI:** Bu dal dalga 67 dalının (`afcde1d2d89902b6426266f52b0d33e62651fbf4`) üstünde başlar (dalga 67 PR'ı main'e henüz girmemiş olabilir). **Dalga 66 (Gizli Hat) AYNI ANDA ayrı bir Codex
oturumunda çalışıyor** (paralel deneme): onun alanına DOKUNMA — `drivers/kripto/**`, `drivers/ag/tls_*`, `drivers/ag/ssh_*`,
`drivers/ag/gizli*`, `tests/**/gizli*`, `tools/gizli/**`. Kabuk dosyalarında (`test/ornekler/kem_os_*kabuk*.kem`) değişikliği
küçük ve yerel tut (çakışmayı azaltmak için yeni komutları ayrı işlevlere koy). Tam takımlar Spark'ta bir kilitle sıraya girer:
`make ... test_tumu_olcum` diğer takım bitene kadar BEKLEYEBİLİR — bu normaldir, iptal etme. Teslimden (son tam takımdan)
önce `git merge origin/main` yap; rebase YOK.

**DOKUNMA (Claude G6 üzerinde çalışıyor, çakışır):** `drivers/usb/**`, `drivers/ag/i219.kem`, `tests/drivers/ag/i219*`,
`runtime/mimari/x86_68/kem_acpi_uefi.kem`, `test/ornekler/kem_os_x86_blok_ortak.kem`; `test/ornekler/kem_os_x86_kabuk.kem`
içinde USB klavye döngüsü (`bh_gonder(x,xb,indeks,0)` çağrısının olduğu blok), `kb_usb_bozuk` ve `ag_i219_*` işlevleri.
Bulgu varsa yalnız `codex68_bulgular.md`'ye yaz.
**İNDİRME YOK:** dış test korpusu ve font İNDİRİLMEZ; depodaki mevcut yazı tipi kullanılır. Ağ sınamaları yalnız 127.0.0.1
üzerindeki yerel test sunucularıyla; gerçek internete bağlanma YOK.

**Kâhin kuralı:** Görsel özellikler QMP `screendump` ile piksel düzeyinde, beklenen görüntü Python'da aynı kurallardan
ÜRETİLEREK doğrulanır. Disk/ESP içerikleri konakta imaj okunarak, ağ davranışı 127.0.0.1 üzerinde dinleyen yerel test
sunucularıyla doğrulanır. İki derleyici aynı sonuç.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`, `otomasyon/chatgpt/**`, `Makefile`,
`test/kapi_haritasi.tsv`. **Bu KAPSAM satırı `AGENTS.md` "İzin verilen alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı;
Dalga 31-66 aynı kapsamla birleştirildi). PR kapsam denetimini bu satıra göre yap ve draft PR'ı aç.** Kapsam DIŞI: derleyici
(`src/`, `selfhost/`, `stdlib/`, `runtime/kdl_runtime*.c` — kusuru `codex68_bulgular.md`'ye **C68-xxx**, en küçük tekrar
üretimi + C/self çıktısı), derleyici fikstürleri (`test/check_korpus`, `test/cg_korpus`, `test/moduller`), `LOOP.md`,
`DECISIONS_LOG.md`, `CLAUDE.md`, fiziksel makine, root/sudo, dış ağ, gerçek aygıtlar, kullanıcının `~/.ssh`'i.
**`runtime/kem_heap.kem` ve `runtime/kem_tahliye.kem`'e DOKUNMA.** **Derleme belleği:** `calistir_derleme_olcum`
tavanlarını YÜKSELTME. SSH anahtar/kimlik dosyalarıyla ilgili işlere ve SSH kimliği üreten eski sürücü hedeflerine
(Intel e1000e/igb, RTL8139, `dalga45-bellek-kisa`, `dalga46-kabuk-yuk`) GİRME. Makine kodu dökümü (objdump, onaltılık
döküm) çıktısını oturuma yapıştırma; gerekiyorsa `build/` altına dosyaya yaz ve yalnız özetini kullan.

## Çalışma biçimi — YENİ TAKIM KURALI (kullanıcı onaylı, 19.12; önceki dalgaların "her 5 bölümde tam takım"ının YERİNE)
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi + ayrı commit + `docs/drivers/codex68_ilerleme.md` notu.
- **Bölümler arası doğrulama = SEÇİCİ, tam takım DEĞİL:** her bölüm commit'inden sonra
  `make test_secili TABAN=<bir önceki bölümün son commit'i>` + bölümün kendi kapıları (`make -f tests/drivers/Makefile.drivers
  test-dalga68` vb.). Seçici "eşlenmeyen dosya" yüzünden `test_tumu` seçerse tam takım KOŞMA: yeni dosyaları
  `test/kapi_haritasi.tsv`'ye doğru kapılarla ekle (`python3 tools/kapi/kapi_haritasi.py --yaz`), seçiciyi yeniden koş.
  Notta seçilen kapı sayısını ve rc'yi yaz.
- **TAM TAKIM BU DALGADA YALNIZ İKİ KEZ:** (1) 10. bölümden hemen sonra `## Ara tam takım 10`; (2) teslimden önce,
  `git merge origin/main` sonrasında `## Son tam takım`. İkinci onay takımını entegrasyon betiği koşar — "iki ardışık
  yeşil tam takım" ARTIK İSTENMEZ. Kırmızı tam takımdan sonra: kırmızı kapıları tek başına düzelt/koş, sonra BİR tam takım
  daha (bu durumda üçüncü takım serbesttir). Aynı anda birden fazla tam takım koşma. Takımdan önce `build/*.??????`,
  `build/kemgu-py.*` ve `__pycache__` temizlenir (`rm -rf`).
- POZİTİF + NEGATİF şekil + mutasyon denetimi; iki derleyici aynı sonuç; aralıklı kırmızıyı tek başına 3× koş.
- Görsel bölümlerde örnek ekran görüntüsü `docs/drivers/dalga56_ekranlar/NN_ad.png` (belgeleme için, kâhin girdisi değil).
- Yeni komut/kısayol eklediğinde kullanıcı kılavuzu ve yardım aynı commit'te güncellenir.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga68`. Dal adını değiştirme, yeni dal açma, yeniden
  kurma (rebase) yapma. Auto-merge açma, ready yapma.

## A. Diske kurulum
1. Kabuk `kur <disk>`: GPT (koruyucu MBR), ESP (FAT32, KEMGU.EFI + imza + AYAR.TXT), KEMGU veri bölümü; hedef disk
   AÇIKÇA onay ister (`kur nvme0 --evet`), açılış diskine/bağlı bölüme kurmayı REDDEDER; kesinti benzetimi (yarıda kalan
   kurulum ESP'yi geçersiz bırakmaz: önce geçici dosya, sonra ad değiştirme).
2. Kurulu diskten açılış kâhini (QEMU NVMe imajı, USB'siz), A/B yuvasıyla güncelleme ve bozuk yuvadan geri dönüş.
3. `kur dogrula`: kurulu dosyaların imza ve sağlama denetimi.

## B. Çökme günlüğü
4. Panik/istisna anında son N KiB çekirdek günlüğünü ve yazmaç dökümünü önceden ayrılmış bir ESP dosyasına (ya da
   ayrılmış sektörlere) güvenle yazma; bir sonraki açılışta `KABUK UYARI önceki açılış çöktü: ...` + `cokme rapor`.
   Kâhin: kasıtlı panik → yeniden açılış → rapor eşleşir. Yazım başarısızsa ikinci kez paniğe girmez.
5. Gözetim zamanlayıcısı (watchdog) tasarımı: kabuk donarsa (zaman dilimi ilerlemiyor) tanı + yeniden başlatma; QEMU
   `i6300esb` ya da yazılım gözetçisi; kâhinli.

## C. Uzun süre çalışma
6. Dayanıklılık kâhini (`calistir_bm_x86_dayaniklilik`, takımda ≤ 5 dk): binlerce komut, süreç başlat/bitir, dosya
   yaz/sil, ağ istekleri döngüsü; heap, sayfa, dosya tanıtıcı, soket sayıları başlangıçla aynı (sızıntı yok). Takım
   dışı uzun sürüm (`make dayaniklilik_uzun SURE=...`).
7. `sistem durum`: çalışma süresi, bellek (boş/kullanılan/en yüksek), süreç sayısı, ağ sayaçları, son çökme.
8. Saat kayması: uzun çalışmada TSC/HPET/RTC tutarlılığı, NTP olmadan RTC'ye göre düzeltme tanısı.

**→ 8. bölümden sonra: `## Ara tam takım 10` (bu dalganın TEK ara tam takımı).**

## D. Ağ sağlamlığı (e1000/virtio; `drivers/ag/i219.kem` ve dalga 66 alanı HARİÇ)
9. DHCP kira yenileme (T1/T2), kira süresi dolunca adres bırakma, sunucu yokken geri çekilme (backoff).
10. Bağlantı kopması/geri gelmesi (QEMU `set_link off/on`): arayüz durumu, DHCP yeniden, açık TCP oturumlarının
    hatayla kapanması, `ag durum` çıktısı; DNS önbellek süreleri.
11. TCP keepalive ve yarı açık bağlantı tespiti.

## E. Teslim
12. Belgeler `belgeler/KEMGU_Kurulum.md`, `belgeler/Kararlilik.md`; G6 için gelecekteki kurulum adımları (ayrı disk
    gerekir — yalnız belge). `git merge origin/main` → `## Son tam takım` (yeşil); `codex68_ilerleme.md`,
    `codex68_bulgular.md`; draft PR.

## Ek havuz
1. Kurulu sistemde kullanıcı hesabı ve parola değiştirme (mevcut `kullanici.kem`) kalıcılığı.
2. Günlük dönüşümü (log rotation) ve disk doluluğu tanısı.
