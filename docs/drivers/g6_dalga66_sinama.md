# G6 ve Spark için Gizli Hat deneyi

Bu, Claude'un ayrı donanım denemesi için bir plandır. Dalga 66
otomatik sınaması yalnız iki yerel QEMU konuğuyla çalışır.

## Hazırlık

- G6'yı A, Spark üzerindeki ARM64 konuğunu B seçin. Deney ağında
  Spark'ın ayrılmış adresini ve G6'nın 10.57.0.x adresini doğrulayın.
  Aşağıda örnek olarak Spark 10.57.0.1, G6 10.57.0.6 kullanılıyor.
  Adres çakışması varsa durun. Yalnız yalıtılmış test ağını kullanın.
- Deneme için yeni 4 MiB çift üretin. A'nın yazılabilir USB veri
  bölümüne yalnız `/gizli/A.kgd`, B'nin yazılabilir FAT32 köküne yalnız
  `/gizli/B.kgd` koyun. PSK denemesi için aynı 48 baytlık geçici
  `/gizli/hat.psk` dosyasını iki imaja da ekleyin. Kimlik ilk 16 bayttır.
  Gerçek sır kullanmayın. A'nın `/veri/ornek.bin` dosyası 1.048.576
  bayt olsun. B'de aynı boyda farklı içerikli `/gizli/alindi.bin` ayırın.
- Spark'ın ARM QEMU komutundaki ağ seçeneklerini aşağıdakilerle
  değiştirin. `hostfwd=udp::6600-:6600` biçiminde adresi boş bırakmak
  tüm arayüzleri açar. Örnekte yalnız deney adresi kullanılıyor.
  Kaynak sınırlandırmasıyla yalnız G6'dan UDP 6600 kabul edin.

```text
-netdev user,id=n,hostfwd=udp:10.57.0.1:6600-:6600
-device virtio-net-device,netdev=n
-device virtio-rng-device
```

## Bir tur

B üzerinde çalıştırın. Dinleyicinin otuz saniye içinde ilk paketi
alabilmesi için önce A'yı hazırlayın.

```text
ag ayarla 10.0.2.15/24 10.0.2.2
gizli rastgele rapor
gizli sec otp b
gizli dinle 6600
```

A üzerinde çalıştırın. G6'daki yazılabilir test bölümünün gerçekten
usb0p2 olduğunu önceden doğrulayın. Ağ arabirimi sürücüsü çalışmıyorsa
bu adımda durun.

```text
bagla --yazilabilir usb0p2
ag ayarla 10.57.0.6/24 10.57.0.1
gizli rastgele rapor
gizli sec otp a
gizli gonder 10.57.0.1 6600 Merhaba
gizli durum
```

A'da `GIZLI gonderildi 7`, B'de `GIZLI alindi 7` beklenir. B'de
`gizli durum` ile iki ucu karşılaştırın. İkisinde de
`GIZLI sira ret neden 2 0 0` ve `GIZLI kalan AB BA 2097076 2097152`
görülmelidir. B'de tekrar `gizli dinle 6600`, ardından A'da
`gizli dosya 10.57.0.1 6600 /diskler/usb0p2/veri/ornek.bin` çalıştırın.

| Denetim | Beklenen satır |
|---|---|
| B dinleme | GIZLI dinliyor 6600 |
| A dosya | GIZLI gonderildi 1048576 |
| B dosya | GIZLI alindi 1048576 |
| İki uç | GIZLI sira ret neden 1025 0 0 |
| İki uç | GIZLI kalan AB BA 1015695 2097152 |

Konuğu kapatıp imajdan mesajı ve dosyayı okuyun. Gönderilen
baytlarla birebir karşılaştırın. Akış yanıtı diske yazmayı kanıtlamaz.

## PSK turu

A'da `gizli sec psk a`, B'de `gizli sec psk b` kullanın. İki tarafta
da kaynak raporunda güçlü kaynak görülmelidir. İletiyi `Selam` yapın
ve farklı bir 1 MiB dosyayla tekrarlayın. Beklenen ileti boyu 5,
dosya sayaçları yukarıdaki gibi, OTP imleçleri değişmez. Kullanıcı ağı
yönlendirmesi gelen G6 istekleri içindir. Ters yönde yeni bağlantı
açılması bu denemeye dahil değildir.

Zaman aşımı, yazma hatası veya imleç ayrışmasında durun. OTP imajını
geri yüklemeyin. Yeni çift hazırlayın. Deney bitince yönlendirmeyi
kaldırın ve geçici anahtarları kullanımdan çıkarın.
