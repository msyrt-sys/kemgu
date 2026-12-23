# Kurulum

Bu kılavuz kaynak ağacının kökünden başlar. Derleyiciyi çalıştırmak
için bir konak, KEMGU-OS'u açmak için ayrıca bir QEMU konuğu gerekir.
Linux ARM64 konakta x86_64 konuğu, Linux x86_64 konakta ARM64 konuğu
çalıştırabilirsin. Aşağıdaki sanal makine adımları Linux içindir.

## Paketler

Ubuntu'da Linux satırlarının birleşimini kur. İlk satır x86_64 CI
ortamının açıkça istediği paketleri, ikinci satır yerel ARM64
geliştirme ortamını verir. İkisinde de Bash ve Python 3 kullan.
Windows'ta MSYS2 UCRT64 kabuğunda son satırı `pacman -S --needed` ile kur.

| Ortam | Paketler |
|---|---|
| Linux CI | `clang gcc make file llvm lld ovmf` |
| Linux ARM64 | `clang gcc make lld llvm libclang-rt-dev qemu-system-arm qemu-system-x86 util-linux time git python3` |
| Windows | `mingw-w64-ucrt-x86_64-gcc mingw-w64-ucrt-x86_64-make mingw-w64-clang-x86_64-clang mingw-w64-clang-x86_64-compiler-rt file` |

Linux'ta Clang sürümüyle eşleşen `libclang-rt-dev` gerekir. `llvm`
paketindeki `opt` ve `llvm-objcopy` PATH'te bulunmalı. QEMU deneyleri
için `/usr/share/OVMF/OVMF_CODE_4M.fd` ve `OVMF_VARS_4M.fd` dosyalarını
kontrol et. Python 3.11 veya üstünü kullan. İmaj üretimi için
`python3-cryptography`, ekran denetimleri için `python3-pil`,
aygıt ağacı ve disk denetimleri için `device-tree-compiler`,
`dosfstools`, `mtools` ve `gdisk` kur. Bunlar tablodaki paketlere ektir.

## Tohumdan derleme

Temiz bir kaynak ağacında `make`, depodaki tohumdan
(`tohum/codegen.<üçlü>.ll.gz`, karması `tohum/SHA256`te sabit) KEMGU
derleyicisini kurar ve onunla `selfhost/codegen.kem` dosyasını yeniden
derler. Sonuç `build/kemgu` olur; `build/codegen` aynı ikilidir. C
derleyicisi gerekmez. `clang` tohumu ve çalışma zamanını bağlar.

```bash
make
make build/codegen build/kdl_runtime.o
make calistir_kitap
```

Windows'ta Git ve UTF-8 destekli Python 3 de PATH'te bulunmalı.
Clang64 dizinini öne al. MSYS2 UCRT64 kabuğunda şu sırayı kullan.

```bash
export PATH=/clang64/bin:/ucrt64/bin:$PATH
export PYTHONUTF8=1
mingw32-make
mingw32-make build/codegen.exe build/kdl_runtime.o
mingw32-make calistir_kitap
```

Tam takımı Linux'ta `make -j10 --output-sync=target test_tumu_olcum`
ile çalıştır. Rapor `build/zaman_raporu.txt` içindedir. Windows'ta
`mingw32-make -k -j4 --output-sync=target test_tumu` kullan.
Eksik araç yüzünden atlanan kapıları günlükten kontrol et. Özellikle
QEMU olmadan derleme sonucu konuk açılışını göstermez.

## Derleyiciyi sına

Depo kökünde `make calistir_kitap` çalıştır. Aşağıdaki program iki derleyici
için de ilk denemedir. İşlem sonucunu tek satırda görmelisin.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    yazdir_tam(6 * 7);
    ver 0;
}
```
```cikti
42
```

İlk programını yazmak için [dil kitabını](kitap/01-baslangic.md) aç.
Bir hata görürsen [tanı dizininde](kitap/tani-dizini.md) kodunu ara.

## KEMGU-OS'u dene

Linux'ta `make calistir_kurulum_qemu` imajları geçici bir `build/`
alt dizininde hazırlar, sanal makineleri sırayla açar ve deneme
dosyalarını kaldırır. Ürünleri saklamak için aynı adımları
`make kurulum_imajlari` ile çalıştır. Yazdırılan `build/kurulum-…`
yolunu aşağıda `D` değişkenine ata.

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

```bash
D=build/kurulum-…
qemu-system-aarch64 -M virt,gic-version=2 -cpu cortex-a72 -m 512M \
  -accel tcg -nic none -nographic -kernel build/kem_os.img \
  -global virtio-mmio.force-legacy=false \
  -drive "file=$D/gpt.img,format=raw,if=none,id=d0,snapshot=on" \
  -device virtio-blk-device,drive=d0
```

x86_64 için OVMF kullan. `snapshot=on` deneme sırasında USB
imajının değişmesini önler. Seri kabukta `yardim` yaz.

```bash
qemu-system-x86_64 -M q35 -accel tcg -m 512M -nic none -nographic \
  -drive if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.fd \
  -drive "if=pflash,format=raw,file=$D/vars.fd,snapshot=on" \
  -device qemu-xhci,id=x \
  -drive "file=$D/kem_os_usb.img,format=raw,if=none,id=u,snapshot=on" \
  -device usb-storage,bus=x.0,drive=u,bootindex=1
```

Grafik oturumu için `-nographic` yerine `-vga std -serial mon:stdio`
kullan. Kabukta `masaustu ac` yaz. Alt+F1 uygulamaları açar.
`masaustu kapat` ile kabuğa dön. Ayrıntılar
[kullanıcı kılavuzunda](KEMGU_OS_Kullanici_Kilavuzu.md).

### USB'ye aktarım

**Uyarı. Bu işlem hedefteki bütün verileri siler.** QEMU için gerekmez.
Fiziksel kurulumda yalnız içeriğini yedeklediğin, kapasitesini ve seri
numarasını doğruladığın boş USB belleği kullan. `<AYGIT>` tüm aygıtı
belirtir. Yanlış seçim sistem diskini silebilir. Bölümlerini ayırmadan
yazma. Aşağıdaki satır otomatik denemenin parçası değildir.

```text
dd if="$D/kem_os_usb.img" of=<AYGIT> bs=4M conv=fsync
```

Bu deneme imajı sınırlı bir program kümesi içerir. Tüm kullanıcı
programlarıyla USB imajı üretmek için `make kem_os_usb.img` kullan.
Çıktısı `build/kem_os_usb.img` olur.
