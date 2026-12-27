# KEMGU-OS'u sanal makinede aç

[Derleyiciyi kur](README.md). Linux'ta depo kökünde çalış.
İki konuk için de her iki QEMU paketine, Clang sürümüne uygun çalışma
zamanına ve OVMF'nin 4 MiB dosyalarına ihtiyacın var. Ubuntu'da ek paketleri kur.

<!-- sanal paket -->
```bash
sudo apt-get install qemu-system-arm qemu-system-x86 qemu-system-gui libclang-rt-dev python3-cryptography python3-pil device-tree-compiler dosfstools mtools gdisk util-linux time
```

Prova sırasında QMP ekranı denetler ve tuşları gönderir. Etkileşimli
pencere yerine görüntüsüz QEMU ve ayrı bir seri uç kullanılır.
ARM64 kabuğunda önce [seri komutları](../kullanici/arm.md) ve
`echo merhaba` komutunu dene. `yaz /ev/not.txt ilk` ile dosya oluştur,
`cat /ev/not.txt` ile oku. `yaz /ev/not.txt son` komutu `HATA var`
döndürür. İlk metni tekrar oku. `echo son > /ev/not.txt` ile değiştirip
aynı dosyayı yeniden oku. x86_64 üzerinde kapatmadan önce ilk oturumu
ve komut dizinindeki yardım sorgularını çalıştır.

## İmajları hazırla

<!-- sanal imaj -->
```bash
make kurulum_imajlari
```

Komut geçici sanal makineler açar. ARM64 ve x86_64 USB denemelerinde
`merhaba`, sanal ağdan açılışta `MASAUSTU HAZIR 1024x768` satırını ara.
Çıktıda ayrı bir satırda yazan ve `build/kurulum-` ile devam eden dizin
yolunu kopyala. Aynı terminalde aşağıdaki satırı çalıştır. İstendiğinde
yolu tırnaksız yapıştır ve Enter'a bas.

<!-- sanal dizin -->
```bash
read -r D
```

İki denemeyi sırayla çalıştır. Pencere için grafik oturumu gerekir.
Komutları QEMU'yu başlattığın terminale yaz. Her açılışta disk değişiklikleri
geçicidir. İki konukta da ağ kartı kapalıdır.

## ARM64

<!-- sanal arm -->
```bash
qemu-system-aarch64 -accel tcg -M virt,gic-version=2 -cpu cortex-a72 \
  -kernel build/kem_os.img -no-reboot -m 512M -nic none \
  -global virtio-mmio.force-legacy=false \
  -drive "file=$D/gpt.img,format=raw,if=none,id=d0,snapshot=on" \
  -device virtio-blk-device,drive=d0 -device ramfb -device virtio-tablet-device -device virtio-keyboard-device \
  -monitor none -serial stdio
```

Seri terminalde `kemgu>` görünce ilk satırı yaz. Veri diskindeki
`/ev/bin/masaustu.elf` açılır. 1280 × 800 ekranda **Terminal 1** başlığını
görünce QEMU penceresine odaklan ve Esc tuşuna bas. Seri terminalde istem
geri gelince son satırı yaz. Sanal makine kapanır.

<!-- konuk arm -->
```text
baslat masaustu oturum
Esc
kapat
```

## x86_64

<!-- sanal x86 -->
```bash
qemu-system-x86_64 -M q35 -accel tcg -m 512M -vga std \
  -drive if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.fd \
  -drive "if=pflash,format=raw,file=$D/vars.fd,snapshot=on" \
  -no-reboot -nic none -device qemu-xhci,id=x \
  -drive "file=$D/kem_os_usb.img,format=raw,if=none,id=u,snapshot=on" \
  -device usb-storage,bus=x.0,drive=u,bootindex=1 -monitor none -serial stdio
```

Önce UEFI açılış yazıları gelir. Terminalde `KABUK_HAZIR` ve
`MASAUSTU HAZIR 1024x768` satırlarını bekle. Bu USB imajı masaüstünü
kendisi açar. Bir terminal penceresi ve altta görev çubuğu görürsün.

QEMU'yu başlattığın terminalde aşağıdaki satırları **tek tek** yaz.
Her `masaustu kapat` sonrasında `cikis=0]` ve ardından `KABUK_HAZIR`
görünene kadar bekle. İkinci komutla masaüstü yeniden açılır.
`MASAUSTU HAZIR` gelince üçüncü komutla kabuğa dön.
[Kabuğu denemek](../kullanici/README.md) istersen son satırdan önce
dur. Son komut sanal makineyi kapatır.

<!-- konuk x86 -->
```text
masaustu kapat
masaustu ac
masaustu kapat
kapat
```

Soket yolu çok uzun uyarısı alırsan depoyu daha kısa bir dizinde aç.
İmaj bulunamazsa `D` değerine bu koşumun dizinini verdiğinden emin ol.
OVMF dosyası yoksa ilk kurulumdaki `ovmf` paketini kontrol et.
Grafik penceresi açılamıyorsa önce imaj üretiminin seri günlüklerini
incele. Dizin içinde `arm.log`, `x86.jsonl` ve `pxe.jsonl` vardır.
Bu denemenin imajlarını ve anahtarlarını gerçek bilgisayarda kullanma.
[USB ve ağdan açılış](donanim.md) ayrı bir hazırlık gerektirir.
Android telefon için [sınanmamış bir taslak](telefon.md) var.
