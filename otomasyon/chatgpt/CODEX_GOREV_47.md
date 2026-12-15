# CODEX GÖREVİ 47 — Masaüstü hedefi 10. adım: M900 ilk temas, NVMe, saat, güç düğmesi ve uzun süre dayanıklılık

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 18 (test altyapısı),
Dalga 40 (`belgeler/Test_Kosucu.md`). Onaylayıcı tam takım YALNIZ Spark'ta: `make -k -j10 --output-sync=target test_tumu_olcum`.

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Hedef bir x86_64
UEFI mini PC'de günlük kullanılabilir masaüstü. Makine (Lenovo ThinkCentre M900 Tiny: Q170, i5-6500T, I219-LM, Intel HDA,
M.2 2280 yuvası — SATA ya da PCIe NVMe —, 2.5" SATA, xHCI, DisplayPort) alındı ve birkaç gün içinde ilk fiziksel açılış
kullanıcı tarafından yapılacak. Dalga 46 kalıcı günlük, panik dökümü, UDP günlüğü, güvenli kip ve kurulum aracını kurdu.
Bu dalga: (1) ilk fiziksel açılışın çıktılarını (ESP günlükleri, panik dökümü, donanım raporu) hızla teşhise çeviren
araçlar, (2) M900'ün NVMe yolu, (3) gerçek saat/saat dilimi/NTP, ACPI güç düğmesi, (4) günlük kullanımı ve uzun süreli
dayanıklılığı ölçen uçtan uca senaryolar.

**Kâhin kuralı:** Görsel özellikler QMP `screendump` ile piksel düzeyinde, beklenen görüntü Python'da aynı kurallardan
ÜRETİLEREK doğrulanır. Disk/ESP içerikleri konakta imaj okunarak, ağ davranışı 127.0.0.1 üzerinde dinleyen yerel test
sunucularıyla doğrulanır. İki derleyici aynı sonuç.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`, `otomasyon/chatgpt/**`. **Bu KAPSAM satırı `AGENTS.md`
"İzin verilen alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı; Dalga 31-46 aynı kapsamla birleştirildi). PR kapsam
denetimini bu satıra göre yap ve draft PR'ı aç.** Kapsam DIŞI: derleyici (`src/`, `selfhost/`, `stdlib/`,
`runtime/kdl_runtime*.c` — kusuru `codex47_bulgular.md`'ye **C47-xxx**, en küçük tekrar üretimi + C/self çıktısı),
derleyici fikstürleri (`test/check_korpus`, `test/cg_korpus`, `test/moduller`), `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`,
fiziksel makine, root/sudo, dış ağ, gerçek aygıtlar, kullanıcının `~/.ssh`'i. **`runtime/kem_heap.kem` ve
`runtime/kem_tahliye.kem`'e DOKUNMA.** **Derleme belleği:** `calistir_derleme_olcum` tavanlarını YÜKSELTME.
SSH anahtar/kimlik dosyalarıyla ilgili işlere bu dalgada girme (Dalga 46'da içerik filtresine takıldı).

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 60 dakikada ilerlemezse `codex47_bulgular.md`'ye kısa not yazıp geç.

## Çalışma biçimi (Dalga 31-46 ile aynı — sürdür)
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi + ayrı commit + `docs/drivers/codex47_ilerleme.md` notu.
- **ARA TAM TAKIM — ATLANAMAZ:** 5., 10. ve 15. bölümden hemen sonra `make -k -j10 --output-sync=target test_tumu_olcum`
  (yalnız Spark; koşucu kullanma); sonuç `## Ara tam takım N`. Kırmızı düzeltilmeden ilerleme. Aynı anda birden fazla tam
  takım koşma. Takımdan önce `build/*.??????`, `build/kemgu-py.*` ve `__pycache__` temizlenir (`rm -rf`).
- POZİTİF + NEGATİF şekil + mutasyon denetimi; iki derleyici aynı sonuç; aralıklı kırmızıyı tek başına 3× koş.
- Görsel bölümlerde örnek ekran görüntüsü `docs/drivers/dalga47_ekranlar/NN_ad.png` (belgeleme için, kâhin girdisi değil).
- Yeni komut/kısayol eklediğinde kullanıcı kılavuzu ve yardım aynı commit'te güncellenir.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga47`. Dal adını değiştirme, yeni dal açma, yeniden
  kurma (rebase) yapma. Auto-merge açma, ready yapma.

## A. Önce: açık kalanlar
1. Dalga 46 son mesajında anılan `test-drivers` koşumundaki `dalga44-e1000e` / `dalga44-igb` hatalarını yeniden üret,
   kökünü bul ve düzelt (zamanlamaysa nedenini ölç; tavan yükseltme ya da yeniden deneme ile örtme).
2. Tam takımda aralıklı zaman aşımı veren ARM64 SMP kapısı: yükte 10× koş, başarısızlık oranını ve kökünü ölç; düzelt ya
   da kök belli değilse `codex47_bulgular.md`'ye ölçümle yaz.

## B. İlk fiziksel açılışın çıktılarını teşhise çevirme
3. `tools/donanim/rapor_oku.py`: USB belleğin ESP'sinden (imaj dosyası ya da bağlanmış dizin) `GUNLUK.TXT`, `PANIK.TXT`,
   donanım raporu ve `AYAR.TXT`'yi okuyup tek bir insan okunur özet üretir: açılış sayısı, son açılışın hangi aşamada
   durduğu, eşlenmeyen PCI aygıtları (kimlikler + bilinen adlar), panik ileti/kayıt/yığın özeti. QEMU'da üretilen gerçek
   günlüklerle (normal, güvenli kip, panik, sürücü kara listesi) doğrulanır; bozuk/yarım dosyada zarif düşer.
4. Açılış aşama işaretleri: çekirdek her büyük açılış aşamasında (bellek, ACPI, PCI, her sürücü init, masaüstü) ESP
   günlüğüne ve ekrana tek satır aşama kaydı bırakır; asılı kalan açılışta son aşama günlükten okunur. Bir sürücü init'ini
   yapay olarak sonsuz döngüye sokan mutasyonda `rapor_oku.py` doğru aşamayı göstermeli.
5. Sürücü init bekçisi: her sürücü init'i bir süre sınırıyla koşar; aşılırsa sürücü atlanır, günlüğe yazılır, açılış
   sürer (asılı aygıt yüzünden masaüstüne ulaşamamak yerine). QEMU'da yanıt vermeyen aygıt benzetimiyle doğrulanır.

## C. M900 NVMe yolu
6. NVMe sürücüsünün M900 senaryosu: q35 + `nvme` aygıtı üzerinde ESP + KEMGU dosya sistemiyle açılış, okuma/yazma,
   kapanış; iki derleyici. NVMe yoksa ya da denetleyici hatalıysa zarif düşüş.
7. Kurulum aracı NVMe hedefine: USB'den açılıp build/ altındaki NVMe imajına kurulum, yeniden açılış (onay ekranı korunur).
8. Disk sağlığı: NVMe SMART/Health log sayfası ve AHCI IDENTIFY özetinin donanım raporuna eklenmesi (QEMU değerleriyle
   doğrulanır; desteklenmeyen alanlar "yok" yazılır).

## D. Saat, güç ve günlük kullanım
9. Gerçek saat: RTC okuma doğruluğu (BCD/ikili, 12/24 saat kipleri), saat dilimi ayarı (`/EFI/KEMGU/AYAR.TXT`), masaüstü
   saati. NTP ile eşitleme yalnız 127.0.0.1'de çalışan yerel test sunucusuyla doğrulanır; varsayılan kapalı.
10. ACPI güç düğmesi: QMP `system_powerdown` olayı → masaüstünde kapanış onayı → düzenli kapanış (dosya sistemi tamponları
    boşaltılır, günlüğe "temiz kapanış" yazılır). Sonraki açılışta temiz/kirli kapanış bilgisi günlükte.
11. Ekran koruyucu / ekran kapatma: belirli süre girdi yoksa ekran karartılır, girdiyle geri gelir (piksel kâhiniyle).
12. Dosya yöneticisi günlük işler: kopyala, taşı, yeniden adlandır, silmede onay, dolu disk hatasının kullanıcıya
    gösterilmesi; FAT (ESP) ve KEMGU dosya sistemi arasında kopyalama.

## E. Dayanıklılık ve teslim
13. Uzun süre senaryosu: M900 eşdeğeri QEMU'da 6 saat karışık yük (pencere aç/kapa, dosya işlemleri, ağ indirme 127.0.0.1,
    ses çalma, uyku-uyanma yerine ekran koruyucu çevrimleri); QMP ile bellek bloğu sayısı ve yığın eğimi ölçülür, eğim
    0 B/saat çevresinde kalmalı. Sonuç ve grafik verisi ilerleme notuna.
14. Kılavuz güncellemesi: `belgeler/M900_Tiny_Ilk_Acilis.md`'ye "açılış takılırsa ne yapmalı" bölümü — güvenli kip,
    kara liste, `rapor_oku.py` kullanımı, UDP günlüğünü başka bir bilgisayarda dinleme, PXE ile açma.
15. ARM64 paritesi: aşama işaretleri ve init bekçisi ARM64 QEMU'da da (uygulanabilen kısımlar).
16. Performans: açılış süresine aşama işaretleri + bekçi etkisi ≤ %3.
17. İki ardışık yeşil tam takım; `codex47_ilerleme.md`, `codex47_bulgular.md`; draft PR.

## Ek havuz
1. Masaüstünde "Sistem bilgisi" penceresi (CPU, bellek, diskler, ağ, sürücü durumu, son açılış süresi).
2. Klavye düzeni seçimi (Türkçe Q / F / ABD) ve kalıcılığı.
3. Çoklu ekran: DisplayPort ikinci çıkış (QEMU'da iki ekranla) — yoksa kılavuza sınır olarak yaz.
