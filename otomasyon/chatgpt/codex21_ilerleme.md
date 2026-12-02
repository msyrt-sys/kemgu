# Dalga 21 ilerleme kaydı

## Bölüm 1 — xHCI olay enjeksiyonu

HP günlüğündeki Stopped kodu, başka yuvanın tamamlaması ve port durum değişimi iki QEMU izinde oynatıldı. Sürücü sonraki TRB’ye ulaştı, ERDP yazıları ve yabancı olay sayacı doğrulandı. D-879/8 atlaması devre dışıyken özgün iz geçti, enjeksiyonlu test 11 ile çıktı. Bölümün x86 UEFI, USB/depo, imaj, iki derleyicili sürücü, köprü ve kapı altyapısı denetimleri geçti. Taban ölçümü dahil süre 30 dakika.

## Bölüm 2 — Sekiz xHCI olay türünü ayırt et

xHCI olay dağıtıcısında 32–39 türleri iki kayıtlı izde sınandı. Tür 37 kod 21 ayrıntılı hata üretti. Aynı olayı tüketip atlayan sabotajda test 37 ile çıktı. Ortak kapılar geçti. Süre 4 dakika.
