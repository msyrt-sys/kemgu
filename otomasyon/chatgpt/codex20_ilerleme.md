# Dalga 20 ilerleme kaydı

Başlangıç commit’i `65cef3c0` (D-817). Çalışma dalı `codex/arm-fs-dalga20`.

## Bölüm 1 — Taban

ARM 17/18 çağıranları ve kapıları kaydedildi. KVM MCS serbest 19/20, sabit 5/20, kvm rc=0 26 dk 10 sn, tcg rc=0 24 dk 30 sn. QMP sayaçları, her CPU’nun PC’si ve kuyruk düğümleri bulgularda. Ölçüm bölümünde sabotaj istenmedi. Ortak kapılar rc=0. Süre 52 dakika.

## Bölüm 2 — MCS onarımı

Güçlü CAS, olayla devir ve çekirdek başına süre aşımı tanısı. KVM ve TCG ile 100 serbest + 100 sabitlenmiş açılış, toplam 400/400. Ortak ve yerel sayaçlar QMP/seri eşleşti. Edinme bariyeri deneyi 0/100 eksik sonuç verdi. Süre aşımı bildirimi kaldırılınca tanı kâhini kırmızı. Bölüm kapıları rc=0. Süre 4 dakika.

## Bölüm 3 — Aşırı abonelikte bilet kilidi

İki host CPU üzerinde sekiz sanal işlemci. Başta 20 sn süren üçüncü turda yalnız 4786 iş tamamlandı. Olayla bekleme sonrasında 20/20 açılışta 16384 artış, her CPU’da 2048 ve FIFO sırası doğrulandı. Ölçülen en uzun tur 0.649 sn. STR sabotajı 20 tam sayım, rc=0. Ortak kapılar, sağlamlık ve TCG sayısal kapısı geçti. Süre 12 dakika.

## Bölüm 4 — Canlı TLB

KVM’de iki vCPU, her kipte 1000 el değiştirme. Yayınlı TLBI ile 0 eski veri okuması. Yerel TLBI ile 0 eski PAR_EL1 çevirisi. Yerel kipte veri yükleme yerine çeviri gözlendi. Yayının zorunluluğuna dair bir veri yükleme kapısı eklenmedi. Ortak kapılar ve mevcut ARM SMP TLB kapısı geçti. Süre 2 dakika.

## Bölüm 5 — EL2 girişli tam OS

TCG iki GIC ile EL2 → EL1, üç EL1 yürütücüsüyle bütün fazlar, zaman oranı ve ortak kapılar geçti. HCR.RW sabotajı ilk dönüşte tanımsız komut üretti. Ara tam takım KVM -j10 rc=0, 24:39. Süre 28 dakika.

## Bölüm 6 — ARM blok katmanı

GPT ve MBR konuk/host bölüm listeleri iki hızlandırıcıda eşleşti. Bozuk başlık reddedildi, CRC denetimi çıkarılınca kâhin kırmızı oldu. Ortak kapılar geçti. Süre 2 dakika.

## Bölüm 7 — Ortak VFS

13 işlev ve ortak FAT hata kodları ayrıldı. 14 x86 kapısı taşınmadan önce ve sonra geçti. 50 tekrarda boş çerçeve sayıları, süreç heap artışı ve kabuk heap başlangıç ve bitiş değerleri eşleşti. Komut başına ara heap örneklerinin bir bölümü farklıydı. ROFS eşlemesini değiştirince x86 kullanıcısı 23 ile çıktı ve kapı kırmızı oldu. Ortak kapılar yeşil. Süre 16 dakika.

## Bölüm 8 — ARM FAT32 ve ortak VFS

TCG ve KVM’de mtools ile hazırlanan 8193 baytı konuk okudu. Dönüştürülmüş baytlar hostta birebir eşleşti. [7] FS RW ve bölüm kapıları geçti. FAT zinciri yazımı atlandığında mcopy çıkış kodu 1 oldu.

Ortak ARM OS, çekirdek, ARM ağ, kapı seçici, bütçe ve köprü kapıları geçti. Süre 3 dakika.

## Bölüm 9 — ARM dosya ABI v2

40–54 aralığındaki 15 çağrı gerçek EL0 programından denendi. TCG ve KVM’de host, ABI.BIN dosyasının dört baytını doğruladı. Bölümlü normal açılış da EL0 üzerinden kökü listeledi. İstenen çekirdek belleği okuma sabotajı uygulanmadı. Ayrı hata kodu deneyinde kesişen çıktı tamponu EINVAL döndürünce konuk 12 ile çıktı.

Ortak ARM OS, çekirdek, ARM ağ, kapı seçici, bütçe ve köprü kapıları geçti. Süre 3 dakika.

## Bölüm 10 — Süreçler arası fd yalıtımı

1 ve 4 vCPU ile TCG ve KVM geçti. B, A’nın 3 numaralı fd’sinde EBADF aldı. B çıktıktan sonra A konum 2’den okudu. Host dört dosyanın tamamını doğruladı. İki özel tabloyu çakıştıran imaj kurulumda reddedildi. KVM tam takım -j10 rc=0, 1674 saniye.

Ortak ARM OS, çekirdek, ARM ağ, kapı seçici, bütçe ve köprü kapıları geçti. Süre 58 dakika.

## Bölüm 11 — ARM dosya kabuğu

TCG ve KVM’de on dosya komutunu tek açılışta çalıştırdım. Host, son dosyanın içeriğini ve üç silinmiş girdiyi kontrol etti. mv kaynak silme adımı atlandığında mdir, ALT/ILK.TXT dosyasını da buldu.

Ortak ARM OS, çekirdek, ARM ağ, kapı seçici, bütçe ve köprü kapıları geçti. Süre 2 dakika.

## Bölüm 12 — Spark donanım ölçümü

Kullanıcı hesabıyla earlycon, ttyS0, bellek blokları, CPU topolojisi ve firmware tablo izinleri kaydedildi. UART tabanı 0x16a00000, kayma 2 ve Linux konsolu 921600 baud. En düşük çevrimiçi RAM bloğu 0x80000000. Kartın güvenli yükleme adresi, PSCI yöntemi ve MPIDR değerleri açık. Bu ölçüm bölümünde sabotaj yoktu.

Ortak ARM OS, çekirdek, ARM ağ, kapı seçici, bütçe ve köprü kapıları geçti. Süre 2 dakika.

## Bölüm 13 — 16550 MMIO32

Derleme sabitleriyle çalışan ARM64 sürücüsü ve host mock geçti. Üç karakter için LSR dokuz kez, THR üç kez kullanıldı. Kayma 0 yapılan ikili ilk LSR adresini reddetti.

Ortak ARM OS, çekirdek, ARM ağ, kapı seçici, bütçe ve köprü kapıları geçti. Süre 2 dakika.

## Bölüm 14 — Spark kuyruk imajı

Varsayılan yükleme adresi olmayan Spark imaj hedefi eklendi. İki ayrı host adresinde ELF girişleri, UART LSR/THR ve DC/DSB sayımları doğrulandı. PL011 QEMU kuyruk kapısı geçti. UART tabanı 0x09000000 yapılan imaj adres denetiminde reddedildi. Kartta açılış yapılmadı.

Ortak ARM OS, çekirdek, ARM ağ, kapı seçici, bütçe ve köprü kapıları geçti. Süre 2 dakika.

## Bölüm 15 — Bağlama nesli ve FAT32 önbelleği

Bağlama, ayırma ve yazma izni değiştiğinde nesil artıyor. Aynı isteğin tekrarı nesli korudu. TCG/KVM QMP, 14 x86 dosya kapısı ve KVM -j10 tam takım geçti. Kök değişiminde artış kaldırıldığında konuk eski dizini okudu.

Ortak ARM OS, çekirdek, ARM ağ, kapı seçici, bütçe ve köprü kapıları geçti. Süre 40 dakika.

## Bölüm 16 — Ağ yalıtımı ve H13r kayıtları

Kapalı QEMU hub’ında sabit çerçeve deneyi TCG ve KVM’de geçti. H13r korumaları etkin halde ayrıştırıcı ve x86 ağ sağlamlık kapıları geçti. Üç koruma kaldırma sabotajı bu dalgada uygulanmadı. Altı tarama/keşif hedefi yeni yürütücüye taşınmadı.

Ortak ARM OS, çekirdek, ARM ağ, kapı seçici, bütçe ve köprü kapıları geçti. Süre 13 dakika.

## Bölüm 17 — Son regresyon

| Koşum | Taban süre | Son süre | Son kapı sayısı | ARM kapı sayısı | ARM kapı süre toplamı |
|---|---:|---:|---:|---:|---:|
| kvm-10 | 26:10 | 27:59 | 215 | 23 | 8:35 |
| tcg-10 | 24:30 | 25:20 | 215 | 23 | 6:25 |
| kvm-20 | — | 20:13 | 215 | 23 | 7:37 |

Üç tam koşum rc=0. Süreler ayrı kayıt dosyalarından alındı. Regresyon bölümünde yeni sabotaj tanımlanmadı.

Ortak ARM OS, çekirdek, ARM ağ, kapı seçici, bütçe ve köprü kapıları geçti. Süre 74 dakika.

## Bölüm 18 — Belge ve teslim denetimi

ARM SMP, dosya ABI, H8/H14 yol haritası, Spark fiziksel hazırlığı, sabotaj envanteri ve test altyapısı güncellendi. Son ortak kapılar, ABI, Spark statik imajı ve FAT bağlama nesli geçti. Belge bölümünde yeni sabotaj tanımlanmadı.

Ortak ARM OS, çekirdek, ARM ağ, kapı seçici, bütçe ve köprü kapıları geçti. Süre 2 dakika.
