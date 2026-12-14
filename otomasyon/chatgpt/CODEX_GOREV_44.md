# CODEX GÖREVİ 44 — Masaüstü hedefi 7. adım: mini PC donanım hazırlığı (QEMU öykünmesi)

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 18 (test altyapısı),
Dalga 40 (`belgeler/Test_Kosucu.md`). Windows/WSL2 koşucusu zamanlamaya duyarlı kapılarda aralıklı kırmızı verdiği için (C41-003) onaylayıcı tam takım YALNIZ Spark'ta: `make test_tumu_olcum`, D7c2 (D-926: yapı alanları varsayılan gizli).

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Hedef, seri konsollu
bir x86_64 UEFI mini PC'de günlük kullanılabilir masaüstü. Dalga 42-43 masaüstü ortamını ve uygulamaları getirdi. Mini PC
henüz alınmadı; bu dalga, tipik bir mini PC'nin aygıtlarını **QEMU'nun öykündüğü eşdeğerleriyle** hazırlar: Intel HDA ses,
Intel e1000e/igb ağ kartları, ACPI güç düğmesi/yeniden başlatma/uyku, zaman kaynağı kalibrasyonu ve fiziksel makinede ilk
açılışta kullanılacak bir **donanım raporu**. Mevcut sürücüler: `drivers/ses` (AC97, WAV), `drivers/ag` (e1000, virtio),
`drivers/acpi` (FADT, MADT, MCFG, S5), `drivers/usb` (xHCI, HID, depolama, hub), `drivers/nvme`, `drivers/ahci`.

**Kâhin kuralı:** Görsel özellikler QMP `screendump` ile piksel düzeyinde, beklenen görüntü Python'da aynı kurallardan
ÜRETİLEREK doğrulanır (Dalga 39 deseni). Ses için QEMU `-audiodev wav,path=build/...` ile yakalanan PCM, Python'da üretilen
beklenen örneklerle karşılaştırılır (gecikme hizalaması + tolerans açıkça yazılır). Ağ için 127.0.0.1 test sunucuları ve
QEMU kullanıcı ağı; aygıt kayıtları QMP `xp`/`pmemsave` ile okunur. İki derleyici aynı sonuç.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`. Kapsam DIŞI: derleyici (`src/`, `selfhost/`, `stdlib/`,
`runtime/kdl_runtime*.c` — kusuru `codex44_bulgular.md`'ye **C44-xxx**, en küçük tekrar üretimi + C/self çıktısı), derleyici
fikstürleri, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, fiziksel makine, root/sudo, dış ağ, gerçek aygıtlar (gerçek ses
kartı, gerçek ağ arayüzü, gerçek disk YOK — yalnız QEMU öykünmesi ve build/ altındaki imajlar).
**`runtime/kem_heap.kem` ve `runtime/kem_tahliye.kem`'e DOKUNMA.** **Derleme belleği:** `calistir_derleme_olcum` tavanlarını
YÜKSELTME. Her yeni sürücü aygıt yoksa **zarif düşer** (aygıt bulunamadı iletisi, masaüstü yine açılır) — bunu kapı ölçer.

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 60 dakikada ilerlemezse `codex44_bulgular.md`'ye kısa not yazıp geç.

## Çalışma biçimi (Dalga 31-43 ile aynı — sürdür)
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi + ayrı commit + `docs/drivers/codex44_ilerleme.md` notu.
- **ARA TAM TAKIM — ATLANAMAZ:** 5., 10. ve 15. bölümden hemen sonra `make -k -j10 --output-sync=target test_tumu_olcum` (yalnız Spark; koşucu kullanma);
  sonuç `## Ara tam takım N`. Kırmızı düzeltilmeden ilerleme. Aynı anda birden fazla tam takım koşma.
- POZİTİF + NEGATİF şekil + mutasyon denetimi; iki derleyici aynı sonuç; aralıklı kırmızıyı tek başına 3× koş.
- Görsel bölümlerde örnek ekran görüntüsü `docs/drivers/dalga44_ekranlar/NN_ad.png` (belgeleme için, kâhin girdisi değil).
- Yeni komut/kısayol eklediğinde kullanıcı kılavuzu ve yardım aynı commit'te güncellenir.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga44`. Dal adını değiştirme, yeni dal açma, yeniden
  kurma (rebase) yapma. Auto-merge açma, ready yapma.

## A. Ses (Intel HDA)
1. HDA denetleyici: PCI keşfi, CORB/RIRB komut halkaları, codec numaralandırma (QEMU `hda-duplex`/`hda-output`), widget
   ağacından çıkış yolu bulma. Kâhin: codec yanıtları ve yol seçimi kayıt dökümünden doğrulanır.
2. Çalma akışı: BDL (tampon tanım listesi), 48 kHz 16 bit stereo PCM çalma, döngüsel tampon doldurma kesmeyle. Kâhin:
   `-audiodev wav` ile yakalanan örnekler üretilmiş sinüs/ton ile eşleşir (gecikme hizalanmış).
3. Masaüstü sesi: `cal dosya.wav` komutu ve dosya yöneticisinden WAV açma; görev çubuğunda ses düzeyi (sessiz/düzey,
   `/ayarlar/ses`'te kalıcı); bildirim sesi (kapatılabilir). AC97 ve HDA aynı soyut ses arayüzünün arkasında.

## B. Ağ (Intel e1000e / igb)
4. e1000e (82574L, QEMU `e1000e`): sıfırlama, MAC okuma, alma/gönderme halkaları, kesme (MSI tercih, yoksa INTx), bağlantı
   durumu. Mevcut ağ yığını (DHCP, TCP, TLS, SSH) bu kartla çalışır. Kâhin: DHCP + HTTPS indirme + SSH oturumu.
5. igb (82576, QEMU `igb`): aynı sözleşme; çoklu kuyruk kullanılmasa da tek kuyrukla çalışır.
6. Bağlantı olayları: QMP `set_link` ile kablo çek/tak → masaüstü bildirimi, DHCP yenileme, açık TCP bağlantısının açık
   hatayla kapanması (asılmama). Kart yoksa ağ göstergesi "ağ yok" gösterir.

## C. Güç ve ACPI
7. Güç düğmesi: QMP `system_powerdown` → ACPI SCI/GPE olayı → masaüstü "Kapatılıyor" iletisi, oturum kaydı, dosya sistemi
   eşitleme, temiz S5 kapanış. Kâhin: yeniden açılışta FAT kirli bayrağı temiz ve oturum geri yüklenir.
8. Yeniden başlatma: ACPI RESET_REG (FADT), yoksa 8042/0xCF9 yedeği; masaüstü menüsünden "Yeniden başlat".
9. Uyku (S3) — QEMU q35 S3 desteğiyle: uyut, `system_wakeup` ile uyandır, ekran/ağ/USB yeniden başlatılır, açık pencereler
   korunur. Desteklenmiyorsa (FADT/ACPI) menüde gizlenir — negatif şekil kapıda.

## D. Zaman, işlemci, donanım raporu
10. Zaman kaynağı: HPET keşfi (ACPI HPET tablosu) ve TSC frekans kalibrasyonu (HPET/PIT'e karşı); monoton saat ve uyku
    sürelerinin doğruluğu ölçülür (QEMU'da tolerans açıkça yazılır).
11. Donanım raporu: `donanim rapor` komutu ve "Sistem Bilgisi" penceresi: CPU (CPUID), bellek haritası, PCI aygıtları
    (sınıf/satıcı/aygıt kimliği), bağlanan sürücüler, ACPI tablo listesi, GOP kipleri, USB ağacı. Rapor `/ev/donanim.txt`
    dosyasına yazılır (fiziksel mini PC'de ilk açılışta kullanılacak). Bilinmeyen aygıt "sürücü yok" olarak listelenir.
12. Sürücü bağlama tablosu: PCI kimliğine göre sürücü seçimi tek bir tabloda; aygıt yoksa/başlatma başarısızsa zarif düşüş
    (masaüstü açılır, raporda neden yazar). Kâhin: aygıtsız, tek aygıtlı ve tüm aygıtlı üç QEMU yapılandırması.

## E. USB ve depolama günlük kullanım
13. USB depolama sıcak takma: QMP `device_add usb-storage` → otomatik bağlama, masaüstü bildirimi, dosya yöneticisi kenar
    çubuğunda görünür; "Güvenli çıkar" → eşitle + ayır; çekilince açık dosya açık hatayla kapanır.
14. NVMe ve AHCI aynı makinede: iki disk, kurulumun hedef seçimi (Dalga 41 kurulum akışı) iki disk türüyle de çalışır.

## F. Teslim
15. Mutasyon envanteri ve ara kayıtlar.
16. ARM64 paritesi: uygulanabilen kısımlar (virtio-sound varsa ses; ağ virtio; güç düğmesi PSCI/ACPI-GED) — yapılamayan
    açıkça "ARM64'te yok" olarak belgelenir.
17. Kullanıcı kılavuzu: "Donanım" bölümü — fiziksel mini PC'de ilk açılış kontrol listesi (seri konsol bağlantısı, donanım
    raporunun alınması, bilinen sınırlar). Her örnek bir kapıda.
18. İki ardışık yeşil tam takım; `codex44_ilerleme.md`, `codex44_bulgular.md`; draft PR.

## Ek havuz
1. Ses kaydı (HDA giriş akışı, `hda-duplex` girişi) ve basit kayıt uygulaması.
2. Ekran parlaklığı/ekran koruyucu ve boşta ekran kapatma (GOP siyah + girdiyle uyanma).
3. rtl8139 (QEMU) sürücüsü — Realtek ailesinin en basit üyesi; ileride RTL8111/8125 için zemin.
4. Pil/ACPI güç kaynağı durumu (QEMU'da yoksa negatif şekil: gösterge gizli).
