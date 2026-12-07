# KEMGU-OS kullanıcı kılavuzu

KEMGU-OS kabuğu x86_64 UEFI konuğunda ekrandan ve klavyeden,
ARM64 konuğunda ise PL011 seri konsoldan kullanılır. Bu
kılavuzdaki x86 örnekleri önyükleme USB'si olan test
konuğunu esas alır. ARM örnekleri ayrı bölümde gösterilir.

## Diskler ve dosyalar

`pwd` çalışma dizinini, `ls` dizin girdilerini, `diskler`
bağlanan bölümleri gösterir. `cd` ile dizin değiştirin ve
`cat` ile dosya okuyun. `/diskler` altında aygıt ve bölüm adı
kullanılır. x86 UEFI'de `/ev` önyükleme aygıtının yazılabilir
veri bölümüdür. EFI Sistem Bölümü salt okunurdur. `/ram`
x86'da geçici dosyalar içindir.

Aşağıdaki oturum, önyükleme USB'sinin ikinci bölümündeki
`bin` dizininde aynı dosyayı önce oluşturur, sonra sonuna
bir satır ekler. Son komut `ilk` ve `ikinci` satırlarını
gösterir.

```text
bagla --yazilabilir usb0p2
cd /diskler/usb0p2/bin
echo ilk > n.txt
echo ikinci >> n.txt
kedi < n.txt
```

`mkdir` dizin oluşturur, `yaz` metni dosyaya kaydeder,
`cp` dosya kopyalar, `mv` taşır, `sil` dosya ve
`rmdir` boş dizin kaldırır. FAT32 uzun adları, Türkçe
karakterleri ve kısa ad çakışmalarını destekler.

```text
mkdir /ev/agac
mkdir /ev/agac/alt
yaz /ev/agac/alt/çığ.txt içerik
find /ev/agac -name *.txt
cp -r /ev/agac /ev/kalici
du /ev/kalici
df /ev/kalici
```

`find` iç içe dizinlerde ad arar. `du` ayrılan baytı,
`df` toplam, kullanılan ve boş küme sayısını ve küme
boyutunu verir. x86'da `rm -r` önyükleme verisinde ve
`/ram` içinde çalışır. Kök ve geçerli dizin korunur.
`sync` bekleyen disk yazmalarını tamamlar.

## Yönlendirme ve boru

`>` dosyayı oluşturur veya içeriğini değiştirir, `>>`
sonuna ekler, `<` standart girdiyi bir dosyadan alır.
`|` bir komutun standart çıktısını sonraki komuta
bağlar. Bir boruda en çok üç aşama vardır.

```text
kedi < iz.txt | bul ağaç | say > sonuc.txt
kedi < utf.txt | head -n 2
wc -w < utf.txt
kedi < utf.txt | sort
kedi < utf.txt | uniq
```

Bu örnekler kapıda hazırlanan UTF-8 girdileri kullanır.
`tail -n` son satırları, `grep` düzenli ifadeyle eşleşen
satırları, `diff` iki girdinin satır farkını üretir.
`$?` son çıkış kodudur. `grep` eşleşme bulamadığında ve
`diff` fark bulduğunda kod 1 olur.

## Betik ve ortam

`ayarla` bir kabuk değişkeni tanımlar. `ortam` tanımları
gösterir. `$AD` gibi bir başvuru, değişkenin değerini
ekler. Betikte `#` ile başlayan satırlar yorumdur.

```text
ayarla AD=ağaç
echo $AD
ayarla AD=ikinci
ortam
calistir -e deneme.ks
echo $?
calistir deneme.ks
```

`calistir -e` ilk hata veya sıfır dışı çıkış kodunda durur.
Kapıdaki `deneme.ks` örneğinde ilk koşum 1 döndürür.
`-e` olmadan sonraki satırlar çalışır. `/ev/.kabukrc`
varsa açılışta okunur ve değişkenler açılan kabuğa geçer.

## Düzenleyici, geçmiş ve işler

x86 kabuk isteminde `Ctrl+A` satır başına, `Ctrl+E` satır
sonuna gider. `Ctrl+K` imleçten satır sonuna kadar siler.
`Ctrl+R` geçmişte yazdığınız metni sondan başa arar. Yeniden
`Ctrl+R` daha eski eşleşmeye geçer. Enter bulunan komutu
çalıştırır. Esc önceki taslağı ve imleci geri getirir.

x86 ekranında aşağıdaki komut düzenleyiciyi açar.
`Ctrl+S` diske kaydeder. `Ctrl+Q` değişiklik varsa
uyarır. İkinci `Ctrl+Q` kaydetmeden çıkar.

```text
calistir /diskler/usb0p2/bin/duzenle.elf /diskler/usb0p2/notlar/deneme.txt
```

Kabuk ekranında `Shift+PgUp` görüntüyü geçmişe alır,
`Shift+PgDn` canlı görüntüye doğru ilerler. Yazmaya
başlamak canlı istemi geri getirir. Hata satırları
kırmızıdır.

```text
hesap uzun &
isler
sonlandir %3
onplan %3
echo $?
```

Sondaki `&` komutu arka planda başlatır. `isler` iş
numarasını ve durumunu listeler. `onplan` işi ön plana
alır ve çıkış kodunu toplar. Örnekteki `%3` kapının
üçüncü işidir. Kendi oturumunuzda `isler` çıktısındaki
numarayı kullanın.

## Yerel ağ ve HTTP

`ag` alt komutları arayüzleri ve TCP durumunu gösterir.
`indir` bir HTTP yanıtını dosyaya kaydeder. Sabit uzunluklu
ve parça kodlamalı yanıtlar, yönlendirmeler ve zaman aşımı
istemci kapısında sınanır.

```text
ag ayarla 10.0.2.15/24 10.0.2.2
sunucu http /ev
```

İlk komut QEMU slirp örneğinin adresini kullanır. İkinci
komut `/ev` ağacını konuk portu 8080'de sunar. Kapı,
yalnız `127.0.0.1` üzerinde açılan yönlendirilmiş porttan
dizin listesini ve dosyaları alır. Olmayan dosya 404
verir. `Ctrl+C` sunucuyu durdurur.

## Yerel paket deposu

Yerel depo dizini bir `paketler.txt` bildirimi ve bildirimin
işaret ettiği ELF dosyalarını içerir. Her satır paket adını,
sürümünü, ELF adını, bayt uzunluğunu ve SHA-256 özetini taşır.
Paket aracı kurulumdan önce dosyanın boyunu ve özetini doğrular.
Bu oturum, çalışma dizini `/ev` olan bir x86 kabuğunda çalışır.

```text
paket guncelle ./depo
paket liste
paket kur hesapla
hesapla 44-2
paket kaldir hesapla
```

## ARM seri kabuğu

ARM64 seri kabuğunda `/ev` yazılabilir köke işaret eder.
Yönlendirme ve metin araçlarının dosya ve boru tamponu
sınırı 64 KiB'dir. Düzenleyicide `Ctrl+F` ve `Ctrl+R`
ileri ve geri arar, `Ctrl+G` satıra gider, `Ctrl+Z`
geri alır. `Ctrl+S` kaydeder ve `Ctrl+Q` çıkar.
Arka plan betikleri satır sınırlarında seri kabuğa sıra
verir. Saklanan iş çıktısı `onplan` ile okunur.

```text
echo ilk > YON.TXT
echo son >> YON.TXT
cat < YON.TXT | kedi | cat
duzenle GIRDI/ESKI.TXT
```

## Örneklerin doğrulandığı kapılar

| Örnek | Kapı | Kâhin |
|---|---|---|
| Oturum, borular, metin araçları ve betik | `calistir_bm_x86_boru` | [boru_kahin.py](../tests/qemu/boru_kahin.py) |
| Dizin ağacı, Türkçe ad, `find`, `cp -r`, `du`, `df` | `calistir_bm_x86_ramdisk` | [ramdisk_kahin.py](../tests/qemu/ramdisk_kahin.py) |
| Düzenleyiciyi açma, kaydetme ve çıkma | `calistir_bm_x86_duzenle` | [duzenle_kahin.py](../tests/qemu/duzenle_kahin.py) |
| Ekran geçmişi ve hata rengi | `calistir_x86_erken_gop` | [gop_konsol_kahin.py](../tests/qemu/gop_konsol_kahin.py) |
| USB ve PS/2 klavyeyle satır düzenleme ve arama | `calistir_x86_kabuk_gecmisi` | [kabuk21_kahin.py](../tests/qemu/kabuk21_kahin.py) |
| Arka plan, iş durumu, ön plan, sonlandırma ve Slirp adresi | `calistir_bm_x86_cok_surec_arka` | [is_kahin.py](../tests/qemu/is_kahin.py) |
| HTTP istemcisi, sunucu, 404 ve Ctrl+C | `calistir_bm_x86_http` | [ag_http_kahin.py](../tests/qemu/ag_http_kahin.py) |
| Yerel paket deposu, SHA-256 ve kaldırma | `calistir_bm_x86_paket` | [ag_paket_kahin.py](../tests/qemu/ag_paket_kahin.py) |
| ARM seri yönlendirme, düzenleyici ve iş denetimi | `calistir_kem_os_arm_ag` | [arm_kabuk_parite.py](../tests/qemu/arm_kabuk_parite.py) |
