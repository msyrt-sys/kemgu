# CODEX GÖREVİ 63 — Masaüstü hedefi 26. adım: G6 gerçek donanım uyumu (64 bit yüksek BAR, HDA cAVS, AHCI boş port) + okuyucu T5

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 18 (test altyapısı),
Dalga 40 (`belgeler/Test_Kosucu.md`). Onaylayıcı tam takım YALNIZ Spark'ta: `make -k -j10 --output-sync=target test_tumu_olcum`.

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Gerçek test makinesi
HP EliteDesk 800 G6 (Comet Lake, i5-10500T). Claude, G6'ya Linux kurdu ve KEMGU'nun G6'da başaramadığı aygıtları Linux'ta
OKUYARAK ölçtü (aşağıdaki veriler gerçek donanımdandır; kâhinler QEMU'dadır — fiziksel makineye ERİŞİM YOK, Claude sınar):

- **HDA (00:1f.3, 8086:06c8 "Comet Lake PCH cAVS"):** Linux `snd_hda_intel` (SOF değil, eski HDA kipi) bağlanıyor. **BAR0 =
  0x40_0010_0000 (64 bit, 16 KiB) — 4 GiB'in ÇOK üstünde**; BAR4 = 0x40_0000_0000 (1 MiB, DSP). PCI kök penceresi
  [0x40_0000_0000–0x7f_ffff_ffff]. MSI var (cap 0x60), PM cap 0x50. Kodekler: adres 0 Realtek ALC897 (0x10ec0897),
  adres 2 Intel Kabylake HDMI (0x8086280b; i915 güç kuyusu olmadan yanıt vermeyebilir). KEMGU'da: `HDA aygit bulunamadi`,
  `HDA DMA durdurulamadi`, `PCI_BAG 251 başlatılamadı HDA halkaları kurulamadı`.
- **AHCI (00:17.0, 8086:06d2):** 1 port uygulanmış, portta disk YOK — Linux `ata1: SATA link down (SStatus 4 SControl 300)`.
  KEMGU'da `KABUK HATA ahci PxSSTS zaman asimi` — bu bir HATA değil, "bağlı disk yok" durumudur.
- **I219 (00:1f.6):** Claude çözdü (TCTL ayrılmış-1 bitleri) — DOKUNMA.
- Açılışta yeni bir satır: `TAHSIS PANIK 1114112 32768` (NVMe artık 1 GiB ESP + 237 GiB ext4 içeriyor; önceden NTFS/Windows).

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 63 dakikada ilerlemezse `codex63_bulgular.md`'ye kısa not yazıp geç.

**DALGA TABANI:** Bu dal, dalga 62 dalının (`4700f9ab17e1dd627926b7e20e7640d99223349a`) üstünde başlar; dalga 62 PR'ı henüz main'e birleşmemiş olabilir —
bu BEKLENEN durumdur (dalgalar üst üste bindiriliyor). Teslimden (son tam takımdan) önce `git merge origin/main` yap;
rebase YOK.

**DOKUNMA (Claude G6 üzerinde çalışıyor, çakışır):** `drivers/usb/**`, `drivers/ag/i219.kem`, `tests/drivers/ag/i219*`,
`runtime/mimari/x86_64/kem_acpi_uefi.kem`, `test/ornekler/kem_os_x86_blok_ortak.kem`; `test/ornekler/kem_os_x86_kabuk.kem`
içinde USB klavye döngüsü (`bh_gonder(x,xb,indeks,0)` çağrısının olduğu blok), `kb_usb_bozuk` ve `ag_i219_*` işlevleri.
Bulgu varsa yalnız `codex63_bulgular.md`'ye yaz.
**İNDİRME YOK:** dış test korpusu ve font İNDİRİLMEZ; depodaki mevcut yazı tipi kullanılır. Ağ sınamaları yalnız 127.0.0.1
üzerindeki yerel test sunucularıyla; gerçek internete bağlanma YOK.

**Kâhin kuralı:** Görsel özellikler QMP `screendump` ile piksel düzeyinde, beklenen görüntü Python'da aynı kurallardan
ÜRETİLEREK doğrulanır. Disk/ESP içerikleri konakta imaj okunarak, ağ davranışı 127.0.0.1 üzerinde dinleyen yerel test
sunucularıyla doğrulanır. İki derleyici aynı sonuç.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`, `otomasyon/chatgpt/**`, `Makefile`,
`test/kapi_haritasi.tsv`. **Bu KAPSAM satırı `AGENTS.md` "İzin verilen alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı;
Dalga 31-62 aynı kapsamla birleştirildi). PR kapsam denetimini bu satıra göre yap ve draft PR'ı aç.** Kapsam DIŞI: derleyici
(`src/`, `selfhost/`, `stdlib/`, `runtime/kdl_runtime*.c` — kusuru `codex63_bulgular.md`'ye **C63-xxx**, en küçük tekrar
üretimi + C/self çıktısı), derleyici fikstürleri (`test/check_korpus`, `test/cg_korpus`, `test/moduller`), `LOOP.md`,
`DECISIONS_LOG.md`, `CLAUDE.md`, fiziksel makine, root/sudo, dış ağ, gerçek aygıtlar, kullanıcının `~/.ssh`'i.
**`runtime/kem_heap.kem` ve `runtime/kem_tahliye.kem`'e DOKUNMA.** **Derleme belleği:** `calistir_derleme_olcum`
tavanlarını YÜKSELTME. SSH anahtar/kimlik dosyalarıyla ilgili işlere ve SSH kimliği üreten eski sürücü hedeflerine
(Intel e1000e/igb, RTL8139, `dalga45-bellek-kisa`, `dalga46-kabuk-yuk`) GİRME. Makine kodu dökümü (objdump, onaltılık
döküm) çıktısını oturuma yapıştırma; gerekiyorsa `build/` altına dosyaya yaz ve yalnız özetini kullan.

## Çalışma biçimi — YENİ TAKIM KURALI (kullanıcı onaylı, 19.12; önceki dalgaların "her 5 bölümde tam takım"ının YERİNE)
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi + ayrı commit + `docs/drivers/codex63_ilerleme.md` notu.
- **Bölümler arası doğrulama = SEÇİCİ, tam takım DEĞİL:** her bölüm commit'inden sonra
  `make test_secili TABAN=<bir önceki bölümün son commit'i>` + bölümün kendi kapıları (`make -f tests/drivers/Makefile.drivers
  test-dalga63` vb.). Seçici "eşlenmeyen dosya" yüzünden `test_tumu` seçerse tam takım KOŞMA: yeni dosyaları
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
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga63`. Dal adını değiştirme, yeni dal açma, yeniden
  kurma (rebase) yapma. Auto-merge açma, ready yapma.

## A. 64 bit yüksek BAR ve PCI (ÖNCE BU)
1. 4 GiB üstündeki 64 bit BAR'ların (x86_64 UEFI çekirdeği) sayfa tablosuna eşlenmesi: MMIO eşleme yolunu bul, yüksek BAR'ı
   önbelleksiz (UC) eşle, eşlenemeyen BAR'ı görünür tanıyla reddet (sessiz 0 okuma YOK). QEMU: `-device intel-hda` ve bir
   NVMe/e1000'i `pci-bridge`/`pcie-root-port` arkasında 64 bit pref/non-pref BAR'ı 4 GiB üstüne yerleşecek biçimde başlat
   (q35 + `-global` / yüksek MMIO penceresi); kâhin: aygıt kayıtları okunuyor ve sürücü bağlanıyor. ARM64 eşleme yolu aynı
   soruya aynı yanıtı vermeli (yüksek BAR testi ARM `virt` yüksek PCIe MMIO ile).
2. PCI BAR boyutlandırma ve 64 bit BAR çiftinin (alt+üst) okunması — eksik/yanlış birleştirme varsa düzelt; negatif şekil:
   üst yarısı bozuk BAR → tanı.
3. `donanim rapor` çıktısına BAR adresi ve "yüksek/eşlendi" durumu; kılavuz güncel.

## B. HDA cAVS (Skylake+) başlatma
4. `snd_hda_intel` AZX_DCAPS_INTEL_SKYLAKE davranışının KEMGU karşılığı (ÖNCE belgele, sonra uygula): GCTL.CRST zamanlaması,
   STATESTS ile kodek keşfi, CORB/RIRB ve DMA durdurmada bekleme sınırları, snoop/TCSEL ayarları. Her adımın Linux
   kaynağındaki karşılığını `belgeler/HDA_cAVS.md`'ye yaz (kod KOPYALAMA, davranışı tarif et).
5. "HDA DMA durdurulamadi": akış durdurma (SDnCTL.RUN=0 → okuma onayı) zaman aşımında aygıtı terk etmek yerine akışı
   sıfırla (SRST) ve sürdür; QEMU'da sabotajlı akış ile kâhin.
6. Kodek keşfi: STATESTS'te görünen ama yanıt vermeyen kodek (HDMI, adres 2) diğerini engellemesin; analog kodek (ALC897
   benzeri, QEMU `hda-duplex`) ile çıkış yolu seçimi. G6 için `ses rapor` satırı: kodek adresleri, satıcı kimlikleri, yanıt.
7. G6'da sınanacak tanı: başlatmanın her aşaması tek satır `HDA_ADIM n ...` (Claude SOL'dan okuyacak). Ses ÇALMA kapısı yok
   (fiziksel); QEMU'da `-audiodev wav` ile dalga dosyası kâhini.

## C. AHCI ve blok
8. Port durumu semantiği: PxSSTS.DET 0/4 → "disk yok" (HATA değil, `AHCI port N bos` bilgisi), DET 1 → bağlantı kuruluyor
   (sınırlı bekleme), DET 3 → aygıt; yalnız gerçek zaman aşımı HATA. QEMU `ich9-ahci` sürücüsüz port kâhini + sabotaj.
9. `TAHSIS PANIK 1114112 32768` yeniden üretimi: QEMU'da NVMe'ye 1 GiB ESP (FAT32, "kirli" bit) + büyük ext4 bölümü
   (GPT) içeren imaj (yalnız `build/` altında, seyrek dosya) ile aç; panik kaynağını bul (bölüm tablosu/FS tanıma/ayırıcı
   boyutu) ve düzelt; tanınmayan FS (ext4) salt "tanınmadı" olarak listelenir. Dahili diske YAZMA yolu açılmaz.
10. "kirli FAT32" uyarısı: salt okunur bağlamada doğru davranış belgelenir; yanlış pozitif varsa düzelt.

**→ 10. bölümden sonra: `## Ara tam takım 10` (bu dalganın TEK ara tam takımı).**

## D. Okuyucu T5
11. CSS kutu modeli: `margin`/`padding`/`border` (genişlik, stil solid/dashed, renk), `background-color`, `color`,
    `font-size` tamsayı ölçek (T4 yakınlaştırma yolu), `text-align: center|right`. Ekran görüntüsü kâhini.
12. Sekmeler: en çok 8 sekme, Ctrl+T/Ctrl+W/Ctrl+Tab, sekme başına geçmiş ve kaydırma; bellek bütçesi sekme başına sınırlı.
13. HTTP önbellek: `Cache-Control: max-age/no-store`, `ETag`/`If-None-Match` koşullu istek (yerel sunucu), bellek içi sınırlı
    LRU; https içerik diske yazılmaz.
14. İndirmeler: `Content-Disposition: attachment` → kullanıcı dizinine güvenli adla kaydet (T4 ad temizleme yolu), boy sınırı,
    ilerleme satırı, iptal.
15. Hata sayfaları: DNS/TCP/TLS/HTTP hata türleri için okunur iç sayfa + yeniden dene.

## E. Teslim
16. Yeni dosyalarda `güvensiz` = 0 (yüksek BAR/MMIO eşlemesi gibi zorunlu yerler envanterde gerekçeli). Belgeler:
    `belgeler/HDA_cAVS.md`, `belgeler/Tarayici_T5.md`, G6 için `docs/drivers/g6_dalga63_sinama.md` (Claude'un SOL'da koşacağı
    adımlar ve beklenen satırlar).
17. Yük taraması: değişen kapı aileleri. `git merge origin/main` → `## Son tam takım` (yeşil);
    `codex63_ilerleme.md`, `codex63_bulgular.md`; draft PR.

## Ek havuz
1. NVMe/AHCI/HDA/I219 için tek `donanim rapor --json` çıktısı (Spark'ta karşılaştırma aracı `tools/g6/rapor_karsilastir.py`:
   iki rapor arasındaki farkı yazdırır).
2. Okuyucuda `<audio>` YOK — yalnız bağlantı olarak indirme; belgelenir.
3. ARM64 tarafında yüksek PCIe MMIO penceresi ile aynı yüksek BAR kâhini (A1'de yapılmadıysa).
