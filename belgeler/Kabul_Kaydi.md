# 1.0 kabul kanıtlarını kaydetme

Yayın sorumlusu olarak depo kökünde çalış. CI, yayın ve donanım
sorumlularından aldığın özgün dosyaları `build/kabul/` altına koy.
Komutlardaki gün ve koşu kimliklerini gerçek değerlerle değiştir.
Önce **`--yaz` olmadan** çalıştır ve önerilen satırları denetle.
Ardından aynı komutları aşağıdaki gibi `--yaz` ile çalıştır.

```sh
python3 -B -X utf8 tools/kabul/ekle.py --ci build/kabul/ci.json --etiket build/kabul/etiket.txt --tarih 2026-12-29 --kosu yayin-01 --yaz
python3 -B -X utf8 tools/kabul/ekle.py --acilis build/kabul/main.log --g6-takim build/kabul/takim.log --tarih 2026-12-29 --kosu main-01 --takim-kosu takim-01 --yaz
python3 -B -X utf8 tools/kabul/ekle.py --pxe build/kabul/pxe.log --usb build/kabul/usb.log --tarih 2026-12-29 --kosu kilavuz-01 --yaz
```

1. **CI ve yayın**. JSON içindeki `runs` anahtarına GitHub Actions
   koşu listesinin yanıtını (`workflow_runs`), `jobs` anahtarına o
   koşunun eksiksiz iş yanıtını (`total_count`, `jobs` ve adımlar)
   koy. İki iş de aynı KEMGU CI koşusundan gelmeli. CI günü
   `updated_at` alanından UTC olarak alınır. Etiket dosyası yayımlanan
   kopyadaki `git show-ref --tags` çıktısıdır. Tarih yayın kontrolünün günüdür.
2. **Otomatik açılış ve G6 takımı**. Her main birleşmesi için ilk
   ebeveyn sırasıyla ayrı G157 seri günlüğü kullan. İmaj kimliği,
   EFI girişi, devir ve kabuk işaretleri gerekli. Takımın hata ve
   atlama satırlarını koru. Son satır `HH:MM ağaç commit rc=0 süre=Ndk (G6)`
   biçiminde olmalı. İki ölçüm farklı günlerdeyse ayrı ekle. Yalnız
   açılış için `--g6-takim` ve `--takim-kosu` seçeneklerini çıkar.
   H1.6 ayrıca aynı commit için [tam takım kaydını](../tools/kabul/README.md)
   gerektirir.
3. **Kılavuz**. Fiziksel G6'da kılavuzu izleyen operatörün aynı imajla
   yaptığı iki açılışı birlikte aktar. PXE günlüğünde ağ imza işareti
   bulunmalı. USB yöntemini operatör doğrular. İki günlük de
   `KABUK_HAZIR` içermeli ve satır sonuyla bitmeli.

Ham dosyaları koşu kimliğiyle arşivle. Araç ağdan doğrulama yapmaz.
Kabul durumunu `python3 -B -X utf8 tools/kabul/durum.py --takim build/kabul/kapilar.txt`
ile oku. Eksik birleşmelerin tam kimlikleri terminalde ve JSON'da görünür.
Ardışık birleşme eşiğini kullanıcı belirler.
