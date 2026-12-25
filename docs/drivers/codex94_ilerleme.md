# Dalga 94 · H2 ve H8

Taban `origin/entegre/86-90` (`66ae80ac`). Görev metni `6a15323e`.
Makine aarch64 Linux. Başlangıç 25.12.2026 04.05 TSİ.

## A · Programlar

On iki giriş dosyası ve konu modülleri derlendi. Ortak modül, argüman,
dosya ve uzun ömürlü çerçeve kiplerini sağlıyor. Satır sayısı için
her girişin kendi ve ortak KEMGU modüllerini birer kez sayıyorum.
Standart kitaplığı saymıyorum. Satranç açılışı perft(3) 8902.
HTTP bağlantısını Python kabul ediyor. Başlık, dosya okuma, yanıt ve
TCP istemcisi KEMGU. Sürücü, QEMU imajı ve derleyici değişikliği yok.

04.25 · A kapısı 12/12 yerel derleme ve örnek koşumu geçti.
`make -j2 test_secili TABAN=origin/entegre/86-90` beş kapı seçti,
üretilenler henüz kitap kapısına bağlanmamış 26 dosyayı bildirdi (rc 2).
Seçicinin içte sabit -j10 kullandığı yerde yerel MAKE sarmalayıcısı -j2
uyguluyor ve üç yasak takım adını reddediyor. Harita yenilemesi sonda.
