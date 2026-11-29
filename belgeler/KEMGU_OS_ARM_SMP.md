# KEMGU-OS ARM64 çok çekirdek desteği

Aynı çekirdek imajı QEMU virt üzerinde GICv2 veya GICv3 ile açılır. Başlangıç işlemcisi (BSP), konuk aygıt ağacından kesme denetleyicisini, PSCI çağrı yöntemini ve işlemci listesini okur. Spark üzerindeki KVM konuğu GICv3 ve EL1 kullanır. İki TCG hücresi cortex-a72 modeliyle çalışır. Açık EL2 girişli duman imajı geçti. Tam OS, aynı EL2 denemesinde MMU fazında eşzamanlı istisna aldı. [Önyükleme ve sayaç ölçümleri](../otomasyon/chatgpt/codex19_bulgular.md)

## İşlemcinin çevrimiçi olması

BSP, etkin CPU düğümlerinin MPIDR afinitelerini toplar. İkincil işlemcinin (AP) ham kaydını ve yığınını hazırlar, ilk kayıt satırını uyum noktasına kadar temizler ve PSCI CPU_ON çağrısını DTB’de belirtilen HVC veya SMC ile yapar. AP kendi yığınına geçmeden çakışma denetimini yapar. BSP’nin sayfa tablosunu ve bellek özniteliklerini yükler, FP erişimini ve yerel VBAR/TPIDR yazmaçlarını kurar. BSP, çevrimiçi bayrağını acquire ile okuyunca AP’nin release ile yayımladığı alanları kullanabilir. Tek CPU’lu açılış AP kaydı ayırmaz. [PSCI ve kayıtlar](../runtime/mimari/arm64/kem_smp_hw.kem) · [İkincil giriş](../boot/start_aarch64.S)

| DTB’de seçilen denetleyici | Yerel kesmeler | İşlemciler arası kesme |
|---|---|---|
| GICv2 | Bankalı GICD ve GICC MMIO, IAR ve EOIR | GICD_SGIR, yerel ITARGETSR hedef biti |
| GICv3 | GICD ve Device eşlemeli GICR, Group 1 NS, ICC_IAR1_EL1 ve ICC_EOIR1_EL1 | ICC_SGI1R_EL1, hedef MPIDR afinitesi |

GICv3 yeniden dağıtıcısı GICR_TYPER afinite alanından bulunur. Her işlemci kendi GICR_WAKER kaydını uyandırır, PPI 27’yi etkinleştirir ve sanal zamanlayıcı aralığını yerel CNTFRQ_EL0 değerinden hesaplar. Böylece TCG’deki 62,5 MHz ve KVM’deki 1 GHz sayaçlarda 100 Hz hedefi korunur. KVM’in çekirdek içi VGIC durumunda zamanlayıcının çalışması seri kayıt, konuk RAM’i ve bağımsız host saatiyle ölçülür. [GIC katmanı](../runtime/mimari/arm64/kem_gic_hw.kem) · [Zamanlayıcı](../runtime/mimari/arm64/kem_zaman_hw.kem)

## Kilitler, SGI ve bellek sahipliği

Yerel IRQ durumu kilide girerken saklanır, çıkarken geri yüklenir. FIFO biletini KVM konuğu LSE ile, TCG konuğu LDAXR/STLXR döngüsüyle alır. Kilit sırası artar. Çerçeve ayırıcısının sırası 20, heap’in 30’dur. Çok çekirdekli açılışta ayrılan 256 × 4 KiB çerçevenin her biri sahiplik kaydı taşır. 4 ve 8 vCPU ile 64 turda host, eşzamanlı tahsislerin adres aralıklarını ve iade sonunda kalan çerçeveleri saydı. Çakışma ve sızıntı sıfırdı. [Bilet kilidi](../runtime/mimari/arm64/kem_kilit_hw.kem) · [Çerçeve ayırıcısı](../runtime/mimari/arm64/kem_cerceve_hw.kem)

SGI 1 çağrı, SGI 2 yanıt, SGI 3 duruş taşır. Kaynak istek sırasını ve veriyi yayımlar, DSB ISHST sonrasında kesmeyi gönderir. Yanıt kesmesi hedefin gelen kutusu kilidini almaz. Süresi dolan istek için kutu yeniden kullanıma kapatılır. Bilet zaman aşımı tüm işlemcileri durdurur. Her CPU’nun 16 KiB’lik ayrı istisna yığını vardır. Kapı, duruş bildirildikten sonra VM çalışırken on tık dönemi boyunca sayaçları izler. [SGI teslimi](../runtime/mimari/arm64/kem_ipi_hw.kem) · [Panik duruşu](../runtime/mimari/arm64/kem_panik_hw.kem)

Eşleme kaldırılırken geçersiz PTE yayımlanır. DSB ISHST, TLBI VAE1IS veya ASIDE1IS, DSB ISH ve ISB tamamlandıktan sonra çerçeve serbest bırakılabilir. İç paylaşılabilir alana yayın uzak çekirdekleri kapsar. Deneyde AP önce eşlenmiş imzayı okudu. Kaldırma sonunda BSP ve AP’nin AT S1E1R sonucu düzey 3 çeviri hatasıydı ve havuza 256 çerçeve döndü. Yalnız yerel geçersizleme içeren deney imajı komut denetiminde reddedildi. KVM’de eski çeviriyle erişim ölçümü yoktur. [TLB bakımı](../runtime/mimari/arm64/kem_tlb_hw.kem) · [QMP kapısı](../tests/qemu/arm_tlb_kahin.py)

## EL0 süreçlerinin zamanlanması

Her CPU bir hazır maskesine sahiptir. Boş CPU başka bir kuyruğun hazır sürecini kilit altında devralır. Zamanlayıcı genel ve SIMD yazmaçlarını, FP durumunu, ELR, SPSR ve SP_EL0’ı taşır. Her süreç ayrı ASID/TTBR0 ve 16 özel veri/yığın sayfası kullanır. Dosya ve aygıt çağrıları BSP’ye iletilir. Dört vCPU’lu kapı dört PID’nin çalıştığı çekirdekleri ve TTBR0 değerlerini QMP ile, dosya içeriğini konuk dışından doğruladı. ARM dosya ABI v2 süreç başına 16 yuva kullanır. Eski 17/18 çağrıları yol almayı sürdürür. 40–54 isteklerinin dosya işlemlerini BSP, çağıran sürecin sayfa tablosunda yürütür. [Süreç uygulaması](../runtime/mimari/arm64/kem_surec_hw.kem) · [Süreç kapısı](../tests/qemu/arm_surec_kahin.py)

## Spark ve QEMU ölçümleri

Aşağıdaki ölçümler sekiz vCPU’lu konuğa aittir. Başlatma aralığı yedi AP’nin ayrı CPU_ON çağrısından çevrimiçi yayının görülmesine kadardır. SGI medyanı her kaynak/hedef çifti için iki çağrıdan, toplam 128 gidiş-dönüşten hesaplandı.

| Hızlandırıcı ve GIC | CPU_ON aralığı (µs) | Host’un ölçtüğü yerel tıklar (Hz) | SGI medyanı (µs) |
|---|---:|---:|---:|
| TCG, GICv2 | 267–1710 | 97,9–99,8 | 31,8 |
| TCG, GICv3 | 105–1654 | 98,5 | 19,6 |
| KVM, GICv3 | 52–190 | 100,3 | 6,0 |

1/2/4/8 süreç × 1/2/4/8 vCPU × TCG/KVM ile yapılan 32 asal hesabının her biri 33.554.432 altındaki 2.063.689 asalı buldu. Konuğun CNTVCT ölçümü hesaplama aralığını kapsar. Dört süreçte KVM 1→4 vCPU hızlanması 2,770×, iş tek çekirdeğe bağlandığında 1,018× oldu. Her iki koşum için eşik 1,5× idi. [Hücrelerin süreleri ve bağımsız hesap](../otomasyon/chatgpt/codex19_bulgular.md) · [ARM yürütücüsünü çalıştırma](KEMGU_Test_Altyapisi.md)

D-490 için Spark KVM’de temiz ve önbellek bakımı çıkarılmış imajlarda yapılan 400 başlatma aynı toplamı verdi. Fiziksel kart üzerinde MMU’su kapalı işlemcilerle ilgili karar açıktır. [D-490 donanım kontrol listesi](ARM64_Fiziksel_Donanim_Kontrol_Listesi.md) · [Sabotaj envanteri](KEMGU_OS_Sabotaj_Envanteri.md)

## Kilit ilerlemesi ve EL2 girişi

MCS kilidini bırakan CPU, son düğüm kendisiyken kuyruğun sonunu sıfırlar. Eski kodda başarısız bir store-exclusive, arkaya başka düğüm gelmiş gibi yorumlanıyordu. Arkada işçi yokken bekleyiş sürüyordu. Güçlü karşılaştırma artık rezervasyon kaybında yüklemeyi yineler. Kuyruk devrinde SEV bekleyene haber verir. TCG ve KVM'de serbest yerleşimle ve iki vCPU’yu tek host CPU’ya sabitleyerek 100'er açılış yapıldı. 400/400 açılışta her işçi 5000 tur bitirdi. Edinme bariyerini zayıflatan deneyde 100 KVM açılışının hiçbirinde eksik sayım gözlenmedi.

Bilet kilidinde bekleyen CPU, sırası gelen bileti LDAXR ile okuyup WFE’ye girer. Bırakan CPU yeni sırayı yayınlar ve SEV gönderir. Sekiz vCPU iki host CPU’yu paylaşırken eski imaj 20 saniyede 4786/16384 işte kaldı. Yeni ölçümde her CPU 2048 işi FIFO sırasında bitirdi. En uzun tamamlanan tur 0,649 saniyeydi.

İki vCPU’lu KVM konuğunda yayınlı TLBI ile aynı sanal adresteki 1000 yükleme iki ayrılmış fiziksel sayfanın beklenen değerini verdi. Sadece yerel TLBI yapılan ayrı deneyde diğer vCPU, sayfaya dokunmadan AT/PAR_EL1 ile çeviriyi sorguladı. 1000 sorguda eski eşleme sayısı sıfırdı. Yerel kipte eski veri yüklenip yüklenemediği ölçülmedi. D-490 için kart ölçümü açık.

EL2 girişinde boot kodu HCR_EL2.RW, sayaç erişimi ve EL1 dönüş durumunu kurar. GICv2 ve GICv3 ile TCG'de QMP reseti EL2, tam OS sonunu EL1 olarak okudu. Eski girişte çekirdeğin eşleme denemesi ESR 0x96000010 ve FAR 0x50000000 ile EL2'ye düşüyordu. HCR_EL2.RW ayarı çıkarılınca ilk EL1 dönüşünde tanımsız komut alındı. [Ayrıntılı sayımlar ve ölçüm sınırları](../otomasyon/chatgpt/codex20_bulgular.md)
