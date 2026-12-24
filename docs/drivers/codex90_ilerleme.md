# KEMGU dalga 90 · H2, H3, H8

Başlangıç 25.12.2026 00.03 TRT. Taban `origin/entegre/84-86` (ab38054f). Paralel koşum ekine göre tam takım entegrasyonda. Seçici `-j10` kullanıyor ve eşleşmeyen yolda tam takıma dönüyor. Bu nedenle seçimi çalıştırmadan inceledim ve yerel kapıları doğrudan çağırdım. Üretilen dosyalar yalnız kapanışta yazılır.

## A · Envanter ve sözleşme, 00.09

419 bildirim için imza, anlam, hata, süre ve test bağı. 13 ek program geçti (TCP tek bayt gidiş dönüşü dahil). `bit_ikinin_ussu(9)` çağrısını sabitle değiştirince “Testsiz stdlib/bit.kem bit_ikinin_ussu” hatası alındı. Geri yüklemede 419/419. `make -j2 calistir_stdlib_check calistir_stdlib_ithal` geçti, 29/29 ithal, 0 muaf. Seçici sonucu `test_tumu`, çalıştırılmadı.
