# Dalga 73 ilerleme notu

## 1. Ölçüm

Taban efc6c6b6, görev 89c9ba54. KEMUPD2 başlığı 128 bayt. Gövde sınırı
16 MiB − 4096, tablo 4 + 52 × dosya sayısı. Çekirdeğe ek en çok 15
8.3 adlı, aynı mimariden ELF64 dosyası var. EFI ag_dogrula tek kayıt
bekliyor. ag.h IPv4 TFTP READ_FILE (1400), 32 MiB yığın, Ed25519 ve
SHA-256 denetimi sonrası ELF 184. baytta. Hatalı çekirdek açılışı durdurur.

Acilis v1 ilk 192 bayt, bilgi sayfası 4096, PXE1 +1704. UEFI haritası
alan 9–12. Çerçeve ayırıcı yalnız tür 3/4/7 kullanıyor. LoaderData (2)
4 GiB altında korunur. ESP ramdisk.img yolu 1 KiB–128 MiB, sektör
hizalı, MBR/GPT içindeki FAT32 bölümlerini arıyor. /ram bağımsız
düğüm tablosu (8 sayfa, kurulu sistemde 4096). Ağ diski için ham FAT32
ve ayrı imzalı dosya seçildi. Böylece çekirdek paket biçimi değişmez
ve disk reddi çekirdeğin açılmasını engellemez.

Dalga 58 kapısı iki derleyicide toplam 20 QEMU koşumu, rc=0.
Sağlam indirme 1170/1027 ms, ELF 3211624/3457376 bayt.
İmza ve gövde bozma beklenen reddi verdi. İlk doğrudan çağrıda x86
nesneleri eksikti, Make önkoşullarıyla giderildi.
