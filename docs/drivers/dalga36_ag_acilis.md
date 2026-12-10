# UEFI PXE ve HTTP açılışı

```sh
make -f tests/drivers/Makefile.drivers ag_acilis_imaj
python3 tools/donanim/ag_acilis_sunucu.py build/ag_acilis
```

İmaj dizinindeki `BOOTX64.EFI`, ağdan yüklenen EFI uygulamasını ve içine
yerleştirilmiş çekirdek ELF'ini içerir. Firmware yalnız bu dosyayı
indirir. Ayrı `CEKIRDEK.ELF` dosyası imajı incelemek için sunulur.
EFI uygulaması, diskteki açılışla aynı ELF denetimlerini uygular.

Sunucu varsayılan olarak TFTP için `127.0.0.1:6969`, HTTP için
`127.0.0.1:8080` kullanır. QEMU'da PXE kapısı yerleşik TFTP ile
`tftp=<imaj dizini>,bootfile=BOOTX64.EFI` ayarını kullanır. HTTP Boot
kapısı, yalnız QEMU konuğunun eriştiği bir URI'yi OVMF seçeneğine yazar
ve TCP bağlantısını `127.0.0.1` üzerindeki sunucuya iletir.

```sh
make -f tests/drivers/Makefile.drivers calistir_dalga36_ag_acilis
```

Bu kapı iki derleyiciyle ağdan açılır, PTY üzerinden kabuğa komut gönderir,
bozuk imajı dener ve açılış süresini kaydeder.
