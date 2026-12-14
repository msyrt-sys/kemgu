# Dalga 45 ilerleme kaydı

Konağın adı `spark-3be1`. x86_64 konuklar ARM64 Spark üzerinde QEMU TCG ve OVMF ile çalışıyor. Test imajları `build/` altında.

## 1 — Türkçe Q ve Türkçe F

- PS/2 ve USB HID aynı set 1 düzen ve ölü tuş çözümleyicisini kullanıyor. Türkçe F fiziksel eşleşmeleri konağın XKB `tr(f)` tanımından alındı. Üç ölü tuş Unicode NFC’de tek karakterli karşılığı olan birleşimleri kullanıyor. Backspace/Esc bekleyen aksanı iptal ediyor.
- Ayarlar ve Ctrl+Alt+Boşluk, kurulu masaüstünde Türkçe Q → US → Türkçe F sırasıyla düzeni değiştiriyor ve kaydediyor. Görev çubuğu aktif düzeni gösteriyor. [QEMU ekranı](dalga45_ekranlar/01_turkce_f.png)
- C ve öz derleyicide PS/2 ve USB ile QMP dizileri AltGr karakterlerini, Türkçe Caps Lock çiftlerini, üç aksanı ve iptali doğruladı. Kurulu masaüstü kapısı iki derleyicide ayar, kısayol, piksel, FAT ve yeniden açılışı ölçtü. İki derleyicide birim kapıları da geçti.
- F düzeninde Caps davranışı kaldırılınca iki derlenen birim kapısı 6 ile döndü. Kısayola fazladan Shift şartı eklenince iki derleyicide ELF üretildi ve QMP piksel kapısı TR-F göstergesini bulamadı. Mutasyonlar `build/` altındaki kopyalarda uygulandı.
- Ham günlükler `build/dalga45/01-*.log`. Lint, önceki envanterin Dalga 45 görev dosyası için başlangıç commit’ine bağlı içerik denetimi eklendikten sonra geçti.
