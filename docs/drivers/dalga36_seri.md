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
