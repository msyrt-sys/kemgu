# G6 ile Spark arasında PXE RAM diski deneyi

Bu plan yalnız yalıtılmış laboratuvar içindir. Otomatik kapı iki yerel
QEMU konuğu kullanır. Fiziksel G6 deneyi ayrı yürütülür. TFTP imzalı
veriyi **açık** taşır. Yalnız geçici test anahtarları, tek kullanımlık
defterler ve gizli olmayan örnek dosyalar kullanın. Güvenilen EFI
girişi gereklidir. İlk EFI'yi TFTP kendi başına doğrulayamaz.

## 1. Spark üzerinde yeni bir deneme hazırlayın

Depo kökünden, güvenilir x86 kabuk ELF'i `build/g6/k.elf` ve ARM
çekirdeği `build/kem_os.img` ile çalışın. Önceki denemeye ait bir dizini
kullanmayın. UEFI kaydının değiştirileceğini aşağıdaki sınırlar
bölümünden kontrol edin.

```sh
set -eu
umask 077
mkdir build/deney73
python3 tools/g6/gizli_ramdisk.py build/deney73/cift --mib 4
PYTHONPATH=tests/qemu:tools/g6 python3 - <<'PY'
from pathlib import Path
import os
from ramdisk import olustur
from dalga12_imaj import DATA, gpt
w = Path('build/deney73')
(w/'test.key').write_bytes(os.urandom(32))
a = w/'cift/ram/veri'
a.mkdir()
ornek = bytes((i * 37 + i // 101) % 256 for i in range(1048576))
(a/'ornek.bin').write_bytes(ornek)
(a/'ters.bin').write_bytes(ornek[::-1])
(w/'cift/es/gizli/alindi.bin').write_bytes(bytes(len(ornek)))
(w/'b.fat').write_bytes(olustur(w/'cift/es'))
gpt(w/'b.img', [(w/'b.fat', 0, DATA)])
PY
python3 tools/g6/imaj.py build/g6/k.elf build/deney73/yayin \
  --anahtar build/deney73/test.key --surum 73 --sunucu 10.57.0.1 \
  --ramdisk build/deney73/cift/ram
```

İmza anahtarı, B ve çalışma dizini yayın ağacının dışında kalır.
`--ramdisk` tek başına ham FAT32 imajı da kabul eder. Dizin girdisinde
8.3 ASCII adları kullanın. GPT diski ve önbellek seçeneği uygun değildir.
KEMRAM1 başlığı 128 bayt, gövdesi açılmış boyun küçük uçlu 64 bit
değerini ve imajın son sıfırları hariç baytlarını taşır. İmzalı
gövde en çok 16 MiB − 4096, açık imaj en çok 128 MiB olabilir.

## 2. Yayın ve alıcı

1. [G6 ağ açılışı](../../belgeler/G6_Ag_Acilis.md) ağ denetimlerini
   uygulayın. Yalnız deney kablosunda Spark 10.57.0.1, G6 DHCP
   10.57.0.12 beklenir. Farklı durumda devam etmeyin.
2. Aktarım yokken yalnız `yayin` dizinindeki aynı üretimden
   `KEMGU.EFI`, `KEMGU.KGU` ve `KEMGU.RD` dosyalarını salt okunur
   TFTP kökünde yayımlayın. DHCP açılış dosyası `KEMGU.EFI` olmalı.
   TFTP hizmet hesabının bu üç dosyayı okuyabildiğini doğrulayın.
   Sunucuda başka test çifti veya imza anahtarı yayımlamayın.
3. Spark üzerindeki ARM64 B konuğunu yalnız deneme adresinden
   gelen UDP 6600 trafiğine açın. Ağ filtresinde yalnız G6'ya izin verin.

```sh
qemu-system-aarch64 -accel tcg -M virt,gic-version=2 -cpu max \
  -display none -serial stdio -no-reboot -kernel build/kem_os.img \
  -global virtio-mmio.force-legacy=false \
  -drive file=build/deney73/b.img,format=raw,if=none,id=d0 \
  -device virtio-blk-device,drive=d0 \
  -netdev user,id=n,hostfwd=udp:10.57.0.1:6600-:6600 \
  -device virtio-net-device,netdev=n -device virtio-rng-device
```

## 3. G6'yı bir kez başlatın

SOL seri konsolunu açın. G6 tarafında klavye kullanılmaz. Ağdan tek
açılışta aşağıdakileri bekleyin.

```text
KEMGU EFI AG IMZA OK
RAMDISK ag 67108864 imzali
RAMDISK bagli /mnt/agram yazilabilir
BOLUM /mnt/agram 0 131072
KABUK_HAZIR
```

`RAMDISK RED`, sürüm uyuşmazlığı, disk eksikliği veya zayıf rastgelelik
kaynağında durun. NVMe ve USB salt okunur kalmalıdır. Her iki uçta
`gizli rastgele rapor` çalıştırın. B seri konsolunda şu komutları girin.

```text
ag ayarla 10.0.2.15/24 10.0.2.2
gizli sec otp b
```

A üzerinde SOL'den şu komutları gönderin.

```text
diskler
sistem durum
ag ayarla 10.57.0.12/24 10.57.0.1
gizli kok /ram/gizli
gizli sec otp a
gizli durum
```

`GIZLI kok /ram/gizli gecici`, `GIZLI UYARI RAM kok: imlec kalici degil; defteri bu oturumdan sonra SIL`
ve `GIZLI secildi otp a` beklenir. Oturum boyunca OTP'yi yeniden seçmeyin.

## 4. Aktarım ve bağımsız doğrulama

Her satırdan önce B'de `gizli dinle 6600` çalıştırın. `GIZLI dinliyor 6600`
görülünce 30 saniye içinde A komutunu gönderin. Ardından iki uçta da
`gizli durum` çalıştırın. PSK satırlarına geçerken önce B'de
`gizli sec psk b`, A'da `gizli sec psk a` çalıştırın. RAM uyarısı beklenmez.

| Kip | SOL üzerinden A komutu | A sonucu | B sonucu |
|---|---|---|---|
| OTP | `gizli gonder 10.57.0.1 6600 Merhaba` | GIZLI gonderildi 7 | GIZLI alindi 7 |
| OTP | `gizli dosya 10.57.0.1 6600 /ram/veri/ornek.bin` | GIZLI gonderildi 1048576 | GIZLI alindi 1048576 |
| PSK | `gizli gonder 10.57.0.1 6600 Selam` | GIZLI gonderildi 5 | GIZLI alindi 5 |
| PSK | `gizli dosya 10.57.0.1 6600 /ram/veri/ters.bin` | GIZLI gonderildi 1048576 | GIZLI alindi 1048576 |

İletiden sonra `GIZLI sira ret neden 2 0 0`, dosyadan sonra
`GIZLI sira ret neden 1025 0 0` beklenir. OTP'de sırasıyla
`GIZLI kalan AB BA 2097076 2097152` ve
`GIZLI kalan AB BA 1015695 2097152` beklenir. PSK imleci ilerletmez.
Her turda B'de mesajı okuyun ve dosyanın SHA-256 değerini
A'nın kaynak dosyasıyla karşılaştırın. Otomatik karşılığı
`make -f tests/drivers/Makefile.drivers test-dalga73` komutudur.

## 5. Sınırlar ve temizlik

EFI, işaretli A kimliğini ilk açılışta 64 yerlik `KemguRamOtp1`
değişkenine kaydeder. Aynı imajla yeniden açılışta
`RED defter yeniden kullanimi` beklenir. NVRAM silinirse veya imaj
başka cihaza taşınırsa bu güvence kaybolur. Deney için bu kaydı
sıfırlamayın. Yazılamayan veya dolu depoda OTP kullanmayın.

Herhangi bir hata, kesinti veya başarı sonrasında TFTP yayınını ve
yönlendirmeyi kaldırın. İki konuğu kapatın. G6 RAM'ini ve Spark
üzerindeki A.kgd, B.kgd, iki hat.psk, b.img, b.fat, KEMGU.RD,
yayın kopyaları, geçici test.key ve kalan çalışma kopyalarını kullanım
dışı bırakın ve silin. İmajı sonraki deneyde kullanmayın. Flash ve
yedeklerde fiziksel silme garantisi yoktur.
