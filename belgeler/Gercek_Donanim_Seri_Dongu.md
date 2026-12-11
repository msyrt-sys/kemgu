# Gerçek donanımda seri konsol ve ağdan açılış

## Kablo ve firmware

Spark'taki USB–RS-232 adaptörünü hedef anakartın COM1 portuna null-modem
kabloyla bağlayın. Üç telli bağlantıda iki yönün verisi çaprazlanır
(DB9 2↔3 ve 3↔2), sinyal toprağı düz bağlanır (5↔5). USB–UART TTL
adaptörü kullanıyorsanız RS-232 düzey dönüştürücüsü gerekir. Anakartın
başlık kablosunu üreticinin pin dizilimine göre seçin.

Hedef firmware'de COM1'i `0x3F8`, IRQ4 olarak etkinleştirin. İsteğe
bağlı firmware seri yönlendirmesi de 115200 baud, 8 veri biti, eşlik
kapalı, 1 dur biti ve akış denetimi kapalı ayarlarıyla çalışır. UEFI
kipini ve kablolu ağ önyükleme desteğini etkinleştirin. İmzalanmamış
KEMGU EFI uygulamasının yüklenebilmesi için Secure Boot'u kapatın.

PXE için hedefle aynı test ağının DHCP ayarında Spark'ın adresini
önyükleme sunucusu ve `BOOTX64.EFI` dosyasını UEFI açılış dosyası
olarak seçin. HTTP Boot için firmware'de doğrudan
`http://SPARK_IPV4:HTTP_PORT/BOOTX64.EFI` adresini kullanın. TFTP/HTTP
aracı DHCP sunucusu kurmaz. İki kip de aynı EFI dosyasını yükler.

## Spark'ta imaj ve sunucu

`IMAJ` değerini `build/` altındaki bir dizin, `DERLEYICI` değerini
`build/kemgu` veya `build/codegen` olarak seçin.

<!-- dalga36-paket: imaj -->
```sh
make -f tests/drivers/Makefile.drivers ag_acilis_imaj \
  "AG_ACILIS_CIKTI=$IMAJ" "AG_ACILIS_DERLEYICI=$DERLEYICI"
```

`SPARK_IPV4`, hedefin bağlı olduğu Spark Ethernet arayüzünün IPv4
adresidir. `TFTP_PORT` değerini PXE için 69, `HTTP_PORT` değerini firmware
URI'siyle aynı port olarak seçin. Sunucuyu test ağına bakan o arayüzde
çalıştırın. Ağda kısıtlı port kullanılıyorsa Spark'ta bu adres ve porta
bağlanma yetkisi olan hesapla başlatın.

<!-- dalga36-paket: sunucu -->
```sh
python3 tools/donanim/ag_acilis_sunucu.py "$IMAJ" \
  --bagla "$SPARK_IPV4" --tftp-port "$TFTP_PORT" --http-port "$HTTP_PORT"
```

## İlk ve ikinci açılış

`HEDEF` değerini adaptörünüzün doğrulanmış cihaz yolu, `SERI_GUNLUGU` değerini `build/` altındaki yeni bir JSONL
dosyası olarak ayarlayın. Örneğin donanımda `HEDEF=/dev/ttyUSB0`
olabilir. QEMU eşinde aynı değişken `pty:/dev/pts/N` olur. Seri
koşucuyu hedefi açmadan önce başlatın. İlk çalıştırmada aygıtın takılı
olduğunu ve başka bir uygulamanın kullanmadığını denetleyin.

<!-- dalga36-paket: seri -->
```sh
python3 tools/donanim/seri_kosucu.py --hedef "$HEDEF" --hiz 115200 \
  --gunluk "$SERI_GUNLUGU" --sure 90 \
  --komut 'donanim rapor' --komut 'ag durum' --komut yeniden \
  --komut 'echo ikinci-acilis'
```

İlk `KEMGU EFI` işaretinden sonra bilgi özeti ve `KABUK_HAZIR` gelmeli.
Seri koşucu raporu, ağ durumunu ve ikinci açılışın `KABUK_HAZIR`
satırını kaydeder. `ikinci-acilis` yankısı ikinci kabuğun çalıştığını
doğrular. `ag durum` satırında DHCP kirasına bakın. Adres henüz
alınmadıysa donanım raporundaki Ethernet sürücüsünü ve bağlantı durumunu
kontrol edin. İsteğe bağlı USB kopyası için yazılabilir bir USB veri
bölümü bağlıyken koşucunun `--komut` girdisi `donanim rapor usb` olabilir.
Bu komut raporu seri porttan verir ve veri bölümünün köküne `donanim.txt`
yazar.

## QEMU eşleri ve geri getirilecek kayıtlar

`calistir_dalga36_donanim_paket` bu sayfadaki üç komutu C ve öz
derleyiciyle çalıştırır. Spark arayüzünün yerini `127.0.0.1`, seri
adaptörün yerini QEMU PTY alır. Kapı HTTP Boot ve TFTP dosya SHA-256'sını,
PCI ve ACPI raporunu, DHCP durumunu, konuk kaynaklı QMP RESET olayını
ve ikinci açılışı karşılaştırır. `calistir_dalga36_ag_acilis` PXE'yi de,
`calistir_dalga36_donanim` USB dosyasını, `calistir_dalga36_guc` S5
kapatmayı sınar. `calistir_dalga36_pty` seri kabuk, dosya, ağ, süreç ve
panik gözlemleri için aynı taşıma katmanını kullanır.

Denemeden sonra seri JSONL dosyasını, varsa `donanim.txt` dosyasını,
kullanılan imajın SHA-256 değerini, seçilen firmware açılış yolunu ve
sunucunun istek günlüğünü birlikte getirin. İlk ve ikinci açılışın
başlangıç zamanlarını ve ekranda kalan son firmware iletisini kaydedin.

## SSH ile Spark'a bağlanma

Spark'ta hesabınızın erişebildiği mevcut `sshd` sunucusunu kullanın.
Sunucu adresini, SSH portunu ve Ed25519 sunucu anahtarı parmak izini
Spark konsolundan doğrulayın. Standart anahtar yolunu kullanan bir
sunucuda parmak izini Spark'ta şu komut gösterir.

```sh
ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub -E sha256
```

KEMGU'da `HOME` yazılabilir, izin denetimli bir ev dizinini göstermeli.
Aşağıdaki komutlar `/ev` örneğini kullanır. `mkdir` adımı dizin yoksa gerekir.

```text
mkdir /ev/.ssh
kip 700 /ev/.ssh
ssh-anahtar uret
cat /ev/.ssh/id_ed25519.pub
```

`ssh-ed25519` ile başlayan açık anahtar satırının tamamını kopyalayın.
Spark'ta kendi hesabınızla aşağıdaki komutları çalıştırın ve satırı
`cat` beklerken yapıştırıp Enter'a, ardından Ctrl+D'ye basın. Mevcut
yetkili anahtarlar dosyada kalır.

```sh
umask 077
mkdir -p "$HOME/.ssh"
chmod 700 "$HOME/.ssh"
cat >> "$HOME/.ssh/authorized_keys"
chmod 600 "$HOME/.ssh/authorized_keys"
```

KEMGU terminal penceresinde yer tutucuları Spark hesabınız ve adresinizle
değiştirin. `2222` örnek porttur. Sunucu 22 kullanıyorsa portu atlayabilirsiniz.

```text
ssh -i /ev/.ssh/id_ed25519 kullanici@spark-adresi:2222
```

İlk bağlantıda ekrandaki `SHA256:` değerini Spark'taki değerle
karşılaştırıp eşleşiyorsa `evet` yazın. Sunucu anahtarı daha sonra
değişirse SSH bağlantıyı reddeder. Yeni parmak izini Spark konsolundan
doğruladıktan sonra eski kaydı `$HOME/.ssh/known_hosts` dosyasında
güncelleyin.

QEMU kapısı `calistir_dalga37_spark`, aynı anahtar kurulumunu iki
derleyiciyle sınar. Geçici OpenSSH sunucusu yalnız konak döngüsünde
dinler. KEMGU'nun ürettiği açık anahtar geçici yetki dosyasına eklenir
ve ilk bağlantının parmak izi ile kimlik doğrulaması denetlenir.
