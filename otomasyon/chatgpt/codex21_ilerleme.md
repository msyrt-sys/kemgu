# Dalga 21 ilerleme kaydı

## Bölüm 1 — xHCI olay enjeksiyonu

HP günlüğündeki Stopped kodu, başka yuvanın tamamlaması ve port durum değişimi iki QEMU izinde oynatıldı. Sürücü sonraki TRB’ye ulaştı, ERDP yazıları ve yabancı olay sayacı doğrulandı. D-879/8 atlaması devre dışıyken özgün iz geçti, enjeksiyonlu test 11 ile çıktı. Bölümün x86 UEFI, USB/depo, imaj, iki derleyicili sürücü, köprü ve kapı altyapısı denetimleri geçti. Taban ölçümü dahil süre 30 dakika.

## Bölüm 2 — Sekiz xHCI olay türünü ayırt et

xHCI olay dağıtıcısında 32–39 türleri iki kayıtlı izde sınandı. Tür 37 kod 21 ayrıntılı hata üretti. Aynı olayı tüketip atlayan sabotajda test 37 ile çıktı. Ortak kapılar geçti. Süre 4 dakika.

## Bölüm 3 — Kök port bağlantısını ölçerek bekle

Kök portlar ortak saatle örneklendi. USB2 için 100 ms kesintisiz CCS, USB3 için U0 beklendi. 150 ms’de bağlanan aygıt 250 ms’de hazır oldu. Yoklama beklemesi kaldırılınca geç aygıt bulunamadı. Tarama, kayıtlı xHCI izini korumak için kabuk yürütücüsünde çalışıyor.
build/d21/3/sonra.log:ACILIS_MEDYAN host=472.4 konuk=468.9 esik=650.0 cekisme=3
build/d21/3/sonra.log:ACILIS_MEDYAN host=596.8 konuk=593.2 esik=650.0 cekisme=3
build/d21/3/once.log:ACILIS_MEDYAN host=318.8 konuk=315.4 esik=650.0 cekisme=3
build/d21/3/once.log:ACILIS_MEDYAN host=447.5 konuk=442.0 esik=650.0 cekisme=3 Ortak kapılar geçti. Süre 5 dakika.

## Bölüm 4 — USB uçlarının halkalarını ve HID arayüzlerini ayrı kullan

Aynı aygıttaki altı ucun DCI ve DMA adresleri bağımsız sınandı. BOT/ECM yerleşimi korundu. HID beklemeleri arayüz protokolünü kullanıyor. İki IN halkasını aynı adrese yöneltmek kapıyı kırdı. QEMU’da hub arkasında CCID ve ses aygıtları takılıyken klavyeden önyükleme diski okundu. Ortak kapılar geçti. Süre 8 dakika.
