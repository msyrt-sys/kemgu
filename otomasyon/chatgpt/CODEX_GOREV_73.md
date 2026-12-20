# CODEX GÖREVİ 73 — Ağdan açılışta RAM diski + Gizli Hat'ın RAM'de çalışması (G6 ↔ Spark denemesinin önkoşulu)

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 58 (PXE:
`tests/drivers/uart/dalga58_pxe.py`), Dalga 66 (Gizli Hat: `belgeler/Gizli_Hat.md`, `docs/drivers/g6_dalga66_sinama.md`).

**Bağlam (ÖLÇÜLDÜ, G6 gerçek donanım günlüğü 20.12):** G6 (HP EliteDesk 800 G6) KEMGU'yu ağdan açıyor: dnsmasq
TFTP → imzalı `KEMGU.EFI` (`boot/efi/stub.c` + `boot/efi/ag.kem`, `-DKEMGU_PXE_IMZALI`) → imzalı `KEMGU.KGU` (KEMUPD2,
`tools/g6/imaj.py` → `paketle(anahtar,'x86_64',surum,elf,[],…)`). Açılış günlüğü:
```
ramdisk yok
UYARI acilis bolumu belirsiz; tum bolumler salt okunur
DISK nvme0   (Linux kurulu; KEMGU'nun yazması YASAK)
DISK usb0    BOLUM /diskler/usb0p1 2048 131072   (64 MiB ESP; kullanıcının belleği — yazılmaz)
```
Gizli Hat'ın x86 tarafı `/gizli`'yi USB VERİ bölümüne (`d.veri`) çakılı arıyor (`gizli_uret`, `gizli_cift_yaz`, defter
ve `hat.psk` okuma) → G6'da OTP/PSK hiç çalışamıyor. `kd_ramdisk_kur` yalnız kök bölümdeki `/ramdisk.img`'i biliyor;
ağdan açılışta kök bölüm yok.

**Hedef:** (1) Ağdan açılışta imzalı bir RAM diski, (2) Gizli Hat'ın kökü RAM diskinde olabilsin, (3) her şey QEMU
PXE kâhiniyle kanıtlansın; Claude sonra G6 ↔ Spark gerçek denemesini koşar. **G6'nın iç diskine ve USB belleğine
YAZMA YOK** — bu dalganın hiçbir kodu fiziksel bir diske yazmamalı (kâhinle sına: QEMU'da NVMe/USB imajlarının karması
açılış öncesi/sonrası değişmez).

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 73 dakikada ilerlemezse `codex73_bulgular.md`'ye kısa not yazıp geç.
Spark'taki canlı PXE kurulumuna (`~/kemgu-pxe/`, dnsmasq, `~/g6_*.sh`, `~/.config/kemgu/`) DOKUNMA; yalnız depodaki
araçlar + belge. Gerçek imza anahtarı kullanılmaz: sınamalarda geçici test anahtarı üret.

**DALGA TABANI:** Bu dal dalga 71 dalının (`efc6c6b6f28ad5faaee7c3a46e2e73d17ddece78`) üstünde başlar; o dalganın PR'ı main'e henüz girmemiş
olabilir — beklenen durum. **Dalga 72 AYNI ANDA ayrı bir Codex oturumunda çalışıyor** (paralel). Paralel dalgaların
alanları: dalga 71 = paralel geliştirme altyapısı (`tests/drivers/Makefile.drivers` ve `test/kapi_haritasi.tsv`'yi
`tests/drivers/mk/` ve `test/kapi_haritasi.d/`'ye TAŞIYOR, `tools/kapi/**`, `.gitattributes`, HDA bağlama); dalga 72 =
sözdizimi grameri/editör (`tools/editor/**`, `tools/linguist/**`, `tests/editor/**`, `belgeler/Linguist_Basvurusu.md`).
O ALANLARA DOKUNMA. Kapını ve kapı haritası satırlarını, dalga 71 dalı tabanda YOKSA kök `Makefile`'ın SONUNA ve
`test/kapi_haritasi.tsv`'nin SONUNA tek blok olarak; dalga 71'in `mk/` + `kapi_haritasi.d/` düzeni tabanda VARSA o düzende
ekle. Tam takımlar Spark'ta kilitle sıraya girer; bekleme normaldir. Teslimden (son tam takımdan) önce `git merge
origin/main`; rebase YOK.

**DOKUNMA (Claude G6 üzerinde çalışıyor, çakışır):** `drivers/usb/**`, `drivers/ag/i219.kem`, `tests/drivers/ag/i219*`,
`runtime/mimari/x86_64/kem_acpi_uefi.kem`, `test/ornekler/kem_os_x86_blok_ortak.kem`; `test/ornekler/kem_os_x86_kabuk.kem`
içinde USB klavye döngüsü (`bh_gonder(x,xb,indeks,0)` çağrısının olduğu blok), `kb_usb_bozuk` ve `ag_i219_*` işlevleri.
Bulgu varsa yalnız `codex73_bulgular.md`'ye yaz.
**İNDİRME YOK:** dış test korpusu ve font İNDİRİLMEZ; depodaki mevcut yazı tipi kullanılır. Ağ sınamaları yalnız 127.0.0.1
üzerindeki yerel test sunucularıyla; gerçek internete bağlanma YOK.

**Kâhin kuralı:** Görsel özellikler QMP `screendump` ile piksel düzeyinde, beklenen görüntü Python'da aynı kurallardan
ÜRETİLEREK doğrulanır. Disk/ESP içerikleri konakta imaj okunarak, ağ davranışı 127.0.0.1 üzerinde dinleyen yerel test
sunucularıyla doğrulanır. İki derleyici aynı sonuç.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`, `otomasyon/chatgpt/**`, `Makefile`,
`test/kapi_haritasi.tsv`. **Bu KAPSAM satırı `AGENTS.md` "İzin verilen alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı;
Dalga 31-66 aynı kapsamla birleştirildi). PR kapsam denetimini bu satıra göre yap ve draft PR'ı aç.** Kapsam DIŞI: derleyici
(`src/`, `selfhost/`, `stdlib/`, `runtime/kdl_runtime*.c` — kusuru `codex73_bulgular.md`'ye **C73-xxx**, en küçük tekrar
üretimi + C/self çıktısı), derleyici fikstürleri (`test/check_korpus`, `test/cg_korpus`, `test/moduller`), `LOOP.md`,
`DECISIONS_LOG.md`, `CLAUDE.md`, fiziksel makine, root/sudo, dış ağ, gerçek aygıtlar, kullanıcının `~/.ssh`'i.
**`runtime/kem_heap.kem` ve `runtime/kem_tahliye.kem`'e DOKUNMA.** **Derleme belleği:** `calistir_derleme_olcum`
tavanlarını YÜKSELTME. SSH anahtar/kimlik dosyalarıyla ilgili işlere ve SSH kimliği üreten eski sürücü hedeflerine
(Intel e1000e/igb, RTL8139, `dalga45-bellek-kisa`, `dalga46-kabuk-yuk`) GİRME. Makine kodu dökümü (objdump, onaltılık
döküm) çıktısını oturuma yapıştırma; gerekiyorsa `build/` altına dosyaya yaz ve yalnız özetini kullan.

## Çalışma biçimi — YENİ TAKIM KURALI (kullanıcı onaylı, 19.12; önceki dalgaların "her 5 bölümde tam takım"ının YERİNE)
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi + ayrı commit + `docs/drivers/codex73_ilerleme.md` notu.
- **Bölümler arası doğrulama = SEÇİCİ, tam takım DEĞİL:** her bölüm commit'inden sonra
  `make test_secili TABAN=<bir önceki bölümün son commit'i>` + bölümün kendi kapıları (`make -f tests/drivers/Makefile.drivers
  test-dalga73` vb.). Seçici "eşlenmeyen dosya" yüzünden `test_tumu` seçerse tam takım KOŞMA: yeni dosyaları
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
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga73`. Dal adını değiştirme, yeni dal açma, yeniden
  kurma (rebase) yapma. Auto-merge açma, ready yapma.

## A. Ağdan RAM diski
1. Ölçüm: KEMUPD2 paket biçimi (`paketle`'nin ek dosya listesi `[]` ne taşıyabiliyor?), `stub.c`/`ag.kem` TFTP yükleme
   zinciri, çekirdeğin önyükleyiciden aldığı bilgi (UEFI bellek haritası, yükleme bilgisi), mevcut `/ram` ve
   `kd_ramdisk_*` yolları, boyut sınırları. Sonuç `codex73_ilerleme.md`'ye.
2. Tasarım + uygulama (en küçük güvenli yol seç, gerekçesini yaz): ramdisk imajı (FAT32, `tools/g6/ramdisk.py` üretir)
   imzalı pakete ek olarak girer YA DA ayrı imzalı `KEMGU.RD` olarak TFTP'den gelir; **imza doğrulanmadan bağlanmaz**
   (bozuk/imzasız/eski sürüm → `RAMDISK RED <neden>`, açılış sürer, ramdisk yok). Çekirdek onu `/ram` (ya da
   belgelenen bir yol) altına YAZILABİLİR bağlar. `tools/g6/imaj.py`'ye `--ramdisk <dizin|imaj>` seçeneği.
3. Açılış günlüğü: `RAMDISK ag <bayt> imzali` + bağlama satırı; `donanim rapor`/`sistem durum` (varsa) ramdiski gösterir.
4. QEMU PXE kâhini (dalga 58 PXE altyapısını genişlet): imzalı ramdisk → bağlı, yazılabilir, dosya oku/yaz/yeniden oku;
   imzasız, bozuk karma, yanlış anahtar, eski sürüm → RED ve açılış sürer; fiziksel disk imajlarının karması değişmez.
   İki derleyici. Sabotaj: imza denetimi atlanırsa kırmızı.

**→ 4. bölümden sonra: `## Ara tam takım 10` (bu dalganın TEK ara tam takımı).**

## B. Gizli Hat'ın kökü
5. Gizli Hat kök dizini seçilebilir: `gizli kok </ram/gizli | usb>` (varsayılan bugünkü davranış: USB veri bölümü;
   USB veri bölümü yoksa ve yazılabilir ramdisk varsa RAM'e düşme YOK — açık komut gerekir). Defter, `hat.psk`,
   `mesaj.txt`, `alindi.bin`, imleç dosyası seçilen kökte. `gizli durum` kökü ve kalıcılığı gösterir.
6. **OTP güvenlik kuralı korunur:** imleç kullanımdan ÖNCE ilerler ve diske (RAM) yazılır. RAM kökünde imleç YENİDEN
   AÇILIŞTA KAYBOLUR → aynı defterin yeniden kullanımı = anahtar tekrarı. Bu yüzden: RAM kökünde `gizli sec otp` açık
   uyarı basar (`GIZLI UYARI RAM kok: imlec kalici degil; defteri bu oturumdan sonra SIL`) ve defter dosyasında bir
   "oturum mührü" tutulur: aynı defter RAM'den ikinci kez (ör. aynı ramdisk imajı yeniden açılışta) seçilirse `RED
   defter yeniden kullanimi` (mühür imajın içinde, imaj değişmeden yeniden gelirse yakalanmalı — tasarımı belgele;
   yakalanamayan durum varsa açıkça yaz). PSK kipi RAM'de uyarısız çalışabilir (oturum anahtarı her seferinde yeni).
7. Ramdisk'e test defteri/PSK koymak için konak aracı: `tools/g6/gizli_ramdisk.py` (konakta `defter_uret.py` ile çift
   üretir, A tarafını ramdisk dizinine, B tarafını ayrı çıktıya koyar; çiftin "tek kullanımlık" olduğunu dosyada işaretler).
8. Kâhinler (QEMU): PXE ile açılan x86 KEMGU (A, RAM kök) ↔ ARM64 QEMU KEMGU (B, normal FAT kök) arasında OTP ileti +
   1 MiB dosya ve PSK turu, `g6_dalga66_sinama.md` beklenen satırlarıyla; RAM kökte yeniden açılış → defter yeniden
   kullanımı reddi; uyarı satırı var. Sabotaj: mühür denetimi kapatılırsa kırmızı.

## C. G6 deneme planı
9. `docs/drivers/g6_dalga73_sinama.md`: Claude'un G6 ↔ Spark denemesi için adım adım (konakta ramdisk + çift üretimi,
   `imaj.py --ramdisk`, PXE yayın, G6 komutları SOL üzerinden — klavye yok, yalnız seri konsol; Spark ARM QEMU
   `hostfwd=udp:10.57.0.1:6600-:6600`; G6 adresi 10.57.0.12 (DHCP, ölçüldü); beklenen satırlar; deneme sonrası defterin
   iki uçta da silinmesi). Fiziksel komutları ÇALIŞTIRMA.

## D. Teslim
10. `git merge origin/main` → `## Son tam takım` (yeşil); `codex73_ilerleme.md`, `codex73_bulgular.md`; draft PR.

## Ek havuz
1. Ramdisk'i ağdan sonradan yenileme (`ram yenile`, imzalı) — yalnız tasarım + kâhin.
2. ARM64 (Pi/QEMU virt) için aynı RAM kök seçeneği.
