# KEMGU-OS'u Android telefonda dene (taslak)

> [!WARNING]
> **Bu tarif telefonda sınanmadı.** Komutlar yalnız ARM64 Linux'ta,
> donanım hızlandırması olmadan, tek yavaş işlemci çekirdeğinde QEMU 8.2.2
> ile ölçüldü. Termux'un kendi QEMU sürümü daha yenidir. O sürüm, Android'in
> süreç kısıtları ve telefon ısınması burada ölçülmedi.

KEMGU-OS telefonda Termux içindeki QEMU'da bir konuk olarak açılır.
Telefonun kendi sistemine dokunmaz, kök yetkisi istemez.

## Bilgisayarda iki dosyayı hazırla

[Sanal makine sayfasındaki](qemu.md) “İmajları hazırla” bölümünü
uygula ve `D` değerini ata. Aynı
terminalde aşağıdaki satırları çalıştır. `qemu-img`, Ubuntu'da
`qemu-utils` paketindedir.

<!-- telefon paket -->
```bash
mkdir -p build/telefon
gzip -9nc build/kem_os.img > build/telefon/kem_os.img.gz
qemu-img convert -c -O qcow2 "$D/gpt.img" build/telefon/kemgu.qcow2
```

Telefona yalnız bu iki dosya gerekir. Birlikte yaklaşık 2 MB tutar.
Çekirdeği açman gerekmez, QEMU sıkıştırılmış dosyayı kendisi okur.
Disk, yazdıkça telefonda büyür.

## Termux'u hazırla

1. Termux'ta QEMU'yu kur. Paket adı 27 Aralık 2026'da resmî Termux paket
   dizininde görüldü (`1:11.1.4`). İndirme boyu bağımlılıklar dışında
   yaklaşık 25 MB, kurulu boyu yaklaşık 370 MB.

<!-- telefon termux -->
```bash
pkg install qemu-system-aarch64-headless
```

2. İki dosyayı USB ile telefonun `Download` klasörüne kopyala.
   Depolama izni istenirse ver, sonra dosyaları Termux'a al.

<!-- telefon kopya -->
```bash
termux-setup-storage
mkdir -p ~/kemgu
cp ~/storage/downloads/kem_os.img.gz ~/storage/downloads/kemgu.qcow2 ~/kemgu/
cd ~/kemgu
```

## Metin konsolunda aç

`~/kemgu` dizininde tek komut yeter.

<!-- telefon metin -->
```bash
qemu-system-aarch64 -accel tcg -M virt,gic-version=2 -cpu cortex-a72 \
  -smp 1 -m 128M -nographic -kernel kem_os.img.gz -no-reboot -nic none \
  -global virtio-mmio.force-legacy=false \
  -drive file=kemgu.qcow2,format=qcow2,if=none,id=d0 \
  -device virtio-blk-device,drive=d0
```

`kemgu>` gelince `yardim` yaz. `/ev` altına yazdığın dosyalar bir sonraki
açılışta da durur. Çıkmak için `kapat` yaz. Konuk yanıt vermezse
Ctrl+A, ardından X QEMU'yu kapatır. Bu yolda son yazılanlar kaybolabilir.

## Masaüstünü VNC ile aç

Telefona ayrıca bir VNC görüntüleyici gerekir. Burada belirli bir uygulama
sınanmadı.

<!-- telefon vnc -->
```bash
qemu-system-aarch64 -accel tcg -M virt,gic-version=2 -cpu cortex-a72 \
  -smp 1 -m 128M -kernel kem_os.img.gz -no-reboot -nic none \
  -global virtio-mmio.force-legacy=false \
  -drive file=kemgu.qcow2,format=qcow2,if=none,id=d0 \
  -device virtio-blk-device,drive=d0 -device ramfb \
  -device virtio-tablet-device -device virtio-keyboard-device \
  -display vnc=127.0.0.1:1 -k tr -serial mon:stdio
```

1. Termux'ta `kemgu>` gelince `baslat masaustu oturum` yaz.
2. Görüntüleyicide `127.0.0.1:5901` adresine bağlan. Parola yoktur.
   Adresi `0.0.0.0` yapma, yoksa aynı ağdaki herkes bağlanabilir.
3. Masaüstünden Esc ile çık. Termux'ta `kapat` yaz.

`-k tr` gereklidir. KEMGU'nun varsayılan klavyesi Türkçe Q olduğu için
bu seçenek olmadan `i` tuşu `ı` yazar.

## Bilinen sınırlar

- Bellek en az 128 MB olmalı. Çekirdek 114 MB'a kadar sabit adresler
  kullanır. 80 MB ve altında hiçbir ileti vermeden durur. Daha fazla bellek
  ölçülen açılışı hızlandırmadı. QEMU'nun kendisi yaklaşık 160 MB kullandı.
- Seri kabuk boşta beklerken de bir çekirdeği sürekli meşgul eder.
  Telefon ısınır ve pil hızla azalır. İşin bitince konuğu kapat.
- `-smp 2` ölçümde kazanç getirmedi, boşta iki çekirdeği meşgul etti.
- Disk zorunludur. Disk olmadan kabuk açılmaz.
- Ağ kapalıdır. KVM kullanılmaz.
- Masaüstü açılır açılmaz basılan ilk tuş ara sıra kayboluyor. Harf
  görünmezse yeniden bas.
- Masaüstü 1280 × 800 açılır. Telefon ekranında yazılar küçük kalır.
- Ekran kapanınca Android, Termux'u durdurabilir. `termux-wake-lock`
  işe yarayabilir, burada doğrulanmadı.
