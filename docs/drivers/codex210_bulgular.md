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
