# Dalga 210 süreç ölçümü

## Taban c2c4ee981

Tek vCPU, TCG. Bir ısınmadan sonra sekiz ayrı
[başlat ve bekle](../../tests/surec210/is.kem.in) penceresi. Tek açılışta
toplam komuta göre sıralı beşinci tur. Hücrelerde konuk komutu, dokunulan
veri sayfası, kopyalanan bayt, sıfırlanan bayt ve TLB işlemi var.

| Evre | x86-64 | ARM64 |
|---|---:|---:|
| Başlat | 1.725.470 / 2360 / 13027 / 9486336 / 2 | 345.169 / 325 / 8952 / 1093632 / 1 |
| İlk kullanıcı komutundan çıkış çağrısına | 77 / 4 / 0 / 0 / 0 | 1.449 / 19 / 0 / 4096 / 1 |
| Bitir | 1.790 / 18 / 0 / 0 / 1 | 7.602 / 27 / 0 / 0 / 0 |
| Topla ve bekleyene dön | 406.713 / 46 / 0 / 40960 / 1 | 84.907 / 26 / 0 / 0 / 1 |

[QEMU eklentisi](../../tests/surec210/say.c) kullanıcı saati okumalarının
arasındaki yürütülen komutları sayar. Sınırlar çocuk giriş adresi, çocuğun
tek sistem çağrısı ve ks_birak veya ael_kapat başlangıcıdır. Bellek
geri çağrısında bildirilen 4 GiB altındaki farklı sanal 4 KiB veri sayfaları
sayılır. Komut getirme ve donanımın tablo yürüyüşü dahil değildir. Aynı
sanal adresteki farklı süreçler evre içinde tek sayılır. TLB sütunu CR3
yazımı veya TLBI sayısıdır. REP tekrarları ayrı komut sayılabilir.

Baytlar süreç adres alanı için kaynak ve readelf -lW hesabıdır. ELF yükü
739 ve 760 bayt, üst tablo kopyası üç ve iki sayfa. Sıfırlamada x86
10 tablo + 2 ELF + 2048 öbek + 256 yığın, ARM 9 tablo + 2 ELF + 256
yığın ve ilk temasta bir öbek sayfası var. PC toplamada tabloları siler.
Çekirdek kayıtları, geçici tamponlar, argv ve ortam yazıları bu iki bayt
sütununa girmez.

## Sonra

| Ölçüm (başlat + bekle) | Önce | Sonra | Linux |
|---|---:|---:|---:|
| x86-64, TCG konuk komutu | 2.134.050 | 64.100 | 312.908 |
| ARM64, TCG konuk komutu | 439.127 | 223.821 | ölçülmedi |
| ARM64, KVM süresi (ns) | ölçülmedi | 46.658 | 75.228 |

Linux konuğu 256 MiB, tek vCPU, durağan program, `tests/surec210/linux.py`.

## Yalıtım

- x86 sıcak bloğu yalnız aynı yerleşimdeki çocuk süreçler arasında döner. İade sırasında PTE'nin kirli biti
  açık öbek ve yığın sayfaları, argv sayfası, üst tablolar ve ELF yaprakları silinir. Kök hiçbir işlemcide
  etkin değilken yapılır. PCID yoktur, her CR3 yazımı TLB'yi boşaltır; bayat kirli bit kalamaz.
- Çekirdek kullanıcı öbeğine ve yığınına yalnız kullanıcı sanal adresinden yazar. Fiziksel adresten yazan iki
  yol (`ks_on_kopyala`, `ks_elf_aktar`) ELF alanındadır, o alan her kurulumda sıfırlanır. Öbeğe fiziksel
  adresten ya da DMA ile yazan yeni bir yol eklenirse sayfa D bitine bakmadan silinmelidir.
- Ortak ELF sayfaları salt okunurdur; içerik 4096 bayt karşılaştırılarak eşlenir, sekiz sayfa sınırı vardır.
- Dört ARM bozması (`boz.py`: sıfırlama, ortak RW, TLB, iade) ve bir x86 bozması (kirli sayfa silinmesin)
  yakalanır. Dalga kesildi; kapı Claude tarafından koşulup bu bölüm yazıldı.
