# KEMGU kurulumu

Kaynak deposunun kökünde çalış. Konak işlemcine uygun LLVM ara kodu
`tohum/` altında sıkıştırılmış olarak gelir. Derleme önce
`tohum/SHA256` kaydını doğrular. Clang ile ilk derleyiciyi bağlar.
Bu derleyici `selfhost/codegen.kem` dosyasını derler. Sonuç Linux'ta
`build/kemgu`, Windows'ta `build/kemgu.exe` olur.

## Linux ARM64 ve x86_64

Ubuntu'da aşağıdaki paketleri hazırla. Python 3.11 veya üstünü kullan.
GCC, C çalışma zamanının nesne dosyasını üretir.

<!-- kurulum linux paket -->
```bash
sudo apt-get install bash coreutils diffutils grep sed git make python3 clang gcc binutils libc6-dev
```

<!-- kurulum linux derle -->
```bash
make all build/kdl_runtime.o
```

## Windows x86_64

MSYS2 UCRT64 kabuğunu aç. Windows için Python 3.11 veya üstünü
`python3` adıyla erişilebilir tut. Clang64 araçlarını öne al.

<!-- kurulum windows paket -->
```bash
pacman -S --needed bash coreutils diffutils grep sed git mingw-w64-ucrt-x86_64-make mingw-w64-ucrt-x86_64-gcc mingw-w64-clang-x86_64-clang mingw-w64-clang-x86_64-compiler-rt mingw-w64-ucrt-x86_64-python
```

<!-- kurulum windows derle -->
```bash
export PATH=/clang64/bin:/ucrt64/bin:$PATH
export PYTHONUTF8=1
mingw32-make all build/kdl_runtime.o
```

## İlk deneme

Seçtiğin kabukta devam et. Aşağıdaki komut yeni bir `ilk.kem` dosyası
yazar. Aynı adlı dosyan varsa önce yedekle. Son satırın çıktısı `42` olmalı.

<!-- kurulum ortak çalıştır -->
```bash
printf '%s\n' 'işlev main() -> tam32 {' '    yazdir_tam(6 * 7);' '    ver 0;' '}' > ilk.kem
./build/kemgu --llvm ilk.kem > build/ilk.ll
clang -O2 build/ilk.ll build/kdl_runtime.o -o build/ilk.exe
./build/ilk.exe
```

Derleme kesilirse ilk hataya bak. Tohum bulunamadıysa konak mimarisini
kontrol et. Karma uyuşmadıysa güvenilir depo kopyasını geri yükle.
Programı değiştirmek için [dil kitabını](kitap/01-baslangic.md) aç.

## QEMU hazırlığı

Linux'ta Clang sürümüyle eşleşen `libclang-rt-dev` gerekir. `llvm`
paketindeki `opt` ve `llvm-objcopy` PATH'te bulunmalı. QEMU deneyleri
için `/usr/share/OVMF/OVMF_CODE_4M.fd` ve `OVMF_VARS_4M.fd` dosyalarını
kontrol et. Python 3.11 veya üstünü kullan. İmaj üretimi için
`python3-cryptography`, ekran denetimleri için `python3-pil`,
aygıt ağacı ve disk denetimleri için `device-tree-compiler`,
`dosfstools`, `mtools` ve `gdisk` kur. Ayrıca [paket tablosundaki](KURULUM.md) iki Linux satırının birleşimini kur.

## KEMGU-OS'u dene

Linux'ta `make calistir_kurulum_qemu` imajları geçici bir `build/`
alt dizininde hazırlar, sanal makineleri sırayla açar ve deneme
dosyalarını kaldırır. Ürünleri saklamak için aynı adımları
`make kurulum_imajlari` ile çalıştır. Yazdırılan `build/kurulum-…`
yolunu `D` değişkenine ata. Örneğin `D=build/kurulum-abc` yazarken
son kısmı kendi dizin adına göre değiştir.

| Konuk | Ürün ve beklenen sonuç |
|---|---|
| ARM64 | `build/kem_os.img` çekirdeği ve `gpt.img` veri diski. `kemgu> ` isteminde `echo merhaba` yanıtı `merhaba`. |
| x86_64 USB | `kem_os_usb.img` içinde EFI ve FAT bölümleri. `KABUK_HAZIR` ardından aynı komut ve yanıt. |
| x86_64 PXE | `pxe/KEMGU.EFI` giriş dosyası, `KEMGU.KGU` imzalı çekirdek paketi ve `KEMGU.RD` imzalı RAM diski. `masaustu ac` ardından `MASAUSTU HAZIR 1024x768`. |

Seri günlükleri aynı dizinde `arm.log`, `x86.jsonl` ve `pxe.jsonl`
adlarıyla bulabilirsin. PXE denemesi yalnız QEMU'nun yalıtılmış
TFTP kökünü kullanır. Her üretimde tek kullanımlık bir test anahtarıyla
imzalanır. Üç dosyayı birlikte tut. Bu paketin sunucu adresi QEMU
içindir. Fiziksel G6 için kendi yayın anahtarın ve yetkili TFTP
sunucunun adresiyle yeniden paketlemek gerekir. UEFI IPv4 PXE
açılışında başlangıç dosyası `KEMGU.EFI` olmalı.

### Etkileşimli kabuk

`D` değerine komutun yazdırdığı gerçek yolu koy. Her denemeyi
ayrı çalıştır. Seri konsoldan çıkmak için Ctrl+A ardından X kullan.

<!-- qemu arm -->
```sh
qemu-system-aarch64 -accel tcg -M virt,gic-version=2 -cpu cortex-a72 \
  -nographic -kernel build/kem_os.img -no-reboot -m 512M -nic none \
  -global virtio-mmio.force-legacy=false \
  -drive "file=$D/gpt.img,format=raw,if=none,id=d0,snapshot=on" \
  -device virtio-blk-device,drive=d0
```

x86_64 için OVMF kullan. `snapshot=on` deneme sırasında USB
imajının değişmesini önler. Seri kabukta `yardim` yaz.

<!-- qemu x86 -->
```sh
qemu-system-x86_64 -M q35 -accel tcg -m 512M -nographic -vga none \
  -drive if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.fd \
  -drive "if=pflash,format=raw,file=$D/vars.fd,snapshot=on" \
  -no-reboot -nic none -device qemu-xhci,id=x \
  -drive "file=$D/kem_os_usb.img,format=raw,if=none,id=u,snapshot=on" \
  -device usb-storage,bus=x.0,drive=u,bootindex=1
```

Grafik oturumu için `-nographic` ve `-vga none` yerine `-vga std -serial mon:stdio`
kullan. Kabukta `masaustu ac` yaz. Alt+F1 uygulamaları açar.
`masaustu kapat` ile kabuğa dön. Ayrıntılar
[kullanıcı kılavuzunda](KEMGU_OS_Kullanici_Kilavuzu.md).

### USB ve PXE

USB ve ağ açılışında önce [donanım kılavuzundaki](G6_Mini_Donanim.md)
ortam ve imza koşullarını gözden geçir. QEMU imajını fiziksel diske yazma.
Tam kullanıcı programları için Linux üzerinde `make kem_os_usb.img`
hedefi `build/kem_os_usb.img` üretir.

## Sanal NVMe kurulumu

Bu tarif x86_64, UEFI ve 512 baytlık mantıksal sektörler içindir. Aşağıdaki
sınama her seferinde `build/` altında boş bir NVMe imajı oluşturur. USB
kurulum ortamını ve ikinci bir SATA imajını da kendisi hazırlar.

Aşağıdaki adımlar kurucu içeren ayrı bir sınama imajı gerektirir.

## Seri konsolda kurulum

1. KEMGU kurulum ortamını açın. `diskler` ile bağlı bölümleri,
   `kur --liste` ile iç disk adlarını ve sektör sayılarını okuyun.
   Algılama sırası değişebilir. Ad ile kapasiteyi eşleştiremezseniz durun.
2. Bu sınamada boş imajın adı `nvme0`. `kur nvme0` yalnız onay ister.
   Hedefi doğruladıktan sonra `kur nvme0 --evet` yazın. Açılış diski
   ve bağlı bölümü olan disk reddedilir. Eski `--onayla` biçimi de
   desteklenir. Veri silme kipini kullanmayın.
3. `KUR TAMAM` görülünce kapatıp USB'yi çıkarın. Kurulu NVMe'den
   yeniden açın. `/ev` ayrı FAT32 veri bölümündedir.
4. `kur dogrula` çalıştırın. İmzalı test ortamı için beklenen sonuç
   `KUR DOGRULA OK`. Eksik anahtar, eksik imza ve içerik uyuşmazlığı
   birer hatadır. Bu durumda imajı güvenilir kurulum ortamıyla karşılaştırın.

## Kesinti, imza ve geri dönüş

Kurucu EFI dizinindeki adı kopyalarken geçici olarak `KEMGU.TMP` yapar.
ESP yazıları diske iletildikten sonra aynı dizin sektörüne kalıcı adı
yazar ve yeniden eşitler. Bölüm tablosu en son yayımlanır. Sınama veri
aşamasında QEMU'yu kapatıp hedefteki ESP'yi konaktan okur. Ardından
kurulumu yineler, koruyucu MBR'yi, GPT denetim toplamlarını ve iki FAT32
bölümünü doğrular. Bu deney her olası güç kesintisini kapsamaz.

Sınama imajında `/EFI/KEMGU/KUR.IMZ` üç imzalı KEMUPD1 başlığı içerir.
Sırasıyla EFI yükleyicisi, `AYAR.TXT` ve temel `CEKIRDEK.ELF` için
boy ve SHA-256 denetlenir. `BOOTX64.EFI` de ilk başlıkla eşleşmelidir.
Ed25519 doğrulaması ortamdaki `/KEMGU/YAYINCI.PUB` anahtarına dayanır.
Bu nedenle ortamın ve anahtarın güvenilirliği ayrıca sağlanmalıdır.
Eski imzasız ortamların kopyalanması imza üretmez. Deneme için üretilen
geçici anahtarlar yalnız ilgili QEMU koşumunda kullanılır.

A/B güncellemesi ayrı bir yoldur. Yerel sınama sunucusundan alınan
imzalı aday B'ye yerleşir. Sağlıklı açılış durum kaydını onaylar.
Bozuk adayla iki denemeden sonra EFI, A'ya dönüşü kaydeder. Kâhin
`YUVA-B.DAT` ve iki çekirdeği imajdan okuyarak sonucu sınar.
