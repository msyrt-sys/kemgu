# KEMGU OS x86_64 mimarisi

## Firmware devri

UEFI, ESP içindeki `EFI/BOOT/BOOTX64.EFI` dosyasını çalıştırır. Köprü GOP kipi, ACPI kökü, yükleyicinin adresleri, açılış bölümünün aygıt düğümü ve son bellek haritasını çekirdeğe verir. Çekirdek fiziksel haritada firmware, aygıt, görüntü, framebuffer ve bilgi yapısını korur. Çerçeve ayırıcısı kullanılabilir düşük belleği yönetir. OVMF yükleyiciyi 4 GiB üzerine yerleştirdiğinde bu aralık ayırıcının dışındadır. [EFI köprüsü](../boot/efi/stub.c) · [Harita](../drivers/acilis/uefi_harita.kem) · [Fiziksel tahsis](../runtime/mimari/x86_64/kem_bellek_harita.kem)

ACPI tablolarından MADT kesme yolları ve FADT güç bilgisi okunur. PCI taraması depolama denetleyicilerini ve xHCI'yi tanır. Kabuk USB ve PS/2 girişini seçer, disk bölümlerini tanımlayıp UEFI kimliğiyle açılış kökünü eşler. Seri kayıttaki `ACILIS_TSC` değerleri aynı başlangıca göredir. `donanim` aygıt dökümünü, `log` çekirdek mesajlarını gösterir. [ACPI](../runtime/mimari/x86_64/kem_acpi_uefi.kem) · [Kabuk](../test/ornekler/kem_os_x86_kabuk.kem)

## Sürücü ve dosya katmanları

`drivers/` altındaki durum makineleri gelen baytları veya tamamlanmış isteği yorumlar. Çekirdekteki yürütücü port, MMIO ve DMA işlemlerini uygular. xHCI olay halkasındaki HID ve USB depolama tamamlamaları aynı tüketiciden geçer. Blok katmanı mantıksal sektörlerle çalışır. GPT/MBR kimliği ile FAT32 başlangıç sektörü belirlendikten sonra kabuk ve kullanıcı fd çağrıları aynı FAT32 okuyucu ve yazma planını kullanır. ESP salt okunurdur. Kullanıcının yazılabilir bağladığı veri bölümünde FAT kopyaları ve dizin kayıtları eşitlenir. [USB sürücüleri](../drivers/usb) · [Blok yürütücüsü](../test/ornekler/kem_os_x86_blok_ortak.kem) · [Dosya çağrıları](../test/ornekler/kem_os_x86_vfs_ortak.kem)

### Yeni sürücü ekleme

Aygıtın kayıtlarını ve durum geçişlerini `drivers/` altında tanımlayın. Durum makinesine son G/Ç yanıtını verin. Bir sonraki isteği, tamamlanmayı veya açıklamalı hatayı döndürsün. Gerçek port, MMIO ya da DMA erişimini x86 yürütücüsüne bağlayın. Örneğin AHCI durum makinesini hem sahte aygıt hem de gerçek QEMU modeli aynı girişten çalıştırır. Her beklemeye aygıt durumu için üst sınır koyun. [AHCI durum makinesi](../drivers/ahci/cekirdek.kem) · [G/Ç yürütücüsü](../runtime/mimari/x86_64/kem_gc_yurut.kem)

Saf testleri `tests/drivers/` altına ekleyin. Yeni test dizinini Makefile'daki `CHATGPT_TESTLER` listesine dahil edin. `make calistir_chatgpt_kopru` ile testleri çalıştırıp çıkış kodlarını denetleyin. QEMU aygıtı için gerçek G/Ç senaryosu ekleyin. Disk yazan bir sürücüde konuk kapandıktan sonra host üzerinden yazılan ve korunması gereken baytları denetleyin. [AHCI host testleri](../tests/drivers/ahci) · [QEMU koşumu](../test/bm_x86_ahci_harness.sh)

## Kesme ve süreçler

IDT ve TSS denetimi çekirdek girişinde kurulur. IOAPIC, PS/2 IRQ1 ve IRQ12'yi hedef vektöre yönlendirir. Gerçek zamanlı kesme işleyicisi gelen baytı halkaya ekler. Tuş ve fare paketleri tüketici bağlamında çözülür. xHCI MSI-X vektörü 65 kullanır. PIT ile kalibre edilen LAPIC dilimi 10 ms'dir. Kullanıcı `int 0x80` ile hizmet ister. Her süreç kendi CR3 kökü, kullanıcı yığını ve ELF sayfalarıyla çalışır. Uyku, girdi, çocuk veya boru bekleyen süreç hazır kuyruğuna koşulu gerçekleştiğinde döner. Son çalışan ön plan süreci ekranı ve klavyeyi kullanır. Çıkışta fd uçları ve fiziksel çerçeveler bırakılır. Ebeveyn sonuç kaydını toplar. [Giriş koçanları](../boot/start_x86_64.S) · [APIC](../runtime/mimari/x86_64/kem_apic_hw.kem) · [Süreç adres alanı](../runtime/mimari/x86_64/kem_surec_hw.kem)

BSP, MADT listesindeki etkin işlemciler için düşük bellekte bir trampolin kurar. Her AP kendi GS kaydı, GDT, TSS, IST yığınları ve LAPIC zamanlayıcısıyla çalışır. IDT ortaktır. Hazır süreç yerel kuyruktan seçilir. Yakınlığı uygun bir süreç başka bir kuyruğa geçebilir. Kullanıcı kodu işlemcilerde eşzamanlı yürür. Aygıt işlemlerini ve sistem çağrısı hizmetlerini BSP sıraya alır. Kabukta `islemci` ile her işlemcinin APIC kimliğini, yerel tıkını, PID sayısını ve boşta yüzdesini okuyabilirsiniz. [SMP mimarisi ve ölçümleri](KEMGU_OS_SMP.md)

## PCI, bellek ve güç

MCFG bir kesim 0 penceresi verirse çekirdek ECAM kullanır. MCFG bulunmayan makinede CF8/CFC ilk 256 baytı sağlar. Köprülerin ikincil ve alt veri yolları izlenir. BAR boyutu ölçülürken I/O ve bellek çözme geçici olarak kapatılır, 64 bitlik BAR iki yarısıyla geri yüklenir. Aygıt MMIO sayfaları UC olarak eşlenir. GOP için IA32_PAT girdisi 7 WC yapılır. Yalnız framebuffer içindeki 4 KiB yapraklarda PAT, PCD ve PWT birlikte kurulur.

`kesme_kaydet` vektörü bir işleyici kimliğine bağlar. `kesme_ayir` boş vektörü ayırır, `kesme_birak` kaydı kaldırır. IRQ1, IRQ12, LAPIC ve xHCI sabit vektörlerle aynı sayaç tablosundadır. AHCI MSI ve NVMe tamamlanma kuyruğu 1 MSI-X kullanır. Beklenen kesme gecikirse sürücü bunu bildirir ve donanım durumunu yoklar. AHCI, NVMe ve USB BOT hatalarında ilk istekten sonra en fazla üç yeniden deneme vardır. USB BOT aygıtından hata nedeni REQUEST SENSE ile okunur.

xHCI hub sürücüsü port gücünü, bağlantı değişimini, sıfırlamayı ve alt aygıt hızını yönetir. Rota kök porttan başlar, her hub için dört bitlik port numarası ekler. Düşük veya tam hızlı aygıtta yüksek hızlı hub'ın işlem çeviricisi bilgisi yuva bağlamına yazılır. Çıkarılan aygıtın eski tanıtıcısıyla yapılan erişim hata verir.

Açılış bölümünde `ramdisk.img` varsa çekirdek, dosyayı kendi FAT okuyucusu üzerinden bitişik fiziksel çerçevelere yükler. İçindeki GPT/MBR bölümleri `/diskler/ram0pN` altında görünür. Yazılar bellekteki imaja gider. Ayrı bir bağlama noktası olan `/ram` açılışta boştur. Dosya verisi sekiz çerçeve, toplam 32 KiB kullanabilir. İki alan da kapanışta bırakılır.

`kapat` önce kirli dosya sistemlerini eşitler. FADT'den bulunan DSDT içindeki tanınan AML `_S5_` paketi PM1a ve varsa PM1b uyku türlerini sağlar. Çekirdek türü ve SLP_EN bitini yazar. S5 eksikse veya makine kapanmazsa tanı mesajından sonra kapanış yedeğine geçer. `yenidenbaslat` FADT reset, 8042 ve son işlemci sıfırlama yolunu izler.

## Ağın iki mimaride çalışması

x86_64 üzerinde PCI veya USB CDC-ECM sürücüsü, AArch64 virt makinesinde virtio-mmio RX/TX halkaları Ethernet çerçevelerini taşır. Her iki çekirdek aynı `drivers/ag` paketinden Ethernet, ARP, IPv4, ICMP, DHCP, TCP ve HTTP kodunu derler. x86 zamanlayıcıları kalibre edilmiş sayacı, ARM ise CNTVCT_EL0 ve CNTFRQ_EL0 değerlerini milisaniyeye dönüştürür.

x86 kullanıcı programları süreç fd tablosu üzerinden soketlere erişir. Hazır olan fd'ler bekleyen süreci uyandırır. ARM sınama imajı TCP ve HTTP işlemini çekirdek içinde başlatır. `calistir_bm_x86_ag_iki` bir x86 ve bir ARM konuk arasında iki yönlü TCP içeriğini ve ARM diskine yazılan sonucu karşılaştırır.

## Kabuk komutları

Aşağıdaki açıklamalar `yardim <komut>` ile okunabilir. Yalın program adları boru hattında aranır. Tek program için `baslat` komutu aynı aramayı yapar. Bir hat en fazla üç program içerir. `<` ilk aşamanın girdisini, `>` ve `>>` son aşamanın çıktısını açar. `>` dosyayı keser, `>>` sonuna ekler. Bir borudaki son yazıcı kapanınca okur kalan veriyi ve ardından EOF'u alır.

Komutların kısa açıklamaları [kullanıcı kılavuzundaki başvuruda](KEMGU_OS_Kullanici_Kilavuzu.md#kabuk-komut-başvurusu) yer alır.

### x86 UEFI açılışında tanı ve veri bağları

EFI stub'u GOP çerçeve tamponunun tanımını, firmware bellek haritasını ve açılış aygıt yolundaki bölüm kimliğini çekirdeğe iletir. `KEMGU/AYAR.TXT` içindeki `tani=1` erken metin çıktısını açar. Erken IDT, normal kesme ve heap kurulmadan önceki istisnalarda vektör, hata kodu, RIP, CR2 ve adım değerini görüntüler.

Açılış bölümü tekil olarak eşleştiğinde ESP kökte okunur. Aynı fiziksel aygıttaki tek FAT32 veri bölümü `/ev` olur. Kirli veri bölümü salt okunur kalır. Diğer bağlar `/diskler` altında görünür. Kullanıcı bir veri bölümüne yazma iznini `bagla yaz <ad>` ile verir. Günlükler açılış diskinin veri bölümündeki `/kayit` dizininde, kabuk geçmişi `/ev/.gecmis` dosyasındadır.

Fiziksel makine gözlemleri, açık hipotezler ve deneme adımları [donanım yol haritasında](KEMGU_OS_Donanim_Yol_Haritasi.md) ve [USB deneme kılavuzunda](KEMGU_OS_Gercek_Donanim_Kilavuzu.md) yer alır.
