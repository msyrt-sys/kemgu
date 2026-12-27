# KEMGU-OS'u Android telefonda dene (taslak)

> [!WARNING]
> **Bu tarif telefonda sınanmadı.** Komutlar yalnız ARM64 Linux'ta,
> donanım hızlandırması olmadan, tek yavaş işlemci çekirdeğinde QEMU 8.2.2
> ile ölçüldü. Termux'un kendi QEMU sürümü daha yenidir. O sürüm, Android'in
> süreç kısıtları ve telefon ısınması burada ölçülmedi.

KEMGU-OS telefonda Termux içindeki QEMU'da bir konuk olarak açılır.
Telefonun kendi sistemine dokunmaz, kök yetkisi istemez.

## Bilgisayarda paketi hazırla

Deponun kökünde çalıştır. Yalnız ARM64 Linux'ta denendi. `qemu-img`,
Ubuntu'da `qemu-utils` paketindedir.

<!-- telefon paket -->
```bash
make telefon_paketi
```

Komut önce çekirdeği QEMU'da dener, sonra
`build/telefon/kemgu-telefon.tar.gz` dosyasını yazar. Telefona yalnız bu
dosya gerekir, yaklaşık 1,5 MB tutar. İçinde çekirdek, ilk disk, `baslat.sh`,
kısa bir `OKU.md`, git karmasını taşıyan `SURUM` ve `SHA256SUMS` vardır.
Aynı commit ve aynı araçlarla yeniden üretilen paketin baytları aynıdır.

## Termux'u hazırla

1. Termux'ta QEMU'yu kur. Paket adı 27 Aralık 2026'da resmî Termux paket
   dizininde görüldü (`1:11.1.4`). İndirme boyu bağımlılıklar dışında
   yaklaşık 25 MB, kurulu boyu yaklaşık 370 MB.

<!-- telefon termux -->
```bash
pkg install qemu-system-aarch64-headless
```

2. Paketi USB ile telefonun `Download` klasörüne kopyala. Depolama izni
   istenirse ver, sonra paketi Termux'ta aç.

<!-- telefon kopya -->
```bash
termux-setup-storage
tar xzf ~/storage/downloads/kemgu-telefon.tar.gz -C ~
cd ~/kemgu-telefon
```

Paketin QEMU dışında bir isteği yoktur ve ağdan bir şey indirmez.

## Metin konsolunda aç

<!-- telefon metin -->
```bash
sh baslat.sh
```

`kemgu>` gelince `yardim` yaz. `/ev` altına yazdığın dosyalar bir sonraki
açılışta da durur. Çıkmak için `kapat` yaz. Konuk yanıt vermezse
Ctrl+A, ardından X QEMU'yu kapatır. Bu yolda son yazılanlar kaybolabilir.

Dosyaların `kemgu.qcow2` içindedir ve yazdıkça büyür. Yeni bir paketi aynı
yere açmak bu dosyayı değiştirmez. Silersen disk ilk hâline döner.

## Masaüstünü VNC ile aç

Telefona ayrıca bir VNC görüntüleyici gerekir. Burada belirli bir uygulama
sınanmadı.

<!-- telefon masaustu -->
```bash
sh baslat.sh masaustu
```

1. Termux'ta `kemgu>` gelince `baslat masaustu oturum` yaz.
2. Görüntüleyicide `127.0.0.1:5901` adresine bağlan. Parola yoktur.
   Adres yalnız telefonun içinden açılır, ama telefondaki öteki uygulamalar
   da bağlanabilir.
3. Masaüstünden Esc ile çık. Termux'ta `kapat` yaz.

## Bilinen sınırlar

- Bellek en az 128 MB olmalı. Çekirdek 114 MB'a kadar sabit adresler
  kullanır. 80 MB ve altında hiçbir ileti vermeden durur. Daha fazla bellek
  ölçülen açılışı hızlandırmadı. QEMU'nun kendisi yaklaşık 160 MB kullandı.
- Konuk boşta beklerken uyur. Bilgisayarda bir çekirdeğin %1 ile %3'ünü
  kullandı. Telefondaki pil etkisi ölçülmedi. İşin bitince konuğu kapat.
- `-smp 2` ölçümde kazanç getirmedi.
- Disk zorunludur. Disk olmadan kabuk açılmaz.
- Ağ kapalıdır. KVM kullanılmaz.
- Masaüstü 1280 × 800 açılır. Telefon ekranında yazılar küçük kalır.
- Ekran kapanınca Android, Termux'u durdurabilir. `termux-wake-lock`
  işe yarayabilir, burada doğrulanmadı.
