# Dalga 36 ilerleme kaydı

Dal `codex/dalga36`, başlangıç `545216b9`. Ağ testleri QEMU user ağı ve
loopback ile sınırlı. Kök Makefile için mevcut sürücü alt makefile'ı kullanılır.

## 1. UEFI seri konsolu

- EFI giriş, ayar, devir ve devir sonrası işaretleri 16550'ye yazılır.
  `/KEMGU/AYAR.TXT` port ve hız ayarını alır. GOP yoksa çekirdek seri
  kabuğa devam eder. Yok UART, karalama yazmacında elenir.
- Konsol UTF-8, ANSI satır düzenleme ve Ctrl+C ile boşta komut iptalini
  destekler. Panik yolu günlüğün son tam satırlarını seri porta döker.
- C ve öz derleyiciyle OVMF COM1, GOP'suz COM2, geçersiz ESP ayarı,
  COM yokken QMP bellek gözlemi geçti. Her seri açılış ve etkileşim
  3,23–3,73 sn sürdü. `seri_tus_test.kem` iki derleyicide geçti.
- Sabotajda sol ok sağ oka yönlendirildi. C ve öz derlemede çalışma
  kodu 2, kaynak geri alındıktan sonra kapı yeşil.
- Kayıtlar `build/dalga36/{c,self}-*.log` ve
  `build/dalga36/seri-sabotaj-iki.log`.
