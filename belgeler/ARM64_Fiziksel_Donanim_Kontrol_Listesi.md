# ARM64 Fiziksel Donanım Kontrol Listesi

> **[D-530]** Bu belge D-490'ın açık bıraktığı tek şeyi kapatır: *"gerçek
> doğrulama yalnız fiziksel ARM64 donanımında yapılabilir"* denmişti ama
> **nasıl** yapılacağı hiçbir yerde yazılı değildi. Kaynak dosyanın başlığında
> bir uyarı vardı; **çalıştırılabilir adım yoktu.**

## Neden bu belge var

D-490'da **ölçüldü** (tahmin değil): `test/bare_metal/smp_queue_arm.c` içindeki
`dc civac` + `dc ivac` + eşlik eden `dsb sy` komutlarının **dördü de `nop`a
çevrildi** ve test **birebir aynı sonuçla GEÇTİ** (`toplam=20540`).

Bundan üç sonuç çıkar ve üçü de bu belgenin gerekçesidir:

1. O bariyerler **doğru ve gereklidir** — gerçek donanımda onlarsız bu kod
   bozulur — ama **hiçbir kapı bunu zorlamıyor.** Sessizce silinseler QEMU
   kapısı yeşil kalır.
2. QEMU üzerine kurulacak bir "zayıf bellek" kapısı **hiçbir şey kanıtlamaz**
   → böyle bir kapı bilerek **eklenmedi** (D-425: yanlışın gözlenebilir olduğu
   şekli ölçemeyen kapı, kapı değildir).
3. Doğrulama **ertelenmiştir, iptal edilmemiştir.** Bu liste onu ertelenmiş
   bir borç olmaktan çıkarıp **koşulabilir bir prosedüre** çevirir.

## Ön koşullar

| Gereksinim | Doğrulama |
|---|---|
| Fiziksel ARM64 (DGX Spark vb.), **≥2 çekirdek** | `nproc` ≥ 2 |
| `clang` (aarch64 hedefi) | `clang -target aarch64-unknown-none --version` |
| `ld.lld` | `ld.lld --version` |
| Depo kurulu, host takımı yeşil | `make test_tumu` → `rc=0` |

⚠ **QEMU'nun varlığı bir ön koşul DEĞİLDİR** — bu prosedürün amacı tam olarak
QEMU'nun ölçemediğini ölçmektir.

> **[2026-09-28] Yazılım ön koşulları DGX Spark'ta SAĞLANDI (ölçüldü).**
> `make test_tumu` → `rc=0`, 70 kapı, 0 kırmızı, eksik araçtan kaynaklanan
> atlama yok. Bu satır bir iddia değil: ilk yerli koşumda 9 kapı kırmızıydı
> (test tarafı arch-tag varsayımları + self-host'un sabit x86_64 üçlüsü);
> ikisi de onarıldı, ayrıntısı `CLAUDE.md` "Geliştirme Ortamı (DGX Spark)".
>
> **Buna rağmen Adım 1 BU MAKİNEDE KOŞULAMADI** — sebebi aşağıda, "Adım 1"in
> altındaki ölçüm notunda. Engel yazılım ön koşullarında değil, imajın
> QEMU'ya bağlı olmasında ve fiziksel konsol erişiminde.

## Adım 1 — Taban: test gerçek donanımda GEÇİYOR mu?

```bash
make calistir_smp_queue_test_arm
```

**Beklenen:** `SMP QUEUE OK`, `toplam=20540`, her iki çekirdeğin sayacı `> 0`.

> **[2026-09-28 ÖLÇÜLDÜ — DGX Spark] BU ADIM BU MAKİNEDE KOŞULAMADI.**
>
> Yukarıdaki `make` hedefi Spark'ta **rc=0** verdi ve seri çıktıda
> `toplam=20540`, `SMP QUEUE OK`, her iki çekirdek `islenen=20` göründü —
> **ama bu QEMU sonucudur, D-490'ın zaten bildiği taban.** Fiziksel ölçüm
> DEĞİLDİR.
>
> Aşağıdaki *"fiziksel donanımda ELF'i doğrudan çalıştırın"* talimatı
> **izlenemiyor** ve sebebi ölçüldü, tahmin edilmedi:
> - ELF `-ffreestanding -nostdlib`, `ENTRY(_start)` — Linux kullanıcı
>   alanında süreç olarak çalışamaz. "Doğrudan çalıştırmak" diye bir şey yok;
>   imajı **boot etmek** gerekir.
> - Giriş adresi `0x40000000` — QEMU `virt` makinesinin RAM tabanı
>   (`linker/bare-metal-aarch64.ld:33`).
> - UART `0x09000000`, kaynaktaki yorumu aynen: `/* QEMU virt UART0 */`
>   (`runtime/kdl_runtime_uart_pl011.c:39`).
>
> Yani imaj *"ARM64 için"* değil, **QEMU `virt` için** kuruludur. D-490'ın
> gerekçesi *"QEMU zayıf bellek sıralamasını modellemez"* olduğuna göre,
> QEMU'nun bellek haritasına çakılı bir imajla fiziksel doğrulama **tanım
> gereği** yapılamaz. Bu, belgenin yazıldığında fark edilmemiş bir
> bağımlılığıdır.
>
> **Yazılım tarafı aslında hazır (ölçüldü) — eksik olan fiziksel kurulum:**
> - Yükleme tabanı zaten parametre: `DEFINED(__kem_yukleme_tabani)`
>   (`linker/bare-metal-aarch64.ld:33`; Makefile `kem_os`ta `--defsym` ile
>   kullanıyor).
> - UART tabanı zaten parametre: `-DKDL_PL011_BASE`, `-DKDL_16550_BASE`.
> - Spark'ın konsolu PL011 değil **16550 sınıfı** (`/proc/cmdline`:
>   `console=ttyS0,921600`) ve deponun 16550 sürücüsü VAR, kapısı yeşil
>   (`calistir_uart_16550_test`). `kexec` de kurulu.
>
> **Kalan gerçek engeller fizikseldir:**
> 1. Spark'ın UART taban adresi bilinmiyor (DT/ACPI'den okunmalı).
> 2. Seri çıktıyı **okumak için karşı uçta ikinci bir makine** gerekir.
> 3. Bare-metal imaja `kexec` Linux'u düşürür → geri dönüş power-cycle.
>    Bu makine birincil geliştirme ortamıdır; konsol elde değilken denenmez.
>
> Sonuç: D-490 **kapatılmadı ve daraltılmadı**; "ertelenmiş borç" olmaktan
> çıkıp **"tek eksiği fiziksel kurulum"** hâline geldi.

⚠ Bu hedef QEMU çağırır. Fiziksel donanımda **ELF'i doğrudan çalıştırmak**
gerekir; QEMU dalı atlanmalıdır. ELF üretimi hedefin ilk üç satırıdır:

```bash
clang -target aarch64-unknown-none -ffreestanding -nostdlib \
      -Wall -Wextra -Wpedantic -std=c11 -O2 -DKEMGU_BARE_METAL -Iruntime \
      -ffunction-sections -fdata-sections \
      -c test/bare_metal/smp_queue_arm.c -o build/smp_queue_arm.o
ld.lld -m aarch64linux -T linker/bare-metal-aarch64.ld \
       -o build/smp_queue_arm.elf build/smp_queue_arm.o $(BM_A64_OBJS)
```

**Taban geçmiyorsa DURUN.** Adım 2 anlamsızdır: neyin bozulduğunu ölçemezsiniz.

## Spark üzerinde KVM ölçümü (Dalga 19)

| KVM v3 | vCPU | Açılış | İki çekirdek iş aldı | Yanlış toplam |
|---|---:|---:|---:|---:|
| temiz | 2 | 100 | 100 | 0 |
| temiz | 4 | 100 | 100 | 0 |
| nop | 2 | 100 | 100 | 0 |
| nop | 4 | 100 | 100 | 0 |

Her açılışta 40 iş ve 20540 toplamı seri hat üzerinden bağımsız olarak doğrulandı. Örnek yalnız bir AP başlatıyor. Dört vCPU’lu hücrede de iki işçi çalıştı. Deneydeki tek kod farkı, temizleme ve geçersizleme yardımcılarındaki iki DC komutu ile onlara eşlik eden iki DSB yerine NOP bağlanmasıydı. Hazır bayrakları, atomik kilitler ve diğer DSB komutları aynı kaldı.

ID_AA64MMFR2_EL1, KVM konuğunda EL1’den `0x1221011110001011` (FWB=1), Cortex-A72 TCG konuğunda `0x0` verdi. Ana makinenin Linux EL0 arayüzünden okunan değer `0x0000000100000000`. Linux kullanıcı alanına seçilmiş alanları gösterir. FWB[43:40] donanım desteğini bildirir. Bu deneyde hipervizörün kullandığı HCR_EL2.FWB değeri ölçülmedi. [Arm yazmaç tanımı](https://support.arm.com/documentation/ddi0601/2021-06/AArch64-Registers/ID-AA64MMFR2-EL1--AArch64-Memory-Model-Feature-Register-2?lang=en) · [Linux kullanıcı alanı görünümü](https://www.kernel.org/doc/html/v5.4/arm64/cpu-feature-registers.html)

KVM’in ikinci aşama bellek nitelikleri, MMU’su açık ve kapalı çekirdekler arasındaki önbelleklenebilirlik farkını maskelemiş olabilir. 400 sanal açılışın sonucu bu olasılıkla tutarlı. Bariyerlerin fiziksel karttaki etkisi açık; D-490’ın kapanması için aşağıdaki kart ölçümü gerekiyor.


GICv3 ve PSCI ile açılan konukların çekirdek başlatma ve SGI ölçümleri ayrı kayıttadır. [ARM SMP ölçümleri](KEMGU_OS_ARM_SMP.md)

## Adım 2 — SABOTAJ: bariyerleri `nop` yapın

`test/bare_metal/smp_queue_arm.c` içinde **dört satır** vardır (D-490'da
ölçülen konumlar; satır numaraları kayabilir, deseni arayın):

```
dc civac, %0      (yazma sonrası boşaltma)
dsb sy            (aynı bloktaki bariyer)
dc ivac, %0       (okuma öncesi geçersiz kılma)
dsb sy            (aynı bloktaki bariyer)
```

Dördünü de `nop\n` ile değiştirin. **Yamanın indiğini SAYIN** — bu depoda
sabotajın sessizce uygulanmaması defalarca yaşandı (D-402, D-490):

```bash
# ⚠ SAYIM KOD SATIRLARINDA yapılmalı: düz `grep -c "dc civac"` YORUMLARI DA
#   sayar (bu dosyada 9 eşleşme çıkar, oysa kodda 2 tane var). Tırnak öneki
#   yalnız satıriçi-asm dizgilerini yakalar.
grep -cE '"dc (civac|ivac)' test/bare_metal/smp_queue_arm.c   # 2 -> 0 OLMALI
grep -cE '"dsb sy'          test/bare_metal/smp_queue_arm.c   # 4 -> 2 OLMALI
```

⚠ `dsb sy` **4 kez** geçer; ikisi önbellek bakımına eşlik eder, ikisi
spinlock yolundadır. Sabotaj yalnız **önbellek bakımına eşlik edenleri**
(satır ~131 ve ~142 civarı) hedefler; spinlock bariyerlerini kaldırmak
**farklı bir şeyi** ölçer ve sonucu yorumlanamaz hale getirir.

Yeniden derleyip çalıştırın.

## Adım 3 — Sonucu okuyun

| Gözlem | Anlamı | Eylem |
|---|---|---|
| **KIRMIZI** (toplam ≠ 20540, ya da bir çekirdek 0 iş çekti, ya da asıldı) | **BEKLENEN.** Bariyerler gerçekten gerekliymiş; QEMU'nun göremediği şey budur. | Sabotajı geri al, D-490'ı *"fiziksel donanımda doğrulandı"* diye kapat. |
| **YEŞİL** (yine `toplam=20540`) | **Test yeterince zorlamıyor.** Donanım coherency'si burada devreye giriyor olabilir ya da yarış penceresi çok dar. | Aşağıya bak — testi güçlendir, sonucu *"bariyerler gereksiz"* diye YORUMLAMA. |

⚠⚠ **YEŞİL SONUÇ "BARİYERLER GEREKSİZ" DEMEK DEĞİLDİR.** Bu, tam olarak
QEMU'da yaşanan durumdur ve orada yanıltıcı olduğu ölçülmüştür. Yeşilse test
zorlamayı artırmalı: öğe sayısını (`N_IS`, bugün **40**) büyütün, iş başına hesabı
küçültün (yarış penceresini genişletir), koşumu 100 kez tekrarlayın.
**Aralıklı bir kırmızı bile kesin kanıttır** — zayıf bellek hataları
belirlenimci değildir.

## Adım 4 — Kaydı güncelleyin

Sonuç ne olursa olsun:

1. `test/bare_metal/smp_queue_arm.c` başlığındaki D-490 uyarısını **ölçülen
   gerçekle** değiştirin (uyarı bugün *"QEMU'da ölçülmüyor"* diyor; fiziksel
   ölçümden sonra artık ne bilindiğini yazın).
2. `CLAUDE.md`'de D-490'ı kapatın ya da daraltın.
3. Sabotajın **kaynakta kalmadığını** doğrulayın:
   `grep -cE '"dc (civac|ivac)' test/bare_metal/smp_queue_arm.c` → **2**,
   `grep -cE '"dsb sy' ...` → **4** olmalı.

## Aynı turda koşulması gereken diğer hedefler

Fiziksel ARM64'e ilk taşımada, D-469'un uyardığı şey geçerlidir: *"derleyici
taşınır, kapılar taşınmaz."* Bu üçü sırayla koşulmalı:

```bash
make calistir_qemu_cekirdek      # 5 temsilci (QEMU varsa)
make calistir_baremetal_diff     # ARM64 yapı paritesi, 5/5 birim
make calistir_arm64_test
```

⚠ **D-469'un dürüst sınırı hâlâ geçerli:** Windows/WSL'de yapılan hazırlık
*"doğru yolu arıyor"* ve *"doğru üçlü seçilecek"* demektir; **ARM64'te
gerçekten çalıştığı ancak orada kanıtlanır.** Orada farklı çıkan hiçbir şey
*"platform farkı"* diye geçiştirilmemelidir — bu depoda parite sapmalarının
sessiz kalma eğilimi defalarca ölçülmüştür.

## Kapsam dışı (bilinçli)

- **`görev`/`kanal` bare-metal koşumu:** D-490'da ölçüldü ki `kem_os` QEMU'da
  **`-smp` olmadan** koşar (tek çekirdek) → orada DRF hakkında hiçbir şey
  kanıtlanamaz. ABI paritesi ayrıca kapılıdır (D-527, `baremetal_diff`), ama
  **koşum** fiziksel donanımın işidir.
- **Zayıf-bellek kapısı:** eklenmedi ve eklenmemeli (yukarıdaki 2. sonuç).

- **Linux KULLANICI ALANINDA "aynı testin" koşulması: REDDEDİLDİ (2026-09-28).**
  Adım 1 fiziksel donanımda koşmayınca akla gelen ilk kısayol budur —
  "madem imaj QEMU'ya bağlı, aynı mantığı iki `pthread` ile Spark'ın gerçek
  çekirdeklerinde ölçelim". **Yapmayın.** Gerekçe, testin kendi başlığında
  yazılı (`test/bare_metal/smp_queue_arm.c`, satır 28-33): çekirdek 1 PSCI
  `CPU_ON` ile **MMU KAPALI** başlar (non-cacheable, doğrudan RAM), çekirdek 0
  ise **MMU AÇIK**tır (Normal-WB cacheable). `dc civac`/`dc ivac` tam olarak bu
  **cacheability uyuşmazlığı** için vardır.

  Linux kullanıcı alanında iki iş parçacığı da MMU açık, Normal-WB ve aynı
  inner-shareable alandadır → **donanım coherency'si devreye girer** ve o `dc`
  komutları GERÇEKTEN gereksiz olur. Sabotaj neredeyse kesin YEŞİL çıkar; o
  yeşil D-490'ın sorusunu yanıtlamaz ama yanıtlamış gibi durur. Adım 3'teki
  uyarının (*"YEŞİL SONUÇ 'BARİYERLER GEREKSİZ' DEMEK DEĞİLDİR"*) tam olarak
  öngördüğü tuzak budur — üstelik bu sefer testin zayıf olmasından değil,
  **ölçülen koşulun hiç kurulamamasından**.

  Uyuşmazlığı Linux'ta taklit etmek non-cacheable eşleme ister → çekirdek
  modülü → yukarıdaki "gerçek boot" maliyetine çıkarsınız, onun sadakati
  olmadan. Bu madde buraya, aynı kısayol tekrar önerilmesin diye yazıldı.

## E1a — DGX Spark üzerindeki yetkisiz ölçüm

NVIDIA DGX Spark (P4242) için ttyS0 ve earlycon aynı 0x16a00000 adresini gösterdi. Kayıt kayması 2, MMIO32 erişim ve 921600 baud konsol görüldü. En düşük çevrimiçi RAM bloğu 0x80000000. FADT ve MADT kullanıcıya kapalı olduğu için PSCI yöntemi ve MPIDR listesi bu oturumda doğrulanamadı.

Kullanıcı oturumundan okunan değerler aşağıdadır. Çevrimiçi bellek bloklarının en küçük adresi, imaj yüklemek için boş ve ayrılmış bir alan seçildiğini göstermez. Linux topoloji numaraları PSCI için MPIDR yerine geçmez.

```text
earlycon ve konsollar: ['console=tty0', 'earlycon=uart,mmio32,0x16A00000', 'console=tty0', 'console=ttyS0,921600']
/sys/class/tty/ttyS0/type 7
/sys/class/tty/ttyS0/line 0
/sys/class/tty/ttyS0/iomem_base 0x16A00000
/sys/class/tty/ttyS0/iomem_reg_shift 2
/sys/class/tty/ttyS0/io_type 3
/sys/class/tty/ttyS0/uartclk 26000000
/sys/class/tty/ttyS0/port 0x0
/sys/class/tty/ttyS0/irq 45
/sys/class/tty/ttyS0/flags 0x30000000
/sys/class/dmi/id/sys_vendor NVIDIA
/sys/class/dmi/id/product_name NVIDIA_DGX_Spark
/sys/class/dmi/id/board_name P4242
/sys/class/dmi/id/bios_vendor American Megatrends International, LLC.
/sys/class/dmi/id/bios_version 5.36_0ACUM018
/sys/class/tty/ttyS0/device/firmware_node /sys/devices/LNXSYSTM:00/LNXSYBUS:00/MTKI0511:00
/sys/class/tty/ttyS0/device/driver /sys/bus/serial-base/drivers/port
System RAM satırları ['00000000-00000000 : System RAM', '00000000-00000000 : System RAM', '00000000-00000000 : System RAM', '00000000-00000000 : System RAM', '00000000-00000000 : System RAM', '00000000-00000000 : System RAM', '00000000-00000000 : System RAM', '00000000-00000000 : System RAM']
çevrimiçi RAM blokları 1023 boyut 0x8000000 en düşük blok başlangıcı 0x80000000
/sys/firmware/acpi/tables/SPCR mevcut True okunabilir False
/sys/firmware/acpi/tables/FACP mevcut True okunabilir False
/sys/firmware/acpi/tables/APIC mevcut True okunabilir False
/sys/firmware/acpi/tables/SRAT mevcut False okunabilir False
CPU çevrimiçi 0-19
/sys/devices/system/cpu/cpu0/regs/identification/mpidr_el1 FileNotFoundError
/sys/devices/system/cpu/cpu0/topology/core_id 0
/sys/devices/system/cpu/cpu0/topology/cluster_id 56
/sys/devices/system/cpu/cpu0/firmware_node/path \_SB_.SYSM.PKG0.CLU0.CPU0
/sys/firmware/efi/systab mevcut True okunabilir False
/sys/firmware/devicetree/base mevcut False okunabilir False
/sys/firmware/memmap mevcut False okunabilir False
/sys/firmware/efi/memmap mevcut False okunabilir False
/sys/kernel/debug/psci mevcut dizin izni yok okunabilir False
```

### Mehmet'in kartta okuyabileceği alanlar

Aşağıdaki komutlar ham ACPI tabloları için yönetici yetkisi ister. Python komutu her tablonun imzasını, uzunluğunu ve sağlama toplamını denetler. FADT'de ARM boot flags bit 0 PSCI desteğini, bit 1 HVC kullanımını bildirir. PSCI destekleniyorsa ve bit 1 sıfırsa yöntem SMC'dir. MADT'nin GICC girdisindeki MPIDR CPU_ON hedefidir. Linux CPU numarası ile GICC ACPI UID birbirinin yerine kullanılamaz. SPCR içindeki Generic Address Structure alanı adres alanını, bit genişliğini, bit ofsetini, erişim boyutunu ve fiziksel adresi verir. [ACPI tablo biçimleri](https://uefi.org/specs/ACPI/6.5/05_ACPI_Software_Programming_Model.html)

```bash
sudo python3 - <<'PY'
from pathlib import Path
import struct
def tablo(ad):
    b = (Path('/sys/firmware/acpi/tables') / ad).read_bytes()
    assert b[:4] == ad.encode() and len(b) == int.from_bytes(b[4:8], 'little') and sum(b) % 256 == 0
    return b
s = tablo('SPCR')
print('SPCR arayüz tipi', s[36], 'GAS (alan/genişlik/ofset/erişim/adres)', struct.unpack_from('<BBBBQ', s, 40))
f = tablo('FACP')
flags, = struct.unpack_from('<H', f, 129)
print('FADT ARM_BOOT_ARCH', hex(flags), 'PSCI', bool(flags & 1), 'yöntem', ('HVC' if flags & 2 else 'SMC') if flags & 1 else 'belirtilmemiş')
m = tablo('APIC')
i = 44
while i < len(m):
    tip, boy = struct.unpack_from('BB', m, i)
    assert boy >= 2 and i + boy <= len(m)
    if tip == 11 and boy >= 76:
        uid, flags = struct.unpack_from('<II', m, i+8)
        mpidr, = struct.unpack_from('<Q', m, i+68)
        print('GICC UID', uid, 'etkin', bool(flags & 1), 'MPIDR', hex(mpidr))
    i += boy
PY
sudo cat /proc/iomem
```

Son komutta `System RAM` aralıkları ile içlerindeki kernel ve ayrılmış bölgeler birlikte okunur. İlk RAM adresi tek başına güvenli imaj yükleme adresi vermez. Firmware'in kullanacağı alanı ve imajın tamamını kapsayan boş aralığı ayrıca doğrulamak gerekir.

Tek tabloyu ham görmek için aşağıdaki bağımsız komutlardan biri kullanılabilir. SPCR ofset 36 arayüz türüdür. 40’taki 12 baytlık GAS alanının son sekiz baytı little-endian fiziksel UART adresidir. FACP ofset 129’daki iki bayt ARM boot flags alanıdır. APIC ofset 44’te başlayan kayıtlarda ilk bayt tür, ikincisi kaydın uzunluğudur. Tür 11 GICC kaydının başlangıcına göre ofset 8 ACPI UID, ofset 12 bayraklar, ofset 68 sekiz baytlık MPIDR’dır.

```bash
sudo xxd -g1 -s 36 -l 16 /sys/firmware/acpi/tables/SPCR
sudo xxd -g1 -s 129 -l 2 /sys/firmware/acpi/tables/FACP
sudo xxd -g1 -s 44 /sys/firmware/acpi/tables/APIC
```

### Spark 16550 UART yazma düzeni

Bu sürücü, UART hızını ve çerçeve ayarlarını firmware'in kurduğunu varsayar. Taban 0x16a00000, yazmaç kayması 2 ve MMIO erişimi 32 bittir. Tek karakter için LSR (0x16a00014) içindeki THRE biti 0x20 olana kadar okur, ardından THR (0x16a00000) yazmacına karakteri yazar. Host mock üç karakterde dokuz LSR okuması ve üç THR yazması gördü. Kayma 0 yapılan ayrı ikili ilk adres denetiminde durdu. [MMIO32 sürücüsü](../runtime/kdl_runtime_uart_16550_mmio.c)

### Spark imajını hostta inceleme

`SPARK_YUKLEME_TABANI` için varsayılan tanımlı değildir. Fiziksel haritada seçilmiş ve imajın tamamını kapsayacak RAM aralığının 4 KiB hizalı başlangıcını bu değişkene vererek `make spark_smp_queue_imaji` çalıştırılır. Çıktılar `build/spark/smp_queue.elf` ve `build/spark/smp_queue.img` dosyalarıdır. `calistir_spark_imaj_denetimi`, yalnız host deneyi için 0x40200000 tabanını kullanır. ELF girişini, UART'ın LSR/THR adreslerini, kuyruktaki önbellek bakımını ve DSB sayımlarını konak araçlarıyla denetler. PL011 QEMU kuyruk deneyi ayrı bir imajdır.

Ham imajı çalıştırmak için giriş düzeyi, kimlik eşlemesi, PSCI yöntemi, hedef MPIDR ve firmware'in bıraktığı UART hızının kartta doğrulanması gerekir. Ortak kuyruk programı CPU_ON için 0x1 hedefini ve HVC ardından SMC sırasını kullanır. Ortak çıplak MMU kodunun QEMU RAM eşlemesi kartın bellek haritasını temsil etmeyebilir. Bir ELF'in belli bir adrese bağlanabilmesi o adreste çalışacağını kanıtlamaz.

Mehmet açılış yöntemini kartın firmware ve kurtarma koşullarına göre seçer. UEFI uygulaması yolu ayrı bir EFI yükleyicisi, uygun bellek ayırma ve Boot Services devrini gerektirir. Linux üzerinden `kexec` etkin sistemi ve çalışan işleri sonlandırır, ayrıca uygun çekirdek imaj biçimi ve firmware/PSCI devir koşullarını gerektirir. Bu dalgada yalnız konak derlemesi, statik inceleme ve QEMU ölçümü yapıldı.

Konak denemesinde `SPARK_YUKLEME_TABANI=0x100200000 make spark_smp_queue_imaji` 20.516 baytlık ham imaj üretti. ELF giriş adresi 0x100200000, LSR 0x16a00014 ve THR 0x16a00000 olarak okundu. Bu adres yalnız bağlama deneyinde kullanıldı.

## Pi 3B ile dört çekirdekli kuyruk deneyi

1. Depo kökünde aşağıdaki komutları çalıştırın. İlk komut ürün ve deney
   dizinlerini ayrı hazırlar. İkincisi geçici dizinde aynı paketlemeyi,
   nesne dökümünü, tam imaj farkını ve iki QEMU açılışını sınar.

   ```sh
   make -j1 rpi_kuyruk_imajlari
   make -j1 calistir_pi_kuyruk
   ```

2. Yalnız deneye ayrılmış, **önceden FAT32 biçimlendirilmiş** bir SD kartın
   ilk bölümünü kullanın. Kartın mevcut Pi ürün yazılımında `bootcode.bin`,
   `start.elf`, `fixup.dat`, `bcm2710-rpi-3-b.dtb` ve
   `overlays/disable-bt.dtbo` bulunduğunu doğrulayın. Depo bu dosyaları
   dağıtmaz. Önce `urun`, ikinci geçişte `deney` seçin. Aşağıdaki adım
   yalnız kart başında uygulanır. İki dosya değişeceği için önce yedek alın.
   `AYGIT` alanını **bölüm** adıyla, `SD` alanını o bölümün mevcut bağlama
   diziniyle doldurun. Adlar boşken kopya alınmaz.

   ```sh
   AYGIT=''
   SD=''
   KIP=urun
   (
     set -eu
     test -n "$AYGIT" && test -n "$SD" || exit 1
     test "$(findmnt -n -o SOURCE --mountpoint "$SD")" = "$AYGIT"
     test "$(findmnt -n -o FSTYPE --mountpoint "$SD")" = vfat
     for ad in bootcode.bin start.elf fixup.dat bcm2710-rpi-3-b.dtb overlays/disable-bt.dtbo
     do
       test -s "$SD/$ad"
     done
     cp "build/pi87/$KIP/config.txt" "build/pi87/$KIP/kernel8.img" "$SD/"
     sync -f "$SD"
     cmp "build/pi87/$KIP/kernel8.img" "$SD/kernel8.img"
     umount "$SD"
   )
   ```

3. Güç kapalıyken kartı takın. 3,3 V TTL dönüştürücünün RX ucunu GPIO14
   TX'e, TX ucunu GPIO15 RX'e bağlayın. GND ortak, besleme ucu boş kalsın.
   Seri terminali 115200 baud, 8N1, akış denetimsiz, Enter = CR ve kayıt
   açık olarak başlatın. Güç verin. Üründe deney satırı bulunmaz.
   Deneyde `DENEY BARIYERSIZ` görünmelidir. `CPU 4` ve `pi> ` bekleyin.
   İstemde sırasıyla `donanim rapor`, `kuyruk`, `kuyruk` girin.

   ```text
   pi> kuyruk
   KUYRUK tur=32 kayip=0 yinelenen=0 sira=0 us=378362 toplam=657280 eksik_cpu=0
   pi>
   ```

4. Örnek süre QEMU'dan gelir ve değişir. Her tur 40 iş alır.
   Beklenen toplam `32 × sum(i*i for i in range(40))` değeridir.
   Sıra, kilit altındaki alım sırasıdır. En az bir çekirdeği boş geçen
   turların çekirdek eksikleri ayrıca sayılır. Çıktı gelmezse son satırı
   ve bekleme süresini kaydedin. Gücü kesip aynı kartta `KIP=deney` ile
   tekrarlayın. Sonunda ürünü geri yükleyin.

| Tarih, kart, sürüm | İmaj | Tur | Kayıp | Yinelenen | Sıra | µs | Toplam | Eksik CPU | Seri kayıt |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| | Ürün | | | | | | | | |
| | Deney | | | | | | | | |

Deneyde yalnız kuyruktaki `dc civac`, `dc ivac` ve hemen arkalarındaki
`dsb sy` komutları NOP olur. Kilit ve uyandırma bariyerleri kalır.
QEMU TCG sonucundan zayıf bellek sıralaması hakkında hüküm çıkmaz.
Pi'de tüm çekirdekler kuyruk sırasında aynı önbelleksiz Normal bellek
eşlemesini kullanır. İki imajın kartta da geçmesi, önbellek bakımı
gereksizdir anlamına gelmez. Bu durumda sabotaj ayırt edilmemiştir.
