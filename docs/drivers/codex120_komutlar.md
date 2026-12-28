# Kullanıcı kılavuzundaki komutlar

Tablo x86_64 [kılavuzundaki](../../belgeler/KEMGU_OS_Kullanici_Kilavuzu.md) oturumları, yedi adımdaki kabuk girdilerini, dosya hatalarından üretilen komutları ve satır içindeki komut örneklerini birer kez listeler. Aynı komut birden çok sonuçla denenebilir. Örneğin silmeden önce ve sonra dosya okuma ayrı beklentilere sahiptir. Sağ sütun komutu gönderen kapıyı veya kapsam eksiğini gösterir. Bu dalgada hangi kapıların yeniden koşulduğu [ilerleme kaydında](codex120_ilerleme.md).

- `tools/kapi/kilavuz.py` oturum ve hata girdilerini çıkarır. `tests/qemu/kilavuz_oturum.py` konuk çıktısını karşılaştırır. En sondaki 178 satırlık komut başvurusunda yardım metni denetlenir. Kullanım kalıplarının bütün seçenekleri çalıştırılmaz.
- `tests/qemu/yedi_gorev.py` açılış işaretini, pencere tuşlarını, düzenleyiciye girilen kaynak satırını, çıkış kodunu ve kapatma sonrası FAT içeriğini de denetler. İlk oturumun konak komutu `make -j1 -f Makefile -f tests/drivers/mk/97-belge.mk yedi97`. Küçük imajı oluşturan `make kurulum_imajlari` ve otomatik açılış deneyi `make calistir_kurulum_qemu` aynı imaj oluşturucusunu kullanır.
- `oldur` örneğindeki PID, kabuk kapısında hesap işine ait. Gerçek oturumda kendi sunucunun PID'sini kullan. Notlar kapısı ELF yolunu ve bir etiket kullanır. MAVLink örneklerinde biçim denetimi cihazla iletişim kanıtı vermez.

| Girdi | Kapı veya sınır |
|---|---|
| `ag adres` | dalga41-ayarlar |
| `ag ayarla 192.0.2.2/24 192.0.2.1` | calistir_kilavuz, yedi97 |
| `ag baglantilar` | calistir_bm_x86_ag_arac |
| `ag dhcp` | calistir_pxe107 |
| `ag durum` | calistir_bm_x86_ag_udp |
| `ag sayac` | calistir_bm_x86_ag_parca |
| `baslat` | Başvuru · argüman gerekir |
| `baslat duzenle /ev/veri/ilk.kem` | yedi97 |
| `baslat masaustu oturum` | calistir_betik105 |
| `baslat masaustu terminal 2` | yedi97 |
| `calistir /ev/ayarlar/http.ks` | calistir_pxe107 |
| `calistir /ev/bin/a.ks iki` | calistir_betik105 |
| `calistir /ev/veri/ilk.elf` | yedi97 |
| `calistir iki.ks &` | calistir_betik105 |
| `cat` | calistir_kilavuz |
| `cat /ram/not.txt` | calistir_kilavuz |
| `cat /ram/yedek.txt` | calistir_kilavuz |
| `cat /ram/yok` | calistir_kilavuz |
| `cat ilk.kem` | yedi97 |
| `cat not.txt` | yedi97 |
| `cat sayfa.txt` | yedi97 |
| `cd` | Başvuru · eksik yol deneyi /ram/yok ile |
| `cd /ev/bin` | calistir_betik105 |
| `cd /ev/veri` | yedi97 |
| `cd /ram/yok` | calistir_kilavuz |
| `cp` | calistir_kilavuz |
| `cp /ram/yok` | calistir_kilavuz |
| `cp /ram/yok /ram/hedef` | calistir_kilavuz |
| `daha` | Başvuru · argüman gerekir |
| `diskler` | calistir_pxe107 |
| `du` | Başvuru · eksik yol deneyi /ram/yok ile |
| `du /ram/yok` | calistir_kilavuz |
| `echo` | Başvuru · echo merhaba sınanır |
| `echo Ağaç İş` | calistir_kilavuz |
| `echo merhaba` | calistir_kilavuz |
| `echo son > not.txt` | yedi97 |
| `ekran ozet` | calistir_pxe107 |
| `giris` | Başvuru · argüman gerekir |
| `guncelle --denetle https://dalga39.test/kararli` | dalga41-kanal |
| `indir` | Başvuru · argüman gerekir |
| `indir --devam` | Eksik örnek · adres ve hedefle uzun biçim sınanır |
| `indir --devam https://dalga39.test/aralik aralik.txt` | dalga39-https-qemu |
| `indir http://192.0.2.1:8016/veri.bin sayfa.txt` | yedi97 |
| `kapat` | yedi97 |
| `kemgu derle ilk.kem` | yedi97 |
| `kilavuz ara --kok pencerelerden` | calistir_bm_x86_belge15 |
| `kilavuz ara pencere` | calistir_bm_x86_belge15 |
| `kilavuz konu yerel-ag-ve-http` | calistir_bm_x86_belge15 |
| `kilavuz konular` | calistir_bm_x86_belge15 |
| `kopyala` | calistir_kilavuz |
| `kopyala /ram/not.txt /ram/yedek.txt` | calistir_kilavuz |
| `kopyala /ram/yok` | calistir_kilavuz |
| `kopyala /ram/yok /ram/hedef` | calistir_kilavuz |
| `log kaydet /ev/veri/log.txt` | yedi97 |
| `ls` | Başvuru · eksik yol deneyi /ram/yok ile |
| `ls /ev/bin` | calistir_pxe107 |
| `ls /ram/yok` | calistir_kilavuz |
| `masaustu ac` | calistir_kurulum_qemu |
| `masaustu kapat` | calistir_hata109 |
| `mavlink izle` | dalga69-belge · dalga69-qemu ek seçenekle sınar |
| `mavlink komut 512 30` | dalga69-qemu · yerel seri benzetici |
| `mavlink komut param` | Yalnız biçim · dalga69-belge |
| `mavlink kopru 1 2 --kip psk` | Yalnız biçim · dalga69-belge |
| `merhaba` | calistir_bm_x86_kabuk14 |
| `mkdir` | calistir_kilavuz |
| `mv` | calistir_kilavuz |
| `mv /ram/yok` | calistir_kilavuz |
| `mv /ram/yok /ram/hedef` | calistir_kilavuz |
| `notlar listele --markdown` | Farklı girdi · dalga45-notlar-markdown |
| `oldur -SONLANDIR 2` | calistir_kabuk102 |
| `pwd` | calistir_bm_x86_boru |
| `rmdir` | calistir_kilavuz |
| `rmdir /ram/yok` | calistir_kilavuz |
| `seri crlf` | dalga65-seri |
| `seri lf` | dalga65-seri |
| `sil` | calistir_kilavuz |
| `sil /ram/not.txt` | calistir_kilavuz |
| `sil /ram/yok` | calistir_kilavuz |
| `sunucu http /ram &` | calistir_pxe107 |
| `tasi` | calistir_kilavuz |
| `tasi /ram/yok` | calistir_kilavuz |
| `tasi /ram/yok /ram/hedef` | calistir_kilavuz |
| `wc` | Başvuru · calistir_kurulum_qemu eksik program yanıtını sınar |
| `yardim` | calistir_kurulum_qemu |
| `yardim bilinmeyen` | calistir_kilavuz |
| `yardim pwd` | calistir_kilavuz |
| `yaz` | calistir_kilavuz |
| `yaz /ram/h107.txt kemgu107` | calistir_pxe107 |
| `yaz /ram/not.txt ilk` | calistir_kilavuz |
| `yaz /ram/yok` | calistir_kilavuz |
| `yaz not.txt ilk` | yedi97 |
| `yaz not.txt son` | yedi97 |
