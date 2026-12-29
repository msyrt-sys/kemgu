> Tarihî belge; geçerlisi: [güncel başvuru](KEMGU_Test_Altyapisi.md).

# KEMGU OS sabotaj envanteri

## Dalga 26

| Bölüm | Bozma | Sonuç |
| --- | --- | --- |
| 1 | x86 RIP yerine CS, ARM ELR yerine SPSR | C ve self-host. Örneklerin tamamı sembolsüz, kırmızı. |
| 2 | Gönderimden sonra eski kesme beklemesi | C 14,485 sn ile süre kapısında kırmızı. Self-host medyanı 14,610 sn, kısa yoklama ile 5,765 sn. Tel doğrulaması iki derleyicide geçti. |
| 3 | Büyük kopya yolunu kaldırma | C ve self-host. 64 MiB kopyası boyut sınırında reddedildi. |
| 4 | Nehalem hücresinde qemu64 | C ve self-host. QMP model karşılaştırması kırmızı. |
| 5 | NEC denetleyicisinden depoyu QMP ile çıkarma | C ve self-host. Klavye çalıştı, veri okuması aygıt ayrılmasıyla kırmızı. |
| 6 | İkinci NVMe çiftinin kapı zilini birinci çifte yöneltme | C ve self-host. Tamamlama zaman aşımı, kırmızı. |
| 7 | Yeniden başlatmada QEMU'yu kapatma | C ve self-host. İkinci kabuk istemi gelmedi, kırmızı. |
| 8 | Tanı imajına daha eski çekirdeği koyma | C ve self-host. Otomatik donanım kaydı işareti gelmedi, kırmızı. |
| 9 | ARM USB BOT okumasını bir sonraki sektöre kaydırma | C ve self-host. Bağımsız sektör karşılaştırması kırmızı. |
| 10 | RAMFB ön plan rengini değiştirme | C ve self-host. Bağımsız PSF piksel karşılaştırması kırmızı. |
| 11 | ARM EL0 süreç döngüsünü bir tur erken bitirme, TCP halkalarını her bağlantıda yeniden ayırma | İki derleyicide QMP 999 süreç turu okudu. Ayrı TCP halkaları yaklaşık 8,7 MB heap artışıyla kırmızı. Gerçek FAT32 yükü ve x86 süreç heap eşitliği de kırmızı. |
| 12 | Karışık yük betiğinin bitiş işaretini değiştirme | C ve self-host. Betik çıktı kapısı kırmızı. |
| 13 | F5 kopyalama yerine taşıma | C ve self-host. Panel piksel karşılaştırması kırmızı. |
| 14 | Kullanıcının ifadesi yerine sabit ifade | C ve self-host. Ondalık sonuç kırmızı. |
| 15 | Geri sayım beklemesini kaldırma | C ve self-host. Konuk kesme tıkı denetimi kırmızı. |
| 16 | Paket SHA-256 karşılaştırmasını kaldırma | C ve self-host. Bozuk paket kuruldu, kapı kırmızı. |
| 17 | Kılavuz komutlarının uygulama bozması | Aynı konuk komutları 1–16 kapılarında ölçüldü. Ayrı belge sabotajı uygulanmadı. |
| Ek 1 | Geçmiş komutundan önceki x86 ikilisi | C ve self-host. `geçmiş` tanınmadı ve seri çıktı kapısı kırmızı. |
| Ek 2 | ARM yazı ölçeğini 1'e sabitleme | C ve self-host. 2× piksel karşılaştırması kırmızı. |
| Ek 3 | `ping` ortalaması yerine RTT toplamını yazma | C ve self-host. Ortalamayı bağımsız hesaplayan kapı kırmızı. |
| Ek 4 | ARM açılış üst sınırını 1 ms'ye indirme | C ve self-host. İlk gerçek kabuk istemi eşiği aştı ve kapı kırmızı. |

“Açılış” sütunu kırmızı açılış sayısını verir. “Host” denetimleri konuk başlatmadan sonuçlanır. Adet yayımlanmayan satırlarda kaynak kaydının sınırı belirtilmiştir.

| Kimlik | Bölüm | Değiştirilen davranış | Kırmızı kapı | Açılış |
|---|---|---|---|---:|
| 9-1 | A | `ğ` glifinin tek biti | `calistir_bm_x86_ekran` | 1 |
| 9-2 | B | Canlı yankıyı kaldırma | `calistir_bm_x86_kabuk` | 1 |
| 9-3 | B | Kaydırmada eski satırı kopyalama | `calistir_bm_x86_kabuk` | 1 |
| 9-4 | C | Panikte hazır bayrağını yok sayma | `calistir_bm_x86_panik` | 1 |
| 9-5 | D | PS/2 tarama baytının bit 7'sini silme | `calistir_bm_x86_ps2` | 1 |
| 10-1 | A | Descriptor adımı +8 | `calistir_bm_x86_uefi` | 1 |
| 10-2 | A | Bilgi yapısı magic denetimi | `uefi_test` | Host |
| 10-3 | B | GOP satır adımı +4 | `calistir_bm_x86_uefi_kabuk` | 1 |
| 10-4 | B | GOP piksel biçimi kabulü | `gop_test` | Host |
| 10-5 | C | Ayrılan fiziksel sayfa türü | `calistir_bm_x86_uefi_kabuk` | 1 |
| 10-6 | C | EFI runtime niteliği kabulü | `uefi_harita_test` | Host |
| 10-7 | C | 800 bölgeyle eski harita düzenleme | `self-host harita testi` | Host |
| 10-8 | D | SDT sağlama denetimi | `calistir_bm_x86_uefi_kabuk` | 1 |
| 10-9 | D | SDT sağlama denetimi | `uefi_kok_test` | Host |
| 10-10 | E | GPT bölüm başlangıcı +1 | `calistir_bm_x86_uefi_pc` | 1 |
| 11-1 | A | #DF kapısında IST=0 | `calistir_bm_x86_istisna` | 10 |
| 11-2 | A | İstisna ekran yolu kapalı | `calistir_bm_x86_istisna` | 1 |
| 11-3 | A | OOB mimari kancası boş | `calistir_bm_x86_istisna` | 1 |
| 11-4 | B | MADT ISO yok sayılıyor | `calistir_bm_x86_apic` | 10 |
| 11-5 | C | IRQ12 maskeli | `calistir_bm_x86_ps2_irq` | 10 |
| 11-6 | C | Fare ilk bayt senkron denetimi kaldırıldı | `calistir_bm_x86_ps2_irq` | 10 |
| 11-7 | D | USB bekleyişi fare tüketicisine yol vermiyor | `calistir_bm_x86_ps2_karma` | 10 |
| 11-8 | E | FADT reset yazısı kaldırıldı | `calistir_bm_x86_guc` | 1 |
| 12-1 | Blok ve dosya | Kirli LRU girdisi yazılmadan atıldı | `calistir_bm_x86_blok` | 1 |
| 12-2 | Blok ve dosya | ESP yazma koruması kaldırıldı, bölüm SHA256 değişti | `calistir_bm_x86_disk` | 1 |
| 12-3 | Blok ve dosya | EFI bölüm imzası değişti, kök eşleşmesi ve varsayılan izin kalktı | `calistir_bm_x86_disk` | 1 |
| 12-4 | Blok ve dosya | İkinci FAT kopyası atlandı, fsck.fat rc=1 | `calistir_bm_x86_disk` | 1 |
| 12-5 | Blok ve dosya | LFN sağlaması bozuldu, bağımsız okuyucu reddetti | `calistir_bm_x86_disk` | 1 |
| 12-6 | Blok ve dosya | Önbellek boşaltma atlandı, kapalı imajda dosya yok | `calistir_bm_x86_disk` | 1 |
| 12-7 | Blok ve dosya | RTC tarih damgası sabitlendi, host okuyucu reddetti | `calistir_bm_x86_disk` | 1 |
| 12-8 | Blok ve dosya | İkinci USB BOT için eski olay konumu kullanıldı | `calistir_bm_x86_disk` | 1 |
| 13-1 | Süreç / ABI | Argc sıfır yazıldı | `calistir_bm_x86_surec` | 1 |
| 13-2 | Süreç / ABI | ELF/BSS bölgesinin tahsis sıfırlaması atlandı | `calistir_bm_x86_surec` | 1 |
| 13-3 | Süreç / ABI | fd sınırında 16 geçirildi | `calistir_bm_x86_surec` | 1 |
| 13-4 | Süreç / ABI | Salt okunur yazma izni atlandı | `calistir_bm_x86_surec` | 1 |
| 13-5 | Süreç / ABI | Yuva iadesi atlandı | `calistir_bm_x86_surec` | 1 |
| 13-6 | Süreç / ABI | Kod sayfasına yazma izni verildi | `calistir_bm_x86_surec` | 1 |
| 13-7 | Süreç / ABI | Konumla sonucuna 1 eklendi | `calistir_bm_x86_surec` | 1 |
| 13-8 | Süreç / ABI | Süreç çıkışı eşitlemesi atlandı | `calistir_bm_x86_surec` | 1 |
| 13-9 | Süreç / ABI | ELF'e `kdl_syscall_isle` sembolü eklendi | `surec_elf.py` | Host |
| 13-10 | Süreç / ABI | Belgede tuş çağrısının 55 numarası 58 yapıldı | `calistir_bm_x86_surec_abi` | Host |
| 14-v1-esitle | v1-kesinti | Süreç çıkışında dosya eşitleme | `calistir_bm_x86_v1` | Kayıtta sayı yok |
| 14-gecmis | kabuk14 | Geçmiş indeksi | `calistir_bm_x86_kabuk14` | Kayıtta sayı yok |
| 14-ortak | kabuk14 | Tab ortak öneki | `calistir_bm_x86_kabuk14` | Kayıtta sayı yok |
| 14-tik-satir | gezgin | Tıklanan satır | `calistir_bm_x86_dosyalar` | Kayıtta sayı yok |
| 14-ust-yol | gezgin | Üst dizin yolu | `calistir_bm_x86_dosyalar` | Kayıtta sayı yok |
| 14-utf8 | duzenle-icerik | UTF-8 karakter sınırı | `calistir_bm_x86_duzenle` | Kayıtta sayı yok |
| 14-birlestir | duzenle-icerik | Satır birleştirme | `calistir_bm_x86_duzenle` | Kayıtta sayı yok |
| 14-kaydet | duzenle | Düzenleyicide eşitleme | `calistir_bm_x86_duzenle` | Kayıtta sayı yok |
| 14-hucre | ekran-ps2 | Satır/sütun takası | `calistir_bm_x86_ekran_fare` | 1 |
| 14-kenar | ekran-usb | Ekran kenarında kenetleme | `calistir_bm_x86_ekran_fare` | 1 |
| 14-kabuk-ciz | ekran-ps2 | Çıkışta kabuğu çizme | `calistir_bm_x86_ekran_fare` | 1 |
| 14-yazmac | hesap | Dilimde yazmaç koruma | `calistir_bm_x86_cok_surec` | 1 |
| 14-adres | cocuk | Çocuk adres alanı | `calistir_bm_x86_cok_surec` | 1 |
| 14-cerceve | hesap | Çerçeve iadesi | `calistir_bm_x86_cok_surec` | 1 |
| 14-ofset | buyukelf | Segment kopyalama ofseti | `calistir_bm_x86_buyuk_elf` | 1 |
| 14-bss | buyukelf | BSS temizleme | `calistir_bm_x86_buyuk_elf` | 1 |
| 14-uyandir | tus-ps2 | Bekleyen süreci uyandırma | `calistir_bm_x86_surec` | 1 |
| 15-1 | 2 | Boş AHCI portunda yoklama süresi | `calistir_bm_x86_saglamlik` | 1 |
| 15-2 | 3 | PCI sınıfı bir bayt kaydırıldı | `calistir_bm_x86_donanim` | 1 |
| 15-3 | 4 | Günlük başı iki bayt ilerledi | `calistir_bm_x86_log` | 1 |
| 15-4 | 5 | MBR bölüm başlangıcı bir sektör kaydı | `calistir_kem_os_pc_matris` | 6 |
| 15-5 | 6 | Geçerli ELF program başlığı reddedildi | `calistir_kem_os_ayristirici` | Host |
| S210 | 6 | ELF program başlığı sınır denetimleri (`elf64.kem` iki satır) kaldırıldı → bulanıklaştırıcı `PANIK: dizi sınır ihlali (i=34627, boyut=512)` ile düştü (Claude, D-765) | `calistir_kem_os_ayristirici` | Host |
| S221 | C16-001 | C nitelikli çağrı dalı dönüş bayraklarını yine `0,0` yazdı → `ana_c16_cagri_bayraklari` C exit 3 (Claude, D-767) | `calistir_llvm_test` + `c-kahin-son:calistir_modul_codegen` | Host |
| S222 | C16-001 | Self-host `cagri_hedef_coz` ham adı döndürdü (fn_coz yok) → self exit 1 (Claude, D-767) | `c-kahin-son:calistir_modul_codegen` | Host |
| S223 | 9 | USB tanımlayıcı `n < 2` korunması kaldırıldı → ilk denemede SESSİZ (korpus sınıfa özgü türü üretmiyordu); sınır örneği eklenince `exit 124` asılma (Claude, D-767) | `calistir_kem_os_ayristirici` | Host |
| S224 | 10 | MMIO volatile listesine sıradan bellek döngüsü (`bm_esit`) eklendi → `MMIO RED bm_esit` (Claude, D-767) | `calistir_mmio_volatile` | Host |
| 15-6 | 7 | Tekerlek işareti ters | `calistir_bm_x86_girdi15` | 1 |
| 15-7 | 7 | Tuş tekrar gecikmesi sıfır | `calistir_bm_x86_girdi15` | 1 |
| 15-8 | 8 | İfade sonucu +1 | `calistir_bm_x86_program15` | 1 |
| 15-9 | 8 | İlk satır numarası 2 | `calistir_bm_x86_program15` | 1 |
| 15-10 | 8 | BMP mavi kanalı ters | `calistir_bm_x86_program15` | 1 |
| 15-11 | 8 | RTC saat alanı +1 | `calistir_bm_x86_program15` | 1 |
| 15-12 | 9 | Halkada yer yokken yazma başarılı döndü | `calistir_bm_x86_boru` | 1 |
| 15-13 | 10 | USB sonuna 150 LAPIC tiki eklendi | `calistir_bm_x86_acilis_suresi` | 3 |

Kaynaklar [`Dalga 9`](../otomasyon/chatgpt/codex9_ilerleme.md), [`Dalga 10`](../otomasyon/chatgpt/codex10_ilerleme.md), [`Dalga 11`](../otomasyon/chatgpt/codex11_ilerleme.md), [`Dalga 12`](../otomasyon/chatgpt/codex12_ilerleme.md), [`Dalga 13`](../otomasyon/chatgpt/codex13_ilerleme.md), [`Dalga 14`](../otomasyon/chatgpt/codex14_ilerleme.md), [`Dalga 15`](../otomasyon/chatgpt/codex15_ilerleme.md).

Dalga 14 için korunmuş tek-açılış QEMU kayıtları da kontrol edildi. Sayısı belirtilmeyen ölçümlerde tablodaki kapı adı `tools/codex/dalga14_sabotaj.py` içindeki senaryoya dayanır.

## Dalga 9 öncesi yol haritası kanıtları

D-751 ağacında H0a–f donanım ve kabul kararlarıydı. Uygulama olarak işaretli H1e, H4e, H4g ve H4j aşağıda ayrı satırlardadır. D-739 ve D-745 ile çalışan, işareti daha sonra güncellenmiş maddeler ve daha eski saf mantık kanıtları da dahildir. Bir saf test, yalnız o satırdaki alt davranışı sınar. Fiziksel PC kabulü Mehmet'in kontrol listesinde açıktır.

| H maddesi | Kaydedilen değişiklik | Kapı ve gözlem | Kaynak |
|---|---|---|---|
| H0a, H4j | Bochs DISPI genişliği 800 yapıldı | x86 ekran kâhini 640×480 yerine 800×480 gördü | [D-748, S193b](../LOOP.md) |
| H0b, H2c | Multiboot2 modül adres sırası değiştirildi | Host ayrıştırıcı kâhini kırmızı. BIOS yolu ertelidir. | [Dalga 4 A3](../otomasyon/chatgpt/codex4_ilerleme.md) |
| H0c, H8d | Yalnız ilk FAT kopyası yazıldı | FAT32 yazma testi kırmızı | [Dalga 1 B6](../otomasyon/chatgpt/codex_ilerleme.md) |
| H0d, H6d, H6f, H6g | HID fare Y yönü ters çevrilmedi | QEMU qtest rc 2, sahte aygıt rc 1 | [Dalga 6 G5](../otomasyon/chatgpt/codex6_bulgular.md) |
| H0e, H10d | HID kısa paket tamamlanma kodu değiştirildi | QEMU qtest rc 2, USB çekirdek testi rc 1 | [Dalga 6 G4](../otomasyon/chatgpt/codex6_bulgular.md) |
| H0f, H8f | Küme zincirinden kopyalanan baytlar bozuldu | Haricî FAT dosya karşılaştırması kırmızı. Uçtan uca v1 için ayrıca 14-v1-esitle satırına bakın. | [Dalga 1 B8](../otomasyon/chatgpt/codex_ilerleme.md) |
| H1d | Ödünç yetki denetimi ve kod üretimi değiştirildi | 16 C kuralı, self-host ve iki kod üretimi değişikliğinde kurulum 0, kapı 2 | [Dalga 3 D2b–e](../otomasyon/chatgpt/codex3_ilerleme.md) |
| H1e, H7c | Bayt okuyucuyla çözülen 64 bit BAR'ın üst sözcüğü atıldı | PCI saf ayrıştırıcı testi kırmızı | [Dalga 1 C3](../otomasyon/chatgpt/codex_ilerleme.md) |
| H2d | İlk MiB'nin çerçeve koruması değiştirildi | Çerçeve ayırıcı koşumu kırmızı | [Dalga 1 C5](../otomasyon/chatgpt/codex_ilerleme.md) |
| H3a, H3b | ACPI SDT sağlama kararı değiştirildi | ACPI tablo koşumu kırmızı | [Dalga 1 A6](../otomasyon/chatgpt/codex_ilerleme.md) |
| H3c | MADT'de kayıttan okunan adres sıfırlandı | MADT koşumu kırmızı | [Dalga 1 C1](../otomasyon/chatgpt/codex_ilerleme.md) |
| H3f | FADT X_DSDT seçimi atlandı | FADT koşumu kırmızı | [Dalga 1 C2](../otomasyon/chatgpt/codex_ilerleme.md) |
| H4a | Çerçeve genişliğinin kenar testi değiştirildi | Piksel sınır testi kırmızı | [Dalga 1 D1](../otomasyon/chatgpt/codex_ilerleme.md) |
| H4c, H4g | Türkçe glif ASCII'ye döndürüldü, ayrıca glif bit sırası ters çevrildi | QEMU ekranında sırasıyla 114 ve 1.534 piksel farklı | [D-748, S194 ve S192](../LOOP.md) |
| H4d | Konsol kirli satır işaretleri temizlenmedi | Konsol modeli kırmızı | [Dalga 1 D4](../otomasyon/chatgpt/codex_ilerleme.md) |
| H4e | Seri bayt yazılırken ekran aynasına kopya atlandı | Bu dalgada taze PVH çekirdeğiyle kabuk kapısı rc 1, ilk görünümde 940 piksel farklı | [Dalga 16 bulguları](../otomasyon/chatgpt/codex16_bulgular.md) |
| H5c, H5d, H5e | Shift ve Caps ilişkisi değiştirildi | Türkçe ve ABD düzeni testleri kırmızı | [Dalga 1 A1 ve F3](../otomasyon/chatgpt/codex_ilerleme.md) |
| H5h | Satır düzenleyicisinin giriş sınırı bir arttı | Satır düzenleme koşumu kırmızı | [Dalga 1 D6](../otomasyon/chatgpt/codex_ilerleme.md) |
| H5i | USB Türkçe ğ kodu değiştirildi | Gerçek QMP girdisinde beklenen kod noktası yerine 286, qtest rc 2 | [Dalga 6 G4](../otomasyon/chatgpt/codex6_bulgular.md) |
| H5j | Dolu girdi halkasında kayıp sayacı sabit tutuldu | Halka koşumu kırmızı | [Dalga 1 D8](../otomasyon/chatgpt/codex_ilerleme.md) |
| H6b, H6c | PS/2 fare taşma bitleri ters yorumlandı | Fare paket testi kırmızı | [Dalga 1 A2](../otomasyon/chatgpt/codex_ilerleme.md) |
| H7e | AHCI yanlış LBA'dan okudu | 20 gerçek açılışın tamamında disk kâhini kırmızı | [Dalga 8 B](../otomasyon/chatgpt/codex8_ilerleme.md) |
| H7f, H8e | Önbellek sürüm denetimi değiştirildi | Kirli LRU ve eski yazma onayı testi kırmızı | [Dalga 4 E1](../otomasyon/chatgpt/codex4_ilerleme.md) |
| H7g | GPT bölüm tablosu CRC kararı değiştirildi | Bölüm testi kırmızı | [Dalga 1 A3](../otomasyon/chatgpt/codex_ilerleme.md) |
| H7i | NVMe okunan verinin yüksek biti silindi | Gerçek qtest rc 2, ilk fark bayt 10 | [Dalga 6 G0](../otomasyon/chatgpt/codex6_bulgular.md) |
| H7j, H8j, H8k, H8l, H8m | Çoklu disk bağlama planında ESP denetimi değiştirildi | Bölüm bağlama ve depolama matrisi kırmızı | [Dalga 4 E2–E3](../otomasyon/chatgpt/codex4_ilerleme.md) |
| H8a | Yol bileşeninde izin verilen uzunluk değiştirildi | Yol ayrıştırıcı testi kırmızı | [Dalga 1 B3](../otomasyon/chatgpt/codex_ilerleme.md) |
| H8b | FAT zincirinden dosyaya kopyalanan veri bozuldu | Çok kümeli dosya okuma testi kırmızı | [Dalga 1 B7](../otomasyon/chatgpt/codex_ilerleme.md) |
| H8c | LFN kısa ad sağlama karşılaştırması değiştirildi | Eklenen iki parçalı olumsuz örnek kırmızı | [Dalga 1 A5](../otomasyon/chatgpt/codex_ilerleme.md) |
| H8g | FAT'ten FSInfo onarılırken tahsis hesabı ters çevrildi | Bozuk imaj ve onarım testi kırmızı | [Dalga 1 F2](../otomasyon/chatgpt/codex_ilerleme.md) |
| H9c | ELF segmentinin izin değerlendirmesi değiştirildi | ELF64 koşumu kırmızı | [Dalga 1 C6](../otomasyon/chatgpt/codex_ilerleme.md) |
| H9i | Masaüstü benzetiminde seçilen dosya adı değiştirildi | Uçtan uca saf benzetim kırmızı | [Dalga 1 E1](../otomasyon/chatgpt/codex_ilerleme.md) |
| H10c | xHCI olay halkası dört girdiye indirildi | Gerçek qtest rc 2 ve tam sahte enumerasyon rc 1 | [Dalga 6 G1/G6](../otomasyon/chatgpt/codex6_bulgular.md) |
| H10f | İlk Unit Attention sonrası yeniden deneme atlandı | SCSI sense 6/41, qtest rc 2 | [Dalga 6 G3](../otomasyon/chatgpt/codex6_bulgular.md) |
| H12b | Bozuk USB korpusundaki VID yorumu değiştirildi | Belirlenimci ayrıştırıcı testi kırmızı | [Dalga 4 F1](../otomasyon/chatgpt/codex4_ilerleme.md) |
| H12e | BMP modülü belge envanterinden çıkarıldı | Belge envanteri kırmızı | [Dalga 1 E3](../otomasyon/chatgpt/codex_ilerleme.md) |

## Dalga 16

| Bölüm / doğrulama | Tek değişiklik | Ölçülen sonuç |
|---|---|---|
| 1 · klavye16 | Pause dördüncü baytı yutuldu | 581 olayı kayboldu |
| 1 · klavye16 | Caps ve Scroll LED bitleri yer değiştirdi | PS/2 maske dizisi değişti |
| 1 · klavye16 | Ctrl+C kabuğu sonlandırdı | Yeni istem gelmedi |
| 1 · klavye16 | Taşmada sayaç artırılmadı | 578 eksik basışa karşı sayaç 0 |
| 2 · pci16 | ECAM işlev adresi bir bit kaydı | QMP karşılaştırmasında iki işlev eksik |
| 2 · pci16 | Köprü alt sınırı yenilenmedi | Arkadaki üç PCI işlevi eksik |
| 2 · pci16 | BAR üst yarısı atlandı | MMIO sayfa hatası ve açılış başarısızlığı |
| 3 · msi | AHCI MSI veri vektörü değiştirildi | Kesme zaman aşımı ve yoklama yedeği |
| 3 · msi | Aynı vektöre ikinci işleyici kabul edildi | Çakışma kâhini reddetti |
| 4 · disk_hata | Yeniden deneme sayısı sıfırlandı | Tek seferlik blkdebug hatası kaldı |
| 4 · disk_hata | AHCI portu yeniden başlatılmadı | Aynı porttaki sonraki geçerli dosya okunamadı |
| 5 · usb_hub | Rota port numarası bir kaydırıldı | Aygıt adresleme kodu 5 |
| 5 · usb_hub | Port değişim biti onaylanmadı | İkinci canlı takma konukta görülmedi |
| 6 · ramdisk | LBA bir sektör kaydırıldı | RAM imajında geçersiz MBR |
| 6 · ramdisk | Silinen düğüm listede kaldı | ls sonucunda eski ad görüldü |
| 7 · kapat | SLP_EN atlandı | QEMU beş saniyede kapanmadı |
| 7 · ACPI host | SLP_TYP kaydırması değiştirildi | Sıfır dışı tipte host testi çıkış 8 |
| 8 · pat | PAT giriş 7 varsayılan UC bırakıldı | İlk GOP sayfası UC çözüldü |
| 9 · ayrıştırıcı | USB sıfır uzunluk denetimini kaldırma | Uygulanmadı. Kırmızı kanıt yok. |
| 10 · UART | 16550 TX sınırı kaldırıldı | Meşgul host aygıtında zaman aşımı, rc 124 |
| 10 · mmio_volatile | Sıradan FAT toplama döngüsü listeye eklendi | Volatile ve döngü denetimi reddetti |
| 11 · derleme_olcum | Ana işlev çağrı dizisi on kat çoğaltıldı | Her iki derleyicide en büyük işlev eşiği aşıldı |
| 12 · arac16 | Geçmişte bir adım atlandı | Geri alma ekranında 329 piksel farklı |
| 12 · arac16 | Çapraz kopyada son kısmi küme atlandı | İmajda 1.264 yerine 1.024 bayt |
| 12 · arac16 | Boş çerçeve sayısı bir artırıldı | QMP hesabı 47.834, konuk 47.835 |
| 13 · klavye16 | AltGr+Q işareti değiştirildi | AltGr dizisinin fiziksel tampondaki UTF-8 karşılaştırması kırmızı |

[Dalga 16 koşumları ve ölçümler](../otomasyon/chatgpt/codex16_bulgular.md)

## Dalga 17 — ağ

Her satırdaki sonuç değiştirilen bileşenin gerçekten çalıştırıldığı ortamı belirtir. Host sonuçları C ve self-host durum makinelerinden alınmıştır. Normal korumalarla geçen sınama, uygulanmamış bir değişikliğe kırmızı sonuç olarak sayılmaz.

| Bölüm | Değişiklik | Ölçüm ve kapı |
|---|---|---|
| 1 | Eşin IPv4 sağlama hesabından bir bayt çıkarıldı | Sabit çerçeve testi çıkış 1, `calistir_ag_es` |
| 2 | TX EOP kaldırıldı. Ayrı imajda RX RDT ilerletilmedi. | Gerçek eşe TX ulaşmadı. Sekizinci RX alınmadı. `calistir_bm_x86_e1000` |
| 3 | 82574L RDBAH yazımı atlandı. 82576 alıcı kuyruğu açılmadı. | Yüksek adres geri okuması ve ilk RX ayrı QEMU imajlarında başarısız, `calistir_bm_x86_nic_matris` |
| 4 | IPv4 taşıma katlama adımı atlandı. ARP yanıt MAC'i ve loopback çıkışı ayrı ayrı değiştirildi. | Üç ayrı QEMU imajı ilgili ping, ARP veya fiziksel kablo denetiminde kırmızı, `calistir_bm_x86_ag_l3` |
| 5 | DHCP T1 zamanı kira sonuna taşındı | Telde beklenen yenileme görülmedi. DNS döngü denetimini kaldırma uygulanmadı. |
| 6 | Parça ofsetinin sekiz çarpanı çıkarıldı | 8 KiB UDP yankısı tamamlanmadı. Yuva zaman aşımını kaldırma uygulanmadı. |
| 7 | Sıra karşılaştırması ve FIN sıra tüketimi ayrı ayrı değiştirildi | Host durum testlerinde çıkış 4 ve 7. Değiştirilmiş çekirdekle QEMU asılma deneyleri uygulanmadı. |
| 8 | RTO sıfırlandı, ayrı denemede çok büyütüldü. Yinelenen payload yeniden eklendi. | Host zamanlayıcı testleri çıkış 2 ve alıcı testi çıkış 9. Bu üç değişiklikle QEMU trafik, süre ve SHA deneyleri uygulanmadı. |
| 9 | Pencere kaydırması kaldırıldı. Host durum makinesinde gecikmeli ACK zamanlayıcısı kaldırıldı. | QEMU 131.068 yerine 262.140 bayt bildirdi. Host tek segment testi çıkış 5. Değiştirilmiş çekirdekte kapanmayan oturum deneyi uygulanmadı. |
| 10 | Çoklu beklemede borunun okunabilir biti kaldırıldı | Konuk çıkış 15 ve kâhin çıkış 1. Süreç çıkışında soketi açık bırakma uygulanmadı. |
| 11 | nc kullanıcı ELF'inde stdin EOF sonrası FIN kaldırıldı | Eş 1 MiB aldı, üç saniyede FIN gelmedi, kâhin çıkış 1. |
| 12 | Sıfır boylu HTTP chunk sonlandırıcı olarak tanınmadı | Geçerli trailer işlenirken -74, kâhin çıkış 1. Yüzde kodlu üst dizin korumasını kaldırma ve sınırsız yönlendirme uygulanmadı. |
| 13 | NTP epoch düzeltmesi kaldırıldı. CMOS BCD alanları ikili yazıldı. | Ayrı QEMU RTC okumalarında 2024 yerine 2094, 2031 yerine 2025. İki çıkış da 1. |
| 14 | Çift blok ikinci kez yazıldı. Kısa son blok tanınmadı. | SHA ve boy farkı (16.384 → 16.896 bayt), ayrı denemede -110. İki kâhin de kırmızı. |
| 15 | Hatalı indirmede geçici dosyayı silme atlandı | FAT32 üzerinde yuk.tmp kaldı, çıkış 1. Bozuk ELF'i yayımlamak için SHA256 karşılaştırmasını kaldırma uygulanmadı. |
| 16 | CDC-ECM MAC dizgisinde haneler kaydırıldı | Ham eşte altı DISCOVER, sıfır OFFER. Slirp üzerinde de beklenen MAC ile uyuşmadı. |
| 17 | Virtio-mmio RX tamponu halkaya geri verilmedi | İki derleyicide [10] PING CANLI sonrasında [43] AG TCP HATA. Pozitif aktarım kâhini başarısız. |
| 18 | TCP sıfır seçenek uzunluğu, IPv4 toplam boyu ve HTTP chunk boy taşması korumalarını kaldırma | Üçü de uygulanmadı. Sınır girdilerinin korumalı sürümde reddi C ve self-host korpusunda denetlendi. |
| 19 | İki konuktan birinin ARP yanıtı kapatıldı | Eş telde ARP isteği gördü. Yanıt gelmedi. Konuk PING HATA -110 ve KABUK_HAZIR verdi. Olumlu sağlamlık kâhini geçti. |
| 20 | Belge örnekleri ve yardım metinleri | Bu bölümde sabotaj istenmedi. Beş belge programı ve kabuk yardım tablosu için `calistir_bm_x86_belge15`. |

### Dalga 17 — Claude'un tamamladığı sabotajlar (D-771)

Codex'in "uygulanmadı" dediği değişiklikler tek tek uygulandı. Sessiz kalan sabotajda önce korpus düzeltildi, kural silinmedi.

| Sabotaj | Bölüm | Değişiklik → ölçüm | Kapı | QEMU |
|---|---|---|---|---|
| S236 | C17-001 | C `erisim_lvalue` içindeki `(*p).alan = …` dalı kaldırıldı → C exit 1 (self 42) | `c-kahin-son:calistir_codegen_diff` + `calistir_llvm_test` | Host |
| S237 | C17-001 | Self-host `alan_adres_uret` TEKLI `deref*` dalı kaldırıldı → self exit 1 (C 42) | `c-kahin-son:calistir_codegen_diff` | Host |
| S238 | 18 | TCP seçenek `boy<2` koruması kaldırıldı → ilk denemede SESSİZ (korpus yalnız bilinen türlerde sıfır boy üretiyordu); bilinmeyen tür 30 + boy 0 sınır örneği eklenince exit 124 asılma | `calistir_chatgpt_kopru` (`ag17_test`) | Host |
| S239 | 18 | IPv4 `t>n-14` toplam boy koruması kaldırıldı → `ag17_test` exit 4, `l3_test` exit 7 | `calistir_chatgpt_kopru` | Host |
| S240 | 18 | HTTP chunk boyu taşma denetimi kaldırıldı → `ag17_test` exit 20, `http_test` exit 5 | `calistir_chatgpt_kopru` | Host |
| S241 | 5 | DNS `adim>=32` sıçrama sınırı kaldırıldı → SESSİZ. Ölçülmüş fazlalık: yalnız-geriye işaretçi kuralı döngüyü tek başına bitirir | — | Host |
| S242 | 5 | DNS "işaretçi yalnız geriye" (`hedef>=k`) kuralı kaldırıldı → SESSİZ. Ölçülmüş fazlalık: 32 sıçrama sınırı döngüyü tek başına bitirir | — | Host |
| S243 | 5 | S241+S242 birlikte → ilk denemede SESSİZ (korpusta etiketsiz iki-işaretçi döngüsü yoktu); 12→14→12 döngüsü eklenince exit 124 asılma. İki koruma birbirini yedekler, birlikte kapılı | `calistir_chatgpt_kopru` (`ag17_test`) | Host |
| S244 | 12 | HTTP yol bileşeni sondaki `.` denetimi kaldırıldı → `http_test` exit 10 | `calistir_chatgpt_kopru` | Host |
| S245 | 15 | `paket.kem` SHA256 karşılaştırması kaldırıldı → bozuk paket `paket kuruldu bozuk`, kâhin AssertionError | `calistir_bm_x86_paket` | 1 |
| S246 | 10 | Süreç çıkışında `ksv_fdleri_birak` içindeki `kb_birak` atlandı → soket açık kaldı, kâhin FIN beklerken zaman aşımı | `calistir_bm_x86_soket` | 1 |
| S247 | 12 | Yönlendirme içi `yon>=5` sınırı gevşetildi → SESSİZ. Ölçülmüş fazlalık: döngü koşulu `iken yon<=5` ve sonraki `ver -40` aynı sınırı yeniden uygular | — | 1 |
| S247b | 12 | Sınır iki yerde birden 5→6 → yedinci istek `/yon6` gitti, kâhin altı istek bekliyordu | `calistir_bm_x86_http` | 1 |
| S248 | 6 | Parça yuvası yaşlanması kaldırıldı → `parca_test` exit 7 | `calistir_chatgpt_kopru` | Host |

## Dalga 18

Bir deneyin kâhini kırdığı ortam aşağıda belirtilmiştir. Ayrı sütunlarda aynı değişikliğin sessiz kaldığı düzenek ve çalıştırılmayan deney görülebilir. [Deney çıktıları ve süreler](../otomasyon/chatgpt/codex18_bulgular.md)

| Bölüm | Uygulanan değişiklik ve gözlenen sonuç |
|---:|---|
| 1 | 120 sn bekleme, 60 sn bütçede sıkı raporu rc=3 yaptı. Tablodan silinen kapı için bütçe eksik uyarısı geldi. |
| 2 | MSI temizliği atlandı. İşlev testi geçti, disk denetimi kalan dört dizini bildirdi. |
| 3 | Nesne girdisi ve MSI yaması ayrı ayrı anahtar dışında bırakıldı. İki yanlış isabet deneyi rc=1 verdi. |
| 4 | Bölünmüş hedeften bir senaryo çıkarıldı. Kapsam karşılaştırması eksik senaryoyu adlandırdı. |
| 5 | RTC'nin ilerlemediği iki deney ve hiç gelmeyen hazır işareti zaman sınırında kırmızı oldu. |
| 6 | İki kapıda aynı yazılabilir dizin kullanıldı. Statik denetim iki hedefi buldu. Paralel koşumda parser 2/15 ve checker 311/321 kaldı. |
| 7 | Sürücü eşleme satırı silindi. Seçici tam takıma geçti, beklenen seçimi sınayan kapı rc=2 verdi. |
| 9 | Yalnız MADT bit 1 açık host kaydı iki derleyicide rc=3 verdi. Etkin APIC 1'i çıkaran ayrı QEMU deneyi rc=1 verdi. |
| 10 | Yanlış SIPI sayfası onay süresini doldurdu. BSP yığınının tepesini bildiren aday, ilk SIPI'den önce reddedildi. |
| 11 | AP saatlerini durdurmak 159/0/0/0 tık ve rc=1 verdi. Paylaşılmış TSS adayı AP'ye yüklenmeden reddedildi. |
| 12 | Sayısal artışta kilit yokken 2.494.650 artış kaldı. Atomik önek kaldırılınca ilerleme durdu. Ters sıra hatası gerçek konukta panik verdi. |
| 13 | EOI kaldırılınca sonraki teslim −4 verdi. Mantıksal sıra numarasıyla adresleme seyrek APIC topolojisinde kırıldı. |
| 14 | Ayrı sayısal sahiplik deneyinde üç çekirdek aynı sahipliği aldı. Kâhin çakışmayı bildirdi. |
| 15 | Gerçek uzak INVLPG sonrasındaki onay kaldırıldı. Çerçevenin tahsis biti korundu ve bekleme −4 döndürdü. |
| 16 | İş çalma kapatıldığında tek CPU'da çalışma gözlendi. Göç denetimine eski CPU numarası verildiğinde konuk kullanıcı kipine dönmeden panikledi. |
| 17 | Son parçanın toplama işlemi kaldırıldı. Dilimler doğruyken toplam 1.575.661 oldu, beklenen 2.063.689. |
| 18 | Deney kilidinde kesmeli bekleyiş sahibini ve bekleyeni raporladı. Panik NMI yayını kaldırıldığında BSP durdu, üç AP'nin tıkları ilerledi. |

### Sessiz sonuçlar ve kanıt sınırları

- **9. bölüm.** MADT bit 1 denetimini kaldırmak QEMU firmware'inde sessiz kaldı. Verdiği her kayıtta bit 0 açıktı. Yalnız bit 1 taşıyan kayıtta host deneyi ayrımı gördü.
- **13. bölüm.** Mantıksal sıra numarası ve APIC kimliği ardışık topolojide eşitti. Yanlış adresleme o topolojide sessiz kaldı. Kimlikler 0,1,2,4,5,6 olduğunda aynı değişiklik yakalandı.
- **18. bölüm.** Sürüm imajında üç saniyelik bekleyiş panik üretmedi. Bekleme sayacı 1 oldu. Bu imajın beklenen davranışıdır.

### Ölçülmüş fazlalık

**10. bölüm, QEMU 8.2.2.** İkinci SIPI silinince altı açılış da geçti. İzole Bölüm 10 kaynağında iki SIPI de çıkarıldığında iki derleyicide AP onayı zaman aşımına uğradı ve iki vCPU'lu kapı rc=1 verdi. Bu QEMU topolojilerinde ilk SIPI yeterliydi. Fiziksel işlemci için ölçüm açıktır.

### Uygulanmayan deneyler

- **10 ve 11. bölümler.** AP'yi canlı BSP yığınında yürütme ve iki canlı çekirdeğe aynı TSS'i yükleyerek yığını bozma uygulanmadı. Ayrı TSS'li AP2'de kasıtlı çift hata denemesi QEMU iothread denetiminde sonlandı. Gerçek IST1 girişleri ayrıca dört işlemcide ölçüldü.
- **14, 15 ve 16. bölümler.** Canlı çerçeve ayırıcı kilidini kaldırma, uzak INVLPG'yi atlayıp eski eşlemeyi okuma ve göç sırasında canlı GS güncellemesini kapatma uygulanmadı. Yukarıdaki sahiplik, onay ve kimlik deneyleri ayrı sonuçlardır.
- 8, 19 ve 20. bölümlerde ayrıca sabotaj istenmedi.

## Dalga 19

| Bölüm | Değiştirilen koşul | Gözlenen sonuç |
|---|---|---|
| 1, 19, 20 | Taban, tam regresyon veya belge | Sabotaj tanımlanmadı. |
| 2 | GICv3 uyandırma, DTB sürüm seçimi, EOI ayrı ayrı | TCG’de zamanlayıcı sustu, yanlış sürüm seçildi veya ikinci tık gelmedi. Üç kapı kırmızı. |
| 3–4 | Olmayan KVM zorunlu kılındı, yanlış bitiş satırı seçildi, Spark KVM’e GICv2 verildi | Yürütücü, seri kapısı ve QEMU ilgili denemede hatayı bildirdi. |
| 5 | Kuyrukta iki işlemcinin hazır olmasını bekleme kaldırıldı | Tek host CPU’suna bağlanan aynı yükte 100 açılışın 77’si KISMI. Temiz imajda 0. |
| 6 | Sanal sayaç aralığı 62,5 MHz kabul edildi | KVM’de yaklaşık 1598 Hz, kapı kırmızı. TCG bu sabitle zaten 100 Hz üretti. |
| 7 | D-490 önbellek bakımını çıkartan imaj, temiz imajla karşılaştırıldı | 2/4 vCPU ile toplam 400 KVM açılışında da sonuç 20540. Fiziksel kanıt açık. |
| 8 | AP yığın çakışması ve CPU_ON hatası ayrı ayrı | Yığın ilk kullanımdan önce reddedildi. Başlatılamayan AP çevrimiçi sayılmadı. |
| 9 | Yalnız BSP’nin GICR kaydı uyandırıldı | TCGv3’te AP tıkları kayboldu. KVM’in VGIC modelinde kapı yeşil kaldı. |
| 10 | Bağımsız sayaç deneyinde atomik güncelleme kaldırıldı | Spark KVM’de üç koşumda sırasıyla 2, 0 ve 71 güncelleme kaybı. |
| 11 | Çağrı kesmesinin EOI adımı atlandı | TCG v2/v3 ve KVM v3’te ilk uzak yanıt geldi, ikinci çağrı tamamlanamadı. |
| 12 | AP heap kilidi çıkarıldı | KVM 4/8 vCPU’da sahiplik denetimi yazımdan önce durdurdu. Canlı çift sahiplik ölçülmedi. |
| 13 | Yalnız yerel TLBI içeren ayrı imaj | İkili komut denetimi reddetti. KVM’de eski çeviriyle veri erişimi denenmedi. |
| 14 | İş çalma kapatıldı | Dört süreç için gözlenen CPU maskeleri üç hücrede de [1, 1, 1, 1]. |
| 15 | Dört süreç tek CPU’ya bağlandı | KVM’de 1,018× hızlanma, 1,5× eşiğinin altında. |
| 16 | Panik duruş SGI’ı atlandı | Üç hücrede de yalnız panikleyen CPU durdu. Kalan üç işlemcinin tıkları ilerledi. |
| 17 | Hep ilk anahtar, önbelleği kapatma, sektör girdisini yerinde değiştirme | Üç host deneyi de rc=11. Sırasıyla dizin içeriği, ayrıştırma sayısı ve giriş bütünlüğü kapıları kırmızı. |
| 18 | Başlatılan iki bağlama aynı boş fd tablosu verildi | Adres sahipliği denetimi açılışta durdurdu. Normal fd kapısı tamamlanamadı. Açık dosya taşıyan canlı bir tablo paylaşılmadı. |

Her denemenin konuk/host çıktısı, hızlandırıcısı ve tekrar sayısı bölüm kaydında yer alır. [Dalga 19 bulguları](../otomasyon/chatgpt/codex19_bulgular.md)

## Dalga 20 deneyleri

| Bölüm | Ayrı imaj veya kopyadaki değişiklik | Ölçülen sonuç |
|---|---|---|
| 2 | MCS edinme bariyeri zayıflatıldı | 100 KVM açılışında kayıp gözlenmedi. Süre aşımı tanısının kaldırıldığı ayrı imajı tanı kapısı reddetti. |
| 3 | Bilet kilidinde STLR yerine STR | 20/20 sayım doğru. Fiziksel bellek sıralaması için bu ölçüm tek başına kanıt vermedi. |
| 4 | Yerel TLBI | Ayrılmış sayfalarda uzak CPU’nun 1000 AT/PAR_EL1 sorgusunda eski çeviri 0. Yerel kipte eski eşlemeyi veri yükleyerek kullanma deneyi uygulanmadı. |
| 5 | HCR_EL2.RW ayarı çıkarıldı | ELR 0x40080090, ESR 0x3a000000; tam OS son satırı gelmedi. |
| 6 | GPT başlık CRC karşılaştırması çıkarıldı | Bozuk başlıkla bölüm listesi tamamlandı, bağımsız kâhin kırmızı. |
| 7 | Ortak EROFS eşlemesi EIO oldu | x86 yazdene.elf çıkışı 0 yerine 23. |
| 8 | FAT zinciri sektörlerinin diske yazılması atlandı | Konuk başarı bildirdi, mcopy dosyayı okuyamadı (rc=1). |
| 9 | EFAULT yerine EINVAL | Aralık denetimi korunarak yapılan hata kodu deneyinde EL0 çıkışı 12. Çekirdek belleği okuma sabotajı uygulanmadı. |
| 10 | Kabul sırasında iki süreç aynı boş fd tablosunu istedi | İkinci sahip reddedildi. ARM FD KURULUM HATA. |
| 11 | mv kaynak silme adımı çıkarıldı | mdir kaynak girdisini de buldu. |
| 13 | 16550 yazmaç kayması sıfırlandı | İlk LSR adresi beklenen 0x16a00014 değerini sağlamadı. |
| 14 | 16550 sürücüsü QEMU PL011 tabanına bağlandı | Son ELF'teki LSR ve THR adresleri Spark beklenenlerinden ayrıldı. |
| 15 | Etkin kök değişiminde nesil artışı atlandı | İkinci kökte ilk kökün dizin görünümü okundu. |
| 16 | H13r önceki ölçüm kayıtları incelendi | S238, S239 ve S240 bu dalgada yeniden uygulanmadı. |

İlk taban ve Spark donanımını okuma bölümlerinde sabotaj istenmedi. [Koşumlar ve ölçüm sınırları](../otomasyon/chatgpt/codex20_bulgular.md)

## Dalga 21

| Bölüm | Değişiklik | Kapı | Gözlenen sonuç |
|---:|---|---|---|
| 1 | Stopped/farklı yuva atlamasını kaldır | xhci_qemu_model_test | Kırmızı, HATA[C çalıştır] tests/drivers/usb/xhci_qemu_model_test.kem exit=11 |
| 2 | Host Controller Event hatasını tüketip geç | xhci_qemu_model | Kırmızı, HATA[C çalıştır] tests/drivers/usb/xhci_qemu_model_test.kem exit=37 |
| 3 | Geciken port beklemesini kaldır | kök port zamanlaması | Kırmızı, HATA[C çalıştır] tests/drivers/usb/xhci_port_bekleme_test.kem exit=1 |
| 4 | Aynı yöndeki iki halkayı çakıştır | xhci_cok_uc | Kırmızı, HATA[C çalıştır] tests/drivers/usb/xhci_cok_uc_test.kem exit=1 |
| 5 | 0x21 için HID sınıf denetimini kaldır | x86_usb_matris | Kırmızı, KABUK HATA usb hid boyu |
| 5 | İki IN ucunu aynı DMA halkasına bağla | x86_usb_matris | Kırmızı, AssertionError: ('IN halkaları çakışıyor', 4, [66453568, 66453568]) |
| 6 | Hub değişim olayını yok say | x86_usb_cikar_tak | Kırmızı, AssertionError: ('cat /diskler/usb0p1/iz.txt', b'HATA usb zaman asimi KABUK_HAZIR ') |
| 7 | DSDT üst sınırını 65536 bayta indir | acpi_dsdt | Kırmızı, HATA[C çalıştır] tests/drivers/acpi/dsdt_alan_test.kem exit=1 |
| 7 | PM1 port yazımını kaldır | bm_x86_kapat | Kırmızı, subprocess.TimeoutExpired: Command '['qemu-system-x86_64', '-M', 'q35', '-m', '256M', '-vga', 'std', '-display', 'none', '-no-reboot', '-drive', 'if=pflash,format=ra |
| 8 | Erken IDT yüklemesini ilk adımdan sonraya taşı | x86_erken_gop | Kırmızı, AssertionError: erken_gop.py:29 kos.<locals>.<lambda>: 20 sn sınırı, süreç rc=None, son durum=None |
| 9 | Veri seçiminde aygıt eşitliğini kaldır | acilis_verisi | Kırmızı, HATA[C çalıştır] tests/drivers/fs/acilis_verisi_test.kem exit=2 |
| 10 | /ev bağını salt okunur yap | x86_kalici_ev | Kırmızı, AssertionError: ('yaz not.txt Kalici', b'KEMGU-OS kabuk v0 DISK USB KABUK_HAZIR /ev KABUK_HAZIR HATA bolum salt okunur KABUK_HAZIR ', b'KEMGU-OS kabuk v0 DIS |
| 11 | COM1 karalama sınamasını sürekli başarılı yap | x86_pc_genis | Kırmızı, AssertionError |
| 12 | USB yapılandırmasını birinciye sabitle | x86_ag_dayaniklilik | Kırmızı, AssertionError: ag_dayaniklilik.py:53 kos.<locals>.<lambda>: 25 sn sınırı, süreç rc=None, son durum=False |
| 13 | Aygıt yolu yerine ilk FAT32 bölümünü seç | x86_kok_guvenligi | Kırmızı, AssertionError: b'KEMGU-OS kabuk v0 DISK NVMe KABUK_HAZIR ' |
| 14 | RTC BCD dönüşümünü atla | x86_rtc_fat | Kırmızı, AssertionError: ('yaz saat.txt Deneme', b'KEMGU-OS kabuk v0 DISK USB KABUK_HAZIR HATA RTC yili FAT tarih araligi disinda KABUK_HAZIR ', b'KEMGU-OS kabuk v0 DIS |
| 15 | Ön plan Ctrl+C tüketicisini kaldır | x86_kabuk_gecmisi | Kırmızı, AssertionError: kabuk21_kahin.py:32 kos.<locals>.<lambda>: 6 sn sınırı, süreç rc=None, son durum=False |
| 16 | Üretilen imaj kopyasında tani=1 yerine tani=0 yaz | x86_tani_imaji erken seri satırı | Kırmızı, AssertionError: KIRMIZI: kabuk açıldı, beklenen TANI ACILIS kaydı yok |

17–20. bölümler için görev metni ayrı bir ürün sabotajı tarif etmiyor. Bu bölümlerin imaj, harita, regresyon ve belge kontrolleri ilerleme kaydında yer alır.

### Belge ve ölçüm araçlarının negatif kontrolleri

- Bölüm 17. HP seri kayıt bağlantısı değiştirildi. Çıktı `Eksik yerel belge: donanim/hp_x360_11/acilis_tani9.txt.eksik`.
- Bölüm 18. Üretilen kapı yüzeyi kopyasındaki USB satırı kaldırıldı. Çıktı `🔴 belgeler/KAPI_YUZEY_HARITASI.md bayat: python3 tools/kapi/yuzey_haritasi.py --yaz`.
- Bölüm 19. Gerçek süre kaydının kopyasındaki USB kapısı bütçeyi 1 sn aştı. Çıktı `04 dk 01 sn  %100.0  calistir_x86_usb_cikar_tak  ⚠ BÜTÇE (241.000 sn > 240 sn)`.
- Bölüm 20. USB olay belgesindeki envanter bağlantısı değiştirildi. Çıktı `Eksik yerel belge: KEMGU_OS_Sabotaj_Envanteri.md.eksik`.

## Dalga 24

| Bölüm | Değişiklik | Kapı ve gözlenen kırmızı |
|---|---|---|
| 1 | FIN tekrarını veya kısmi sıra aralığı çakışmasını sayma | Pcap ve konuk sayaçları ayrıldı. FIN deneyinde 5'e 4. |
| 2 | Disk önkoşulunun bütçesini, DNS kapısını veya ARM grup birliğini kaldır | Bütçe 610 yerine 296 sn. Seçim ve grup denetimleri rc=2 ve rc=1. |
| 3 | 64 MiB okumanın son baytını değiştir veya Make koluna fazladan hedef koy | İki QEMU derlemesinde konuk rc=16. Hedef kümesi rc=1. |
| 8 | Dokuzuncu TCP cevabının son baytını değiştir | `calistir_tcp_coklu`, iki derlemede konuk rc=6. |
| 9 | T1 DHCP ACK'sini gönderme | `calistir_dhcp_kira`, iki derlemede 7 sn sonunda rc=1. |
| 10 | Boşta HTTP süresini 3000 yerine 1000 tik yap | `calistir_http_kalici`, iki derlemede yanlış FIN zamanı. |
| 12 | USB depoya yazılan parçanın son baytını sıfırla | `calistir_usb_yuk`, iki derlemede konuk rc=16. |
| 13 | FTDI ürün kimliğini 6001 yerine 6002 kabul et | `calistir_seri_qmp`, iki derlemede `USB seri aygiti yok`. |
| 14 | Dosya zincirinde bir kümelik boy farkını kabul et | `calistir_fsck_qmp`, iki derlemede bozuk üçüncü bölümü sağlam saydı. |
| 15 | İmaja ikinci boş kümeyi ekle veya önbellek sınırını 256'ya indir | `calistir_disk_dolu`, iki derlemede ENOSPC beklentisi veya sektör sınırı. |
| 16 | Betik koşulunun çıkış kodunu ters yorumla | `calistir_bm_x86_boru`, iki derlemede `akis.ks` yanlış dala girdi. |
| 17 | Kısmi UTF-8'i kabul et veya kopyalanacak satır aralığını boşalt | Tampon testinde iki rc=3. x86 GOP ve ARM seri kapılarında dört rc=1. |
| 18 | Süreç dilimine 1 veya bellek hesabına 4096 bayt ekle | `calistir_ps_qmp`, iki derlemede QMP kayıtlarıyla karşılaştırma düştü. |
| 20 | ARM betik koşulunun çıkış kodunu ters yorumla | İki ARM KVM derlemesinde `AKIS.KS` yanlış dala girdi. |
| 21 | PIT kalibrasyonunda 10 yerine 60 kesme bekle | 650 ms eşiğinde C 1075,3 ms ve self-host 1139,5 ms konak medyanı. |

`python3 tests/drivers/dalga24_sabotaj.py --help` tekrar üretilebilen
denemeleri listeler. Araç kaynak değişikliğini geçici Git çalışma
ağacına uygular, sayar ve kapının beklenen davranış hatasını arar.

## Dalga 25

| Bölüm | Uygulanan bozma | Gözlem |
|---|---|---|
| 1 | TX bildirimini her tanımlayıcıdan sonra yap | C ve self-host 64 MiB kapısı bildirim oranında kırmızı |
| 2 | FAT zincirinin son işaretini denetleme | İki derlemede döngülü 64 MiB imajı beklenen G/Ç hatasını vermedi |
| 3 | FAT aralığına sonraki baytlar yerine ilk baytı kopyala | İki derlemede `cat` gövdesi farklı |
| 4 | Kabuk giriş sınırını yeniden 256'ya düşür | İki derlemede 255 baytlık adla dosya yazılamadı |
| 5 | Mevcut hedef dizinine doğrudan dosya gibi yaz | İki derlemede dizinler arası taşıma kırmızı |
| 6 | FAT ay alanının bitlerini eksik al | İki derlemede `ls -l` tarihi sanal RTC ile uyuşmadı |
| 7 | Yeni USB diskini kabukta kaydetme | İki derlemede hub arkasında tekrar takılan ortam okunamadı |
| 8 | USB tekerlek adımını sıfırla | İki derlemede GOP görüntüsü üç satır kaymadı |
| 9 | Eşleşme bulunsa da sıfır döndür | İki derlemede konsol araması beklenen satırı seçmedi |
| 10 | ABD düzeni seçimini yok say | İki derlemede aynı USB tuşu iki düzeni ayırt etmedi |
| 11 | 1024×768 kipini yanlış yükseklikle aç | İki derlemede bildirilen ve beklenen kip farklı |
| 12 | Canlı DNS kaydını boş göster | İki derlemede önbellek çıktısı tel kaydıyla uyuşmadı |
| 13 | HTTP dizin sıralamasını boş tamponla çağır | İki derlemede gerçek HTTP dizin sırası beklentiden farklı |
| 14 | `aktar al` komutunun indirme çağrısını geçersiz kıl | İki x86 derlemesinde alıcı komutu bilinmeyen komut hatası verdi |
| 15 | ARM iş çalmayı kapat | İki KVM derlemesinde dört sürecin maskesi `1` kaldı ve eşzamanlı dört vCPU görülmedi |
| 16 | ARM envanterinde her MAC baytını bir artır | İki KVM derlemesinde QEMU'nun MAC adresiyle konuk çıktısı uyuşmadı |
| Ek 1 | Takma ad çözümlemesini kapat | İki derlemede `gun merhaba` bilinmeyen komut hatası verdi |
| Ek 2 | Anahtar kelime rengini değiştir | İki derlemede QMP ekran karesi beklenen turkuaz rengi göstermedi |
| Ek 3 | Dosyalar arasında eşleşme sınırına eşitken taramaya devam et | İki derlemede `--sinir 1` ikinci dosyadan beklenmeyen eşleşme yazdı |

Kapıları yeniden koşmak için
`PYTHONDONTWRITEBYTECODE=1 python3 tests/drivers/dalga25_sabotaj.py --help`
kullanın.

## Dalga 27

| Bölüm | Uygulanan bozma | Gözlem |
|---|---|---|
| 1 | ext2 süper blok imzasının doğrulamasını çıkar | Bozuk imajı kabul eden iki okuyucuyu konak kâhini reddetti |
| 2 | Çift dolaylı tablonun ilk girdisini sabitle | 16 MiB okuma SHA-256 karşılaştırması kırmızı |
| 3 | ext2 dizin adını yalnız bayt boyuyla karşılaştır | İki QEMU konuğu yanlış harf büyüklüğündeki yolu kabul etti |
| 4 | Aritmetik sonucuna 1 ekle | İki QEMU konuğu 14 yerine 15 yazdı |
| 5 | İşlev sonunda kabuk ortamını geri yükleme | İki QEMU konuğunda dış değişken `dis` yerine `ic` kaldı |
| 6 | Burada-belgeyi süreç girdisine bağlama | İki QEMU konuğunda `kedi` çıkış kodu 6 verdi |
| 7 | Üretilen `pwd` yardımını değiştir | Üretecin kaynak eşitliği denetimi kırmızı |
| 8 | TCP tablo kapasitesini 31'e düşür | İki QEMU konuğunda 32. bağlantı sıfırlandı |
| 9 | UDP yanıt portunu bir artır | İki derleyicide dinleyen eş beklenen yanıtı alamadı |
| 10 | TX baytını RX baytından yazdır | İki konukta seri çıktı ve QMP/pcap sayaçları eşleşmedi |
| 11 | ARM FAT32 aşamalarındaki flush çağrısını çıkar | C ve self-host QMP 22 yazma ve 0 flush gösterdi |
| 12 | ARM NVMe isteğini LBA 17 yerine 18'den yap | İki derleyicide 1024 baytın FNV özeti değişti |
| 13 | Self-host çekirdeğinde kabuk damgasından önce 250 ms bekle | Konuk medyanı 641,1 ms ile 420 ms eşiğini aştı |
| 14 | GOP hata bölümünü kırmızı yerine boş çubuk renginde çiz | İki QEMU konuğunda hata rengi piksel karşılaştırması kırmızı |
| 15 | Kılavuzda SATA bölüm numarasını tek taraflı değiştir | Örnek ve gerçek QEMU kâhini girdisi eşleşmedi |
| Ek 1 | Regex eşleşmesini düz metin aramasına çevir | İki derleyicide desen eşleşme satırları yerine çıkış 1 verdi |
| Ek 2 | Satır numarası sütununu sıfır genişliğe indir | İki derleyicide QMP görüntü karşılaştırması kırmızı |
| Ek 3 | ext2 sembolik bağ çözümlemesini kapat | Göreli bağ okuması `ext2 okunabilir dosya degil` döndürdü |
| Ek 4 | ARM HTTP gövdesinin her baytında bir biti değiştir | İki derleyicide konak FAT32 bayt kâhini farkı gördü |

## Dalga 28

Her C/self-host satırı ayrı derlenmiş iki QEMU konuğunun
bozulan davranışa verdiği sonucu kaydeder.

| Bölüm | Bozma | Kırmızı sonuç |
|---|---|---|
| 1 | Grup boş blok ve inode sayaçlarını sabit tutma | C/self-host. `e2fsck -fn` grup farklarını bildirdi. |
| 2 | Dizin taşımasında yeni üst dizinin bağ sayısındaki artışı atlama | C/self-host. `e2fsck -fn` inode 16 bağ sayısını reddetti. |
| 3 | Blok tükenmesinde ENOSPC eşlemesini kaldırma | C/self-host. ELF çıkış durumu 0 yerine 4. |
| 4 | Arka plan bitiş bildirimini kaldırma | C/self-host. Uygulama yazdı, bildirim 15 sn içinde gelmedi. |
| 5 | Dizin sonundaki eğik çizgiyi kaldırma | C/self-host. Ekran kâhini `NOTLAR/` göremedi. |
| 6 | `-lt` karşılaştırmasını tersine çevirme | C/self-host. Beklenen `sayi-kucuk` satırı yok. |
| 7 | Çocuk süreçten ortam vektörünü kaldırma | C/self-host. Torun süreçte beklenen değerler yok. |
| 8 | USTAR okuma başlık sağlamasını kaldırma | C/self-host. Bozuk arşiv kabul edildi. |
| 9 | gzip CRC32 karşılaştırmasını kaldırma | C/self-host. Bozuk CRC kabul edildi. |
| 10 | USTAR yazma başlık sağlamasına bir ekleme | C/self-host. GNU tar çıkış 2. |
| 11 | `saat esitle` yönlendirmesini kaldırma | C/self-host. Beklenen zaman aşımı yerine kullanım hatası. |
| 12 | HTTP PUT sınırını 64 KiB yapma | C/self-host. Geçerli yükleme 413 döndürdü. |
| 13 | UDP 9000 kaydını tablodan çıkarma | C/self-host. Tel dönüşü var, kayıt yok. |
| 14 | ext2 sembolik bağlantı çözümünü kapatma | C/self-host. Göreli bağda içerik yerine hata. |
| 15 | ARM hızlı açılış yolunu durdurma | C 118,36 ms, self-host 116,97 ms; sınır 40 ms. |
| 16 | Geri tuşuna mevcut sayfayı yazdırma | C/self-host. İkinci sayfa yeniden yazıldı. |
| 17 | CSV karşılaştırmasını tersine çevirme | C/self-host. Python csv sırası tutmadı. |
| 18 | Örnekte kâhinde bulunmayan dosya adı | Kılavuz eşleme denetimi örneği reddetti. |
| 19 | QMP olayından sonra karşılama mesajını beklememe | Kâhin karşılama denetiminde kırmızı. |
| Ek 1 | gzip çıktısının CRC32 bitini değiştirme | C/self-host. `gunzip -t` çıkış 1. |
| Ek 2 | Boş sorguda ikinci Ctrl+R seçimini kaldırma | C/self-host. Eski komut 8 sn içinde çizilmedi. |
| Ek 3 | ext2 sayaç farkı kaydını kapatma | C/self-host. Dört fark kayboldu. |
| Ek 4 | ARM geri döngü RX baytını her pingde artırma | C/self-host. RX 296 yerine 298 bayt. |
| Ek 5 | Kabuk kırpmasını geçme ve ELF diliminde son baytı atlama | C/self-host. Komut ikamesi ve numara sütunu ayrı ayrı kırmızı. |

## Dalga 30

QEMU sütununda C bootstrap ve self-host turları ayrı çekirdek veya
kullanıcı programı ile çalışır. Değişikliklerin tamamı ölçümden sonra
geri alındı.

| Bölüm | Bozulan davranış | Kâhinin gözlemi |
| --- | --- | --- |
| 1 | Yenilemeye DHCP NAK döndürme | İki QEMU turunda yenileme beklenen ACK ile eşleşmedi. |
| 2 | DNS yanıtında RA biti açıldı | İki turda Python sorgucusu yanlış özyineleme bayrağını gördü. |
| 3 | CGI çıktı sınırı gevşetildi | İki turda Python istemcisi 413 yerine betik çıktısı aldı. |
| 4 | ISO büyük uçlu sektör adedi farklılığı kabul edildi | İki turda bozuk birim bağlandı. |
| 5 | ZIP saklı girdi CRC32 denetimi atlandı | İki turda bozuk girdi reddedilmedi. |
| 6 | FAT12 tek indisinin dört bitlik kaydırması kaldırıldı | İki turda çok sektörlü dosya bağımsız imajla eşleşmedi. |
| 7 | Aynı MAC ile USB dönüşünde statik IPv4 geri yüklenmedi | İki turda yeniden takma sonrası adres eşleşmesi kırmızı. |
| 8 | Yeni sanal konsol öncekinin ortamını devraldı | İki turda yalıtım denetimi önceki konsolun değerini gördü. |
| 9 | Dizi döngüsü yalnız ilk öğeyi aldı | İki turda ikinci ve üçüncü döngü satırları eksik. |
| 10 | İşlev erken dönüşte yürüyüşü durdurmadı | İki turda atlanması gereken satırlar yazıldı. |
| 11 | Dosyanın son LF'siz satırı atlandı | İki turda son satır eksik. |
| 12 | SHA-256 ilk tur sabiti değişti | İki turda konuk özeti GNU sha256sum ile eşleşmedi. |
| 13 | Ayın ilk haftası bir gün kaydırıldı | İki turda Python takvim modeliyle sütunlar farklı. |
| 14 | `-yeni` karşılaştırması tersine çevrildi | İki turda GNU find beklenen yeni dosya yerine eski dosya geldi. |
| 15 | ARM Echo kimliği eşitlik denetimi tersine çevrildi | İki turda geçerli ICMPv6 yankısı zaman aşımına uğradı. |
| 16 | ARM PCM çıkışı sıfırlandı ve ayrı turda çizgi rengi bir bit değişti | İki derleyicide WAV kaydında ölçülebilir PCM yoktu ve ayrı turlarda QMP piksel farkı görüldü. |
| 17 | Kılavuzdaki doğrulanmış DHCP örneğinin adresi değiştirildi | Konak örnek eşleme denetimi yeni satırı reddetti. |
| Ek 1 | Değişiklik zamanına eşit isteğe 304 verilmedi | İki turda Python istemcisi 200 gördü. |
| Ek 2 | Joliet tanımlayıcısı yok sayıldı | İki turda uzun ve Türkçe adlar birincil kısa adlara döndü. |
| Ek 3 | Yazılan ZIP CRC32 değeri bir bit değişti | İki turda `unzip -tq` arşivi reddetti. |
| Ek 4 | Konsol kopyalama işlemi panoyu boş bıraktı | İki turda panodan eklenen Türkçe metin eksik kaldı. |
| Ek 5 | CSV sütun süzgecinin koşulu ters çevrildi | İki turda satırlar ve Python Decimal toplamları farklıydı. |

## Dalga 31

QEMU satırları C bootstrap ve öz derleyicinin ürettiği
konuklarda ayrı ayrı kırmızı oldu. Sabotajlar ölçüm sonunda
geri alındı. Bölüm 18 ve 19 konak belge kapılarıdır.

| Bölüm | Bozulan davranış | Kâhinin gözlemi |
|---|---|---|
| 1 | Parola karma girdisinden tuz çıkarıldı | Python hashlib ile hesaplanan disk özeti farklıydı. |
| 2 | Yanlış parola gecikmesi sıfırlandı | İki doğrulama 10 ms civarında tamamlandı ve 400 ms alt sınırını sağlayamadı. |
| 3 | Ext2 kip maskesi denetimi kaldırıldı | Korunan dosya okundu. |
| 4 | Yönetici günlük zamanı sıfıra sabitlendi | FAT denetim satırının zaman alanı geçersizdi. |
| 5 | Yedek GPT başlık CRC'sinin bir biti çevrildi | Python iki başlıktan birinin CRC'sini reddetti. |
| 6 | Ext2 boş blok sayacı bir artırıldı | e2fsck sayacı düzeltme tanısı verdi. |
| 7 | İkinci RAID üyesine yazım kaldırıldı | Bağımsız ikinci disk imajı beklenen sektörle eşleşmedi. |
| 8 | PNG yığın CRC denetimi kaldırıldı | Bozuk dosya GOP çizimine geçti. |
| 9 | Kırpmada yatay başlangıç yok sayıldı | Python çıktı piksellerinde yanlış kaynak sütununu gördü. |
| 10 | Betikte hata_durdur kipi açılmadı | İlk hatadan sonra atlanacak komut çalıştı. |
| 11 | Zamanlanmış işin son tarihi şimdiki tike çekildi | Konak monoton saati komutun erken çalıştığını ölçtü. |
| 12 | Sondan geçmiş seçimi son kayda sabitlendi | !-3 yanlış komutu yürüttü. |
| 13 | Düzenleyicinin H tuşu eşleşmeyi değiştirdi | Atlanan satırın GOP pikselleri değişti. |
| 14 | Yılanın skor artışı kaldırıldı | İlk yemden sonra sayı glifi beklenenle eşleşmedi. |
| 15 | AC97 faz adımı iki katına çıktı | WAV FFT 750 Hz yerine 1500 Hz ölçtü. |
| 16 | ARM DHCP sunucu cevabı kesildi | Yerel eş OFFER beklerken zaman aşımına uğradı. |
| 17 | ARM arka plan işi uid 0 ile çalıştırıldı | Seri çıktı ada 1000 42 yerine ada 0 42 oldu. |
| 18 | Kılavuz örneğinde nvme0, nvme99 yapıldı | Tam komut satırı ilgili QEMU kâhininde bulunamadı. |
| 19 | Envanterin geçici kopyasından 16. satır çıkarıldı | Sıra denetimi eksik bölümü bildirdi. |
| Ek 1 | Hesap kilidi eşiği beşten altıya çıkarıldı | Beş hatadan sonra doğru parola oturum açtı ve x86 ile ARM kâhinleri kırmızı oldu. |
| Ek 2 | Paketli PNG palet indeksi sıfıra sabitlendi | İki GOP kâhini ilk paletli görüntünün piksellerini reddetti. |
| Ek 3 | Arka planda kopyalanmış sektöre gelen yeni yazım hedeften çıkarıldı | İki QEMU turunda hedefte eski sektör kaldı. |
| Ek 4 | Yılan rekor yazımı başarı koduna çevrildi | GOP rekoru çizse de iki bağımsız FAT okuyucusu boş skor kaydını reddetti. |
| Ek 5 | Büyütülen ext2'nin grup boş blok sayacı bir artırıldı | İki e2fsck denetimi 7.925 kayıtlı bloğa karşı 7.924 blok saydı. |

## Dalga 33

Donanım ve kullanıcı programı satırları C bootstrap ve öz derleyici
konuklarında ayrı ayrı sınandı. Belge satırları konakta denetlendi.
Ölçümden sonra kaynaklar geri yüklendi. Ayrıntılı çalışma kayıtları
[Dalga 33 ilerleme notunda](../docs/drivers/codex33_ilerleme.md).

| Bölüm | Bozulan davranış | Kâhinin gözlemi |
|---|---|---|
| 1 | İkinci ve sonraki 9P okumalarının başlangıcı bir bayt ileri alındı | İki konukta çok parçalı okuma konak dosyasıyla eşleşmedi. |
| 2 | 9P üzerinden yazılan baytlar sıfırlandı | Her iki konak dosyası ilk yazma sonrasında farklıydı. |
| 3 | Sonuçlar tüm poll istekleri doğrulanmadan yazıldı | İki konukta geçersiz maske önceki kaydı değiştirdi ve program 41 ile çıktı. |
| 4 | Odak seçimi kaldırıldı | İki GOP kâhini ilk odak karesini reddetti. |
| 5 | Odaktaki terminalin çalışma dizini öbür terminale kopyalandı | İki kâhin bağımsız `pwd` çıktısını reddetti. |
| 6 | Görev çubuğu düğmesinin odak değişimi kaldırıldı | İki GOP kâhini görev çubuğu ve pencere odağı farkını yakaladı. |
| 7 | XTS kaydırma polinomu değiştirildi | İki konuk da çözülen ext2 süper blokunu reddetti. |
| 8 | Şifreli dosya akışı şifreleme katmanından ayrıldı | FAT32 akış denemesi iki konukta 5 ile çıktı. |
| 9 | İstemin dizini sabitlendi ve yeşil dosya rengi kaldırıldı | Ayrı turlarda iki kâhin yanlış dizini ve yanlış çalıştırılabilir dosya rengini yakaladı. |
| 10 | Kitaplık geri alması kaldırıldı ve özyineleme sınırı dokuza çıkarıldı | Ayrı turlarda iki kâhin değişen işlevi ve dokuzuncu çağrıyı reddetti. |
| 11 | Kayan bölüm ölçeği bozuldu ve metin biçiminde yuvarlama kaldırıldı | İki konukta `1/3` ve 3,256 sayısının iki basamaklı çıktısı bağımsız Decimal sonucu ile eşleşmedi. |
| 12 | Notun içerik alanındaki arama kaldırıldı | İki konukta `notlar ara ağaç` beklenen kayıtları vermedi. |
| 13 | Takvim hatırlatmasının tik ölçeği onda bire indirildi | İki konukta hatırlatma konak saatinde yaklaşık 2,18 saniyede erken geldi. |
| 14 | ARM 9P yanıtı bir bayt kaydırıldı ve UDP okunabilirliği gizlendi | Ayrı turlarda iki konuk bağlamayı reddetti ve EL0 poll sınaması 26 ile çıktı. |
| 15 | ARM ext3 yaması, kilit çakışması ve bir yazmacın geri yüklemesi bozuldu | İki konuk yeni ext3 dosyasını göremedi. EL0 kâhini `ARM KILIT 3 8` ve `ARM SINYAL 23 30` gördü. |
| 16 | Tablet yatay koordinatı yarıya indirildi | İki ARM RAMFB kâhini ilk hareketin piksellerini reddetti. |
| 17 | Bir kılavuz işareti kaldırıldı ve örnek komut değiştirildi | Konak denetimi işaretsiz bloğu ve kâhinsiz komutu ayrı ayrı reddetti. |
| 18 | Envanterin geçici kopyasından 16. bölüm çıkarıldı | Konak sıralama denetimi eksik bölüm nedeniyle durdu. |
| Ek 1 | 9P nitelik yanıtında üç damganın saniyesi erişim alanına sabitlendi | İki mimaride iki derleyicinin `stat` çıktısı konak zaman damgalarıyla eşleşmedi. |
| Ek 2 | Sürüklenen pencerenin genişliği asgari değere sabitlendi | GOP ve RAMFB kâhinleri iki derleyicide de büyütülen çerçeveyi reddetti. |
| Ek 3 | Yeni başlık eski parolayla sarıldı | İki NVMe konuğu eski parolayı kabul edince seri kâhin beklenen ret yanıtını bulamadı. |
| Ek 4 | Yazılan dizin kaydının aday maskesi sıfırlandı | İki konukta `notlar ara ağaç` beklenen iki notu vermedi. |
| Ek 5 | Ağ bağlantısı bağlıya sabitlendi ve ayrı turda ACPI güç olayı gizlendi | İki derleyicide QMP'nin bağlantı kesintisi ve güç olayıyla değişen GOP simgeleri beklenen pikselleri vermedi. |

## Dalga 34

QEMU satırları C bootstrap ve öz derleyiciyle ayrı ayrı sınandı.
Belge kapıları konakta çalıştı. Kaynak değişiklikleri denemelerin
ardından geri alındı. Komutlar ve ölçümler
[Dalga 34 ilerleme kaydında](../docs/drivers/codex34_ilerleme.md).

| Bölüm | Bozulan davranış | Kâhinin gözlemi |
|---|---|---|
| 1 | İstemcinin gzip açma dalı kapatıldı | İki konuk da 84.929 yerine 760 bayt bildirdi. |
| 2 | Sunucunun gzip seçimi kapatıldı | Curl ve Python kâhinlerinde Content-Encoding eksildi. |
| 3 | Sunucunun aralık başlangıcı bir bayt ileri alındı | İki 206 gövdesi Python dilimine uymadı. |
| 4 | GIF paletinde kırmızı ve mavi yer değiştirdi | İki GOP kâhini ilk kareyi reddetti. |
| 5 | JPEG çıktı kanalları ters çevrildi | İki GOP kâhininde 4:4:4 piksel farkı eşiği aşıldı. |
| 6 | Sıralama tekrar süzgeci kaldırıldı | İki FAT32 çıktısında fazladan satır bulundu. |
| 7 | Genel değiştirme kapatıldı | İki GNU sed karşılaştırmasında satırda değişmemiş eşleşmeler vardı. |
| 8 | Alan numarası bir artırıldı | İki GNU awk karşılaştırmasında yanlış sütun yazıldı. |
| 9 | Syscall dönüşü sıfırlandı | İki kâhin bilinen dönüşleri ve hata kodlarını reddetti. |
| 10 | Günlük eşik süzgeci kaldırıldı | İki uyarı görünümünde bilgi satırları çıktı. |
| 11 | Ağ sayaç toplamı sıfırlandı | İki GOP kâhini HTTP yükünde ağ grafiğini bulamadı. |
| 12 | TOPLA aralığının son satırı atlandı | İki QEMU konuğunda Decimal toplamı farklıydı. |
| 13 | Kelime puan artışı kaldırıldı | İki GOP testinde ilk doğru seçimden sonra beş puan görülmedi. |
| 14 | ARM aralık yanıtı 200 olarak gönderildi | Python iki konukta 206 yerine 200 aldı. |
| 15 | ARM görüntüde mavi kanal ters çevrildi | İki RAMFB kâhini ilk GIF'i 255 tepe farkıyla reddetti. |
| 16 | Örnek komuttaki doğrulanmış görüntü adı değiştirildi | Kılavuz eşleme denetimi kâhinde bulunmayan satırı reddetti. |
| 17 | Geçici envanter kopyasından bir bölüm çıkarıldı | Sıralama denetimi eksik bölümü reddetti. |
| Ek 1 | PNG genişliği bir artırıldı | İki Pillow kâhini FAT32 çıktısını reddetti. |
| Ek 2 | Yakalama seçimleri birinci gruba sabitlendi | İki GNU sed kâhini değişmiş metni reddetti. |
| Ek 3 | İz adet artışı devre dışı bırakıldı | İki kâhin 37 ABI sorgusuna karşı 1 gördü. |
| Ek 4 | Negatif sütunun rengi pozitif renge çevrildi | İki GOP kâhini negatif piksel alanını bulamadı. |
| Ek 5 | SOF2 tanısı genel kare hatasına çevrildi | İki QEMU kâhini ilerlemeli JPEG tanısını bulamadı. |

## Dalga 35

QEMU mutasyonları C bootstrap ve öz derleyiciyle ayrı ayrı çalıştırıldı.
Kılavuz ve envanter denetimleri konakta çalıştırıldı. Ölçümler ve günlükler
[Dalga 35 ilerleme kaydında](../docs/drivers/codex35_ilerleme.md).

| Bölüm | Bozulan davranış | Kâhinin gözlemi |
|---|---|---|
| 1 | x86 FAT32 çağrı tahsisleri kabuk bölgesine döndürüldü | 279.825 bayt/tur, 4.096 bayt/tur sınırını aştı. |
| 2 | TCP gönderimi ve boru okuması ayrı ayrı sıfırlandı | İlk turda TCP 34 ve boru 42 hata kodları görüldü. |
| 3 | DNS önbellek süresi sıfırlandı | İkinci sorgu saklanan adres yerine değişen adresi aldı. |
| 4 | İstemci yeniden bağlanması ve sunucu kalıcı bağlantısı ayrı ayrı kapatıldı | Üçüncü URL gelmedi ve curl bağlantı sayısı 1/1/1 oldu. |
| 5 | `okubag` son sembolik bağı da izledi | Kısa hedef yerine normal dosya tanısı döndü. |
| 6 | FAT32 uzun ad sağlama toplamının bir biti değiştirildi | Uzun adla aranan dosya bulunamadı. |
| 7 | Taşıma olayı `YAZ` olarak bildirildi | Beklenen FIFO sırası ve olay türü uyuşmadı. |
| 8 | Yuva iade edilirken tamamlanan iş kaydı silindi | Yeniden kullanım sonrasında `isler` satırı kayboldu. |
| 9 | Önceki Tab tamamlama gövdesi geri getirildi | İmleç ortasındaki tamamlama bilinmeyen komut üretti. |
| 10 | Tam boyut eşiği dahil edildi ve ayrı koşumda sıralama ayıracı yok sayıldı | GNU find fazladan dosya, GNU sort farklı bayt dizisi gördü. |
| 11 | Bırakma raporundaki son hareket atlandı | GOP çerçevesi beklenen 292×172 piksele ulaşmadı. |
| 12 | Çift tıklama kapatıldı | GOP kâhini alt dizin satırını bulamadı. |
| 13 | PNG yatay örneği ilk sütuna sabitlendi | Kaynakla ölçeklenmiş piksel dizisi uyuşmadı. |
| 14 | Deflate sonrası CRC karşılaştırması kaldırıldı | Bozuk ZIP kabul edildi. |
| 15 | Eski imleç kaydı ve aynı baytların geçmişe eklenmesi ayrı ayrı geri getirildi | İmleç ve kayıt durumu piksel karşılaştırmaları düştü. |
| 16 | ARM FAT32 çağrılarının geçici bölge yönlendirmesi kapatıldı | 32.792 bayt/tur, 4.096 bayt/tur sınırını aştı. |
| 17 | ARM CRC, boyut eşiği, son bağı izleme ve DNS TTL ayrı ayrı bozuldu | Bozuk ZIP kabul edildi, eşik dosyası listelendi, hedef okunamadı ve önbellek isabeti kayboldu. |
| 18 | HTTP örneği kâhinsiz bırakıldı ve ayrı kopyada örnek yolu değiştirildi | Kılavuz denetimi iki geçici kopyayı da reddetti. |
| 19 | Envanterin geçici kopyasından 16. bölüm çıkarıldı | Sıralama denetimi eksik bölümü reddetti. |
| Ek 1 | ARM PTR yanıtı AAAA olarak ayrıştırıldı | İki konuk da doğrulanmış PTR yanıtını geçersiz saydı. |
| Ek 2 | Dosya taşıma çağrısı başarı döndüren boş işlemle değiştirildi | İki GOP kâhini taşımadan sonra dizin satırını yanlış yerde gördü. |
| Ek 3 | ZIP kipi depolamaya ve ayrı kopyada tekrar penceresi tek bayta döndürüldü | Python `zipfile` farklı yöntemi ve ayrı koşumda büyüyen arşiv üyesini reddetti. |
| Ek 4 | ARM `bekle` komut yönlendirmesi kaldırıldı | İki seri kâhin iş numarası tanısı yerine bilinmeyen komut gördü. |
| Ek 5 | Dizin izleme derinliği sıfırlandı | İki FIFO kâhini alt dizin işlemlerinin eksik kaldığını gösterdi. |

## Dalga 36

QEMU ve KEMGU birim mutasyonları C ve öz derleyiciyle ayrı çalıştırıldı.
Kılavuz ve envanter denetimleri konakta çalıştırıldı. Ölçümler ve günlükler
[Dalga 36 ilerleme kaydında](../docs/drivers/codex36_ilerleme.md).

| Bölüm | Bozulan davranış | Kâhinin gözlemi |
|---|---|---|
| 1 | Seri sol oku sağa yönlendir | Satır düzenleme iki derleyicide yanlış bayt üretir  |
| 2 | Panik bitiş işaretini çıkar | PTY kâhini tam işareti iki derleyicide bulamaz  |
| 3 | EFI ELF sihir denetimini kaldır | Bozuk PXE ve HTTP Boot imajı iki derleyicide kabuğa ulaşır  |
| 4 | PCI sınıfını sıfırla | Donanım raporu iki derleyicide NVMe adını kaybeder  |
| 5 | S5 çağrısını kaldır | İki QMP kâhini 10 sn sonra `running` görür  |
| 6 | Gigabit bağlantıyı 100 Mbps bildir | İki birim çalıştırması `exit=9` döndürür  |
| 7 | T2 işlem kimliğini değiştirme | İki birim çalıştırması `exit=12` döndürür  |
| 8 | DECSTBM yerine tüm ızgarayı kaydır | x86 ızgarası sabit başlığı iki derleyicide kaybeder  |
| 9 | Masaüstü gliflerini tek renge zorla | İki GOP kâhini camgöbeği dizin piksellerini bulamaz  |
| 10 | Küçük harflerin denetim baytını bir artır | İki derleyicide Ctrl+C için `03` bekleyen test düşer  |
| 11 | ChaCha başlangıç sabitinin bir bitini çevir | İki derleyicide RFC blok, akış ve tek kullanımlık anahtar uyuşmaz  |
| 12 | SHA-512 başlangıç sabitinin bir bitini çevir | SHA-512 ve HMAC iki derleyicide uyuşmaz  |
| 13 | Montgomery merdiveni sabitini bir artır | İki derleyicide yedi X25519 karşılaştırması düşer  |
| 14 | DRBG'yi aynı bloğa zorla | İki derleyici ve iki CPU kipinde tekrar hatası ve kilitlenme  |
| 15 | Kılavuzdaki `ag durum` girdisini boz | İki derleyicide seri koşucu ağ durumunu göremez  |
| 16 | HTTP verisinde tek baytı değiştir | İki derleyicide FAT32 SHA-256 kaynakla uyuşmaz  |
| 17 | ARM kaydırma bölgesini tüm ekrana genişlet | C ve öz ARM ızgarasında sabit başlık kaybolur  |
| 18 | Ağdan açılış kılavuz örneğini değiştir | Kılavuz denetimi karşılığı olmayan komutu reddeder  |
| 19 | Geçici envanter kopyasından 16. bölümü çıkar | Sıralama denetimi eksik bölümü reddeder |
| Ek 0 | RNDIS veri ofsetini 36'dan 35'e indir | İki `usb-net` konuğu DHCP kirası alamaz |
| Ek 1 | SSH değişim özetinde açık anahtar sırasını değiştir | Her iki konuk OpenSSH'nin Ed25519 imzasını reddeder |
| Ek 2 | Ctrl+Shift+V yapıştırma çevrelemesini kaldır | İki terminal çocuğu `ESC` yerine pano metninin ilk baytını alır |
| Ek 3 | Seri dosya başlığındaki CRC32'nin bir bitini çevir | İki konak alıcısı aktarımı reddeder ve eski hedefi korur |
