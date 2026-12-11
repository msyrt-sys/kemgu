# x86 UEFI seri konsolu

Açılış iletileri ve kabuk varsayılan olarak COM1 (0x3F8), 115200 baud,
8 veri biti, eşlik biti kapalı ve 1 dur biti kullanır. EFI köprüsü ilk
işareti varsayılan porta, ayarlar okunduktan sonraki işaretleri seçilen
porta yazar. Seri denetleyici karalama yazmacı sınamasına cevap vermezse
çıktı beklemeden açılış sürer.

Hızı ve portu seçmek için ESP'de `/KEMGU/AYAR.TXT` dosyasına onluk değer
yazılır. Aşağıdaki örnek COM2 (0x2F8) ve 57600 baud seçer.

```ini
seri_port=760
seri_hiz=57600
```

Port olarak 1016, 760, 1000 ve 744 kabul edilir. Hız, 115200'ü kalansız
bölen ve 50 ile 115200 arasında kalan bir değerdir. Geçersiz değerler
yok sayılır. Seri kabuk `KABUK_HAZIR` ile girdi beklediğini bildirir.
Satır sonu olarak CR, LF veya CRLF, düzenleme için oklar, Home, End,
Backspace ve Delete kullanılır. Ctrl+C yazılmakta olan komutu iptal eder.

```text
echo Ağaç
```

`make -f tests/drivers/Makefile.drivers calistir_dalga36_seri` komutu
varsayılan COM1'i, GOP'suz COM2'yi, geçersiz ayarları ve COM'suz açılışı
OVMF üzerinde ölçer.

QEMU, `-chardev pty,id=seri -serial chardev:seri` ile bir `/dev/pts/N`
yolu bildirir. O yolu kullanarak açılışı bekleyip iki komut gönderin.

```sh
python3 tools/donanim/seri_kosucu.py --hedef pty:/dev/pts/N \
  --gunluk build/seri.jsonl --komut 'echo Ağaç İş' --komut 'cat /merhaba.txt'
```

JSONL günlüğü her okuma ve yazma parçasını UTC zaman damgası ve
base64 kodlu özgün baytlarla saklar. `--hiz` ESP ayarıyla eşleşir.
`--isaret` ile bekleme işareti, `--sure` ile süre sınırı seçilir.
`make -f tests/drivers/Makefile.drivers calistir_dalga36_pty` komutu
kabuk, dosya, DHCP, süreç ve panik gözlemlerini bu taşıma üzerinden sınar.

`--komut yeniden` gönderildiğinde koşucu yeni EFI ayar işaretini ve
ikinci `KABUK_HAZIR` satırını bekler. `kapat` komutu diskleri eşitler ve
ACPI S5 kapanışını ister. `calistir_dalga36_guc` kapısı QMP üzerinden
yeniden başlatma ve kapanış olaylarını aynı PTY oturumunda doğrular.

## Seri dosya aktarımı

Konak koşucusuna konukta okuma izni olan mutlak bir dosya yolu ve konak
hedefi verin. Örnekte rapor AHCI veri bölümüne önceden kaydedilmiştir.

```sh
python3 tools/donanim/seri_kosucu.py --hedef pty:/dev/pts/N \
  --gunluk build/seri.jsonl --al /diskler/sata0p2/donanim.txt \
  --cikti build/donanim.txt
```

Koşucu `seri dosya` komutunu gönderir. `SERIDOSYA` ilk satırdaki sürümü,
bayıt sayısını ve CRC32'yi taşır. `SERIVERI` satırları 96 bayta kadar
numaralı Base64 parçalarıdır. `SERISON` parça sayısını verir. Koşucu
parçaları ve toplamı doğrular, sonra konak dosyasını tek adımda yerleştirir.
Dosya üst sınırı 64 KiB'dir. `calistir_dalga36_seri_dosya` iki QEMU
konuğuyla ikili dosya, boş dosya ve donanım raporunu ölçer.
