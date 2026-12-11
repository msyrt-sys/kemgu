# x86 QEMU test koşucusu

KEMGU'nun x86 QEMU kapıları, Linux x86_64 üzerinde KVM kullanabilen
ayrı bir koşucuda çalışabilir. ARM QEMU, derleyici ve diğer kapılar
DGX Spark'ta koşar. ARM ve x86 konuklarını birlikte kullanan kapılar
ve onların bağımlılıkları Spark'ta kalır.

## Windows 11 ve WSL2

Windows'ta işlemcinin sanallaştırma desteğini firmware'de etkinleştirin ve
Ubuntu 24.04 dağıtımını WSL2 ile çalıştırın. `%UserProfile%\.wslconfig`
dosyasına aşağıdaki ayarları ekleyin. Örnek 32 GiB bellekli, 12 mantıksal
işlemcili bir Windows konağında WSL'e 22 GB ve 10 işlemci ayırır.
Koşucu, gördüğü kullanılabilir belleğe göre daha düşük iş sayısı seçebilir.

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
Dalga 40'ın WSL2 ölçümlerinde kırmızıya düşen TCP, ağ sağlamlığı, disk,
MSI, çoklu süreç ve SMP kapı grupları Spark'a atanır. Bu seçim için konak çekirdek sürümü
koşum başında sorgulanır.

Koşucuya Git HEAD ve kirli çalışma ağacı farkı taşınır. Sonuç dizini
konsolda yazılır. `build/kapilar.tsv` kapı başına konum, hızlandırıcı,
süre ve durum gösterir. `build/zaman.tsv` ham tarif ölçümlerini tutar.
Bölünmüş koşum, önceki kayıttaki başarılı kapı sürelerini okuyarak
koşucuda daha uzun kapıları önce başlatır.
Koşucu başlangıçta erişilemezse takım yerelde koşar ve neden bildirilir.
Eşitleme ya da yürütme başladıktan sonra bir hata toplam sonucu kırmızı
yapar.



## İsteğe bağlı ARM TCG

`KOSUCU_ARM_TCG=1`, Spark imaj denetiminin ARM iş kuyruğu konuğunu ve
gerekli UART mock önkoşulunu koşucuya taşır. KVM içeren ARM matrisleri
Spark'ta kalır. Gerçek koşucu kurulurken `kur.sh --arm-tcg` ile ARM QEMU
paketini ekleyin. Bu kip varsayılan olarak kapalıdır.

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
