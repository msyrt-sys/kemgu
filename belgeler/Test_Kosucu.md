# x86 QEMU test koşucusu

KEMGU, x86 QEMU kapılarının bir bölümünü Linux x86_64 koşucusuna
dağıtabilir. ARM QEMU, derleyici, diğer kapılar ve ARM ile x86
konuklarını birlikte kullanan kapılar DGX Spark'ta koşar. Seçili ARM
TCG kapıları için ayrıca isteğe bağlı taşıma vardır.

## Windows 11 ve WSL2

Windows'ta işlemcinin sanallaştırma desteğini firmware'de etkinleştirin ve
Ubuntu 24.04 dağıtımını WSL2 ile çalıştırın. `%UserProfile%\.wslconfig`
dosyasına aşağıdaki ayarları ekleyin. Örnek 32 GiB bellekli, 12 mantıksal
işlemcili bir Windows konağında WSL'e 22 GB ve 10 işlemci ayırır.
Koşucu make iş sayısını kullanılabilir CPU sayısından seçer. QEMU
tarifleri başlarken bellek havuzundan `tools/kosucu/bellek.tsv` payını
alır. Koşucunun havuzuna sığmayan kapılar Spark'a atanır.

```ini
[wsl2]
nestedVirtualization=true
networkingMode=mirrored
memory=22GB
processors=10
```

Açık WSL işlerini kaydedin. Ayarların uygulanması için PowerShell'de WSL'i
kapatın ve Ubuntu'yu yeniden açın.

```powershell
wsl --shutdown
wsl -l -v
```

Ubuntu'da `systemd` etkinse OpenSSH servisi `systemctl` ile başlatılır.
`systemd` kapalıysa `/etc/wsl.conf` dosyasının `[boot]` bölümüne
`systemd=true` ekleyip WSL'i yeniden başlatın. Windows güç ayarlarında
tam takım sürerken prize bağlı bilgisayarın uykuya geçmesini engelleyin.
Yeniden başlatma gerektiren Windows güncellemelerini koşum penceresinin
dışında planlayın. Gerekirse Windows ve Hyper-V güvenlik duvarında SSH
portuna yalnız Spark'ın bulunduğu ağdan erişime izin verin.

## Ubuntu 24.04 x86_64 ve OpenSSH

WSL2 veya doğrudan Ubuntu'da kurulum betiğini koşucu kullanıcısı ve klonun
mutlak yolu ile çağırın. Betik paketleri kurar, kullanıcıyı `kvm` grubuna
alır ve kullanıcı hesabıyla klonlar. Önce `--kuru` ile komutlar görülebilir.
Spark'taki `clang`, `llvm-config` ve `ld.lld` ana sürümleri eşleşmelidir.
Dalga 38 ölçümünde Spark LLVM 18 kullanıyordu.

```bash
sudo bash tools/kosucu/kur.sh --llvm 18 --kullanici kosucu --depo /home/kosucu/kemgu
sudo systemctl enable --now ssh
```

Yeni koşucu oturumunda doğrulamayı normal kullanıcı olarak çalıştırın.

```bash
cd /home/kosucu/kemgu
bash tools/kosucu/dogrula.sh --llvm 18
```

Ubuntu'nun varsayılan araç sürümü istenen ana sürümden farklıysa koşucu
oturumunun `PATH` değişkeninde sürümlü LLVM araç dizinini önceleyin.
Etkileşimsiz OpenSSH oturumunda da aynı üç araç sürümünü doğrulayın.

OpenSSH için kendi mevcut anahtarınızı kullanın. Koşucu ana makine
parmak izini doğruladıktan sonra Spark'tan etkileşimsiz erişimi sınayın.
Koşucu aracı kayıtlı ana makine anahtarını kullanır ve onay diyaloğu açmaz.

```bash
ssh -o BatchMode=yes kosucu@x86-kosucu true
make -k -j10 --output-sync=target test_tumu_bolunmus KOSUCU=ssh://kosucu@x86-kosucu
```

## Az bellekli koşucuda iş sayısı

Koşucu her make işine 1 GiB bellek ayırır ve varsayılan iş sayısı
koşucunun CPU sayısıdır. Çok çekirdekli ama az bellekli bir makinede
konuk havuzu birkaç yüz MiB'e düşer ve yerleştirme koşucuya hiçbir kapı
göndermez (12 CPU ve 15 GiB'lik G6'da havuz 883 MiB idi). Bu durumda
`KOSUCU_UZAK_IS` ile koşucudaki iş sayısını sınırlayın. Değer pozitif
bir tamsayıdır; boş bırakılırsa CPU sayısı kullanılır.

```bash
make -k -j10 --output-sync=target test_tumu_bolunmus KOSUCU=ssh://kosucu@x86-kosucu KOSUCU_UZAK_IS=6
```

## Hızlı takım için yerel ayar

`$XDG_CONFIG_HOME/kemgu/kosucu` veya `~/.config/kemgu/kosucu` dosyasına
tek satırda koşucu adresini yazın. Boş satırlar ve `#` ile başlayan
yorumlar kabul edilir.

```text
ssh://kosucu@x86-kosucu:2222
```

```sh
make -k -j10 --output-sync=target test_tumu_hizli
make -k -j10 --output-sync=target test_tumu_hizli KOSUCU=yerel
```

Açık `KOSUCU` değeri dosyanın önüne geçer. Ayar yoksa veya koşucuya
başlangıçta ulaşılamazsa hızlı hedef yerel takımı kullanır. Erişim
sorununun nedeni konsola yazılır.

## Yerel ve sahte koşum

```bash
make -k -j10 --output-sync=target test_tumu_olcum
make -k -j10 --output-sync=target test_tumu_bolunmus KOSUCU=yerel
make -k -j10 --output-sync=target test_tumu_bolunmus KOSUCU=sahte:/tmp/k38-s
```

Sahte kip, aynı makinede ayrı Git ağacı ve ayrı make süreci açar.
Kısa bir geçici yol kullanın. UNIX QMP soketlerinin yol sınırı 107 bayttır.
Yerel x86 emülasyonu Spark üzerinde TCG kullanır. x86 koşucuda mimari ve
`/dev/kvm` erişimi uygunsa KVM seçilir. `KEMGU_HIZLANDIRICI=tcg`
hızlandırıcı seçiminde TCG'yi zorlar. Qtest ve sabit TCG CPU matrisleri
kendi aygıt kâhinlerini korur.
`KOSUCU_X86_TCG=1` yalnız koşucudaki x86 konuklarını TCG ile çalıştırır.
Spark, ARM kapılarında kendi hızlandırıcı seçimini kullanır.
Dalga 40 ölçümlerinde WSL2'de kırmızıya düşen TCP, ağ sağlamlığı, disk,
MSI, çoklu süreç, SMP ve USB girdi kapıları Spark'a atanır. WSL2'ye
atanan seri PVH ve NVMe kapılarında TCG seçilir. Yerleşim, her konağın
kendi kapı medyanlarını kullanır. Koşucuda doğrudan ölçüm eksikse aynı
kapı sınıfındaki ölçülmüş Spark/koşucu oranı uygulanır. Ortak kapı
önkoşulları aynı konakta çalışır.

Takım başında sağlık denetimi araç sürümlerini, KVM erişimini, boş
belleği ve çıktı dosya sistemindeki boş alanı yazar. İki konağın LLVM
ana sürümleri eşleşmelidir. Eksik araç, gereken KVM erişiminin yokluğu,
uyumsuz LLVM veya yetersiz bellek açık hata verir. Spark başka bir
KEMGU ağacında GNU make tam takımı görürse yeni takımın yerel iş
sayısını yarıya indirir, en az bir iş bırakır.

Koşucuya Git HEAD ve çalışma ağacı farkı taşınır. Uzak make, SSH
oturumundan ayrı çalışır ve sonucunu atomik bir dosyaya yazar. Bağlantı
kesilirse koordinatör aynı işçiye yeniden bağlanıp sonucu almayı dener.
Sonuç erişilemez kalırsa doğrulanamayan kapılar Spark'ta çalışır ve
rapor nedeni kaydeder. Uzakta doğrulanmış kâhin hatası toplam sonucu
kırmızı yapar.

Konsolda bildirilen sonuç dizini ham ölçümleri, sağlık denetimini ve
bağlantı olaylarını içerir. `build/kapilar.tsv` kapı başına konum,
hızlandırıcı, süre ve durum gösterir. `build/zaman.tsv` tarif
ölçümlerini tutar. `build/zaman_raporu.txt` her konağın CPU doluluğunu,
boşta geçen sürelerini, önkoşul zincirini ve en uzun on kapıyı gösterir.
Başarılı bir kapı aynı konak profilindeki geçmiş medyanını 1,5 kattan
fazla aşarsa raporda süre gerilemesi uyarısı çıkar.

## İsteğe bağlı ARM TCG

`KOSUCU_ARM_TCG=1`, Spark imaj denetimini, ARM iş kuyruğunu ve UART
mock önkoşulunu ölçümlü yerleşime dahil eder. Yerleşim bu grubu uygun
konakta birlikte tutar. KVM içeren ARM matrisleri Spark'ta kalır.
Gerçek koşucu kurulurken `kur.sh --arm-tcg` ile ARM QEMU paketini
ekleyin. Üç tekrarda tarif toplamı medyanı Spark/KVM'de 0,502 sn,
WSL2/TCG'de 0,648 sn ölçüldü. Seçenek varsayılan olarak kapalıdır.

```sh
make test_tumu_bolunmus KOSUCU=sahte:/tmp/k38-s KOSUCU_ARM_TCG=1
```


## İki koşucu

İki koşucu adresini virgülle ayırın. Paylaşılan kapı önkoşulları aynı
koşucuda kalır. Her iki koşucu aynı Git paketini alır. Çalışma dizinleri
ve alınan durum dosyaları ayrıdır. Ulaşılamayan bir adres bildirilir ve
erişilebilir koşucuya tüm uzak kapılar verilir.

```sh
make test_tumu_bolunmus KOSUCU=sahte:/tmp/k38-a,sahte:/tmp/k38-b KOSUCU_ARM_TCG=1
```

## Codex ve entegrasyon betikleri

`otomasyon/test_takimi.sh` ölçümlü takımı çalıştırır. `KOSUCU` tanımlıysa
bölünmüş hedefi, değişken yoksa yerel hedefi seçer. Boş `KOSUCU` değeri
bölünmüş hedefin yerel kipini seçer. Yerel iş sayısı için
`KEMGU_TEST_IS` kullanılır ve varsayılan 10'dur.

```sh
otomasyon/test_takimi.sh
KOSUCU=sahte:/tmp/k38-s KEMGU_TEST_IS=6 otomasyon/test_takimi.sh
```

## Sorun giderme

| Belirti | Denetim |
| --- | --- |
| `/dev/kvm` bulunamıyor | `wsl -l -v` ile WSL2'yi, Windows sanallaştırma ayarını ve `nestedVirtualization=true` değerini kontrol edin. |
| KVM erişim reddi | `id` ve `ls -l /dev/kvm` ile grup eşleşmesini görün. Yeni bir kullanıcı oturumu açın. |
| SSH erişilemiyor | Koşucu adı, SSH portu, sunucu parmak izi, `sshd` ve yerel güvenlik duvarı kapsamını kontrol edin. |
| LLVM sürümleri farklı | Koşucuda `clang --version`, `llvm-config --version` ve `ld.lld --version` sonuçlarını Spark ile karşılaştırın. |
| Yetersiz kullanılabilir bellek | Bellek ölçümünü ve konuk tavanını inceleyin. En büyük x86 matrisinde iki 6 GiB konuk eşzamanlı çalışabilir. |
| Bir kapı kırmızı | `kapilar.tsv` ile tarafı, ilgili `make.log` ile ilk kâhin tanısını bulun. |

## İki CPU'da yüklü QEMU taraması

Kapının zaman bütçesini ve sürekli çekişme altındaki aralıklı hataları
incelemek için Spark'ta aşağıdaki hedefi çalıştırın. Hedef önce iki
TCG yük konuğu başlatır. Yük konukları ve sınanan kapı aynı iki host
CPU'suna sabitlenir. Tarama tam takımın dışında çalışır.

```bash
make -f tests/drivers/Makefile.drivers yuk-taramasi
make -f tests/drivers/Makefile.drivers yuk-taramasi YUK_TARAMA_SECENEKLERI='--listele'
make -f tests/drivers/Makefile.drivers yuk-taramasi YUK_TARAMA_SECENEKLERI='--cpu 10 11 --kapi calistir_arm_smp_asiri'
```

Varsayılan her kapıda 10 tur koşulur. `build/dalga49/yuk/tara-*/ozet.csv`
kapı başına hata sayısını, en uzun tarif süresini ve varsa bütçe oranını
verir. `turlar.csv` duvar süresini, CPU doluluğunu ve doğrulanan QEMU
başlatmalarını gösterir. Bir birleşik tarifin toplamı, içindeki her
konuğa uygulanan süre sınırından bağımsızdır. `--kapi` ile birden çok
hedef seçilebilir. `--tur` kısa tanı koşularını seçilen hedeflerle
sınırlar.

Dalga 58'de kök liste dışındaki 13 kapıyı taramak için Spark'ta
`python3 -B tests/qemu/dalga58_yuk.py` çalıştırın. İlk iki uygun CPU'da
iki TCG konuğuyla bir tur sürer. `build/d58-yuk-*/turlar.tsv` her
kapının dönüş kodunu, saniyeyi, CPU doluluğunu, yük doğrulamasını ve
beklenen başarı satırlarının eksiksizliğini kaydeder. Yük altında PXE
açılışları ve x86-64 büyük ön uç deneyleri sırayla çalışır.

Alt küme için her seçimi ayrı verin. Örneğin
`python3 -B tests/qemu/dalga58_yuk.py --kapi dalga58-pxe --kapi dalga58-g6`
yalnız G6 kapılarını ölçer. Yüksüz yerel doğrulama için
`make -f tests/drivers/Makefile.drivers test-dalga58` çalıştırın.

## Tek kapının konak maliyeti

Linux'ta depo kökünden çalıştırın.

```sh
python3 -B tools/kosucu/profil.py calistir_bm_x86_dosyalar_bolum_c_gezgin --dizin build/profil --aralik 0.05
make -f tests/drivers/Makefile.drivers test-dalga64
```

Her çağrı `build/profil` altında ayrı bir JSON kaydı bırakır ve make sonucunu döndürür. `sure` kapının geçen süresidir. `duvar` ve `cpu` alanları alt süreç türüne göre saniye toplamıdır. Bir Python kâhini QEMU’yu beklerken ikisinin de duvar saati ilerler. Süreleri toplayarak kapı süresini çıkarmayın. `adet` gözlenen süreç sayısıdır. Örnek aralığından kısa işler kaçabilir. `yazilan` Linux blok yazımı tahminidir.

Sıralı yerel takımda doğrudan hedeflere de `KEMGU_TAM_TAKIM=1` geçer. İçerik değişirse ELF yeniden üretilir. `KEMGU_ELF_ONBELLEK=0` ile aynı kapıyı önbelleksiz karşılaştırın. Çalışan iş kalmadığında yalnız `build/surec_elf_onbellek` silinerek soğuk başlangıç ölçülebilir.

| Spark örneği | Önce | Sonra |
|---|---:|---:|
| İki program ve iki derleyici, kapalı / isabet | 2,254 sn | 0,291 sn |
| Disk kapısının başlama anı | 1.274,31 sn | 221,0 sn |
| Dalga 63 / 64 ara takım duvarı | 24 dk 09 sn | 24 dk 27 sn |

İlk takımın sonuna kalan ARM ağ işi için geçmiş yoksa artık üç ölçümün medyanı kullanılır. Ayrıntılar [profil tablosunda](../docs/drivers/codex64_profil.md) ve [koşum günlüğünde](../docs/drivers/codex64_ilerleme.md).

Linux'ta yerel `test_tumu_olcum` kapı tariflerini varsayılan olarak örnekler. `build/kosucu/olcum/profil.json` son koşunun kapı bazlı sayaçlarını, `build/zaman_raporu.txt` süreç türü toplamlarını içerir. `KEMGU_PROFIL=0` örnekleme maliyetini ayrı ölçmek için kullanılabilir. Her koşu yeni bir dizinde toplanır. Önceki koşunun sayaçları eklenmez.

Rapordaki en çok yazan 20 kapı, Linux `ru_oublock × 512` sayacına göre sıralanır. Bu sayaç süreç ağacının tüm dosya sistemi yazımlarını kapsar. Yalnız `build/` dosyalarını ayıramaz. Günlükler, dosya sistemi önbelleği ve seyrek dosyalar nedeniyle kalan dosya boyutlarından farklıdır. Dosya düzeyindeki deneyde aynı `build/` girdileriyle dört FAT/ESP kurulumunda ortalama süre 327→208 ms, tur başına yazım 26.320.896→11.640.832 bayttı. Ara FAT kopyaları kaldırıldı. GPT, MBR, fsck ve imaj karşılaştırmaları korunuyor.
