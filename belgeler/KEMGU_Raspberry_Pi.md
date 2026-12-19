# KEMGU Raspberry Pi seri konsolu

GPIO14 TX, GPIO15 RX ve ortak GND üzerinden 3,3 V TTL bağlantısı kullanın.
Terminali 115200 8N1, akış denetimi kapalı ayarlayın. `pi> ` isteminde
`yardim` komutları listeler. `donanim rapor` kart ailesini, çevrimiçi
çekirdek sayısını ve her RAM bölgesinin başlangıcını ve bayt sayısını
ondalık olarak verir. Enter satırı çalıştırır. BS ve DEL son karakteri
siler. 127 karakteri aşan satır işlenmez.

## SD dosya komutları

`oku /diskler/sd0p1/merhaba.txt` ilk MBR bölümünün FAT32 kökünden okur.
Kısa adlar (8.3, ASCII harf, rakam ve alt çizgi) ve 1–65536 bayt desteklenir.
Gerçek kart salt okunur açılır. Yalnız QEMU test ağacında
`yaz /diskler/sd0p1/merhaba.txt metin` mevcut, yazılabilir, tek sektörlük bir
dosyanın içeriğini aynı uzunlukta bir satırla değiştirir. Yeni dosya oluşturmaz.
