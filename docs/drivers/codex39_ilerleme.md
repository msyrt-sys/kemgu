# Dalga 39 ilerlemesi

## 1 — AES-128/256-GCM

- AES-XTS ile ortak AES çekirdeği kullanıldı. AES-256 anahtar açılımı ve 14 tur desteği eklendi. GHASH, anahtara bağlı tablo erişimi olmadan 128 maskeli adımda çalışır.
- Kapı `make -f tests/drivers/Makefile.drivers dalga39-gcm` iki derleyicide yeşil. Dört GCMVS ve beş konak AESGCM vektörü, 96 bit dışındaki IV'ler, sayaç taşıması, bozuk etiket, IV, AAD ve şifreli veri, hatalı boyutlar sınandı.
- Mevcut XTS ve SSH şifreleme kapıları iki derleyicide yeşil.
- Mutasyon, etiket farkına göre reddi erişilemez yaptı. Her iki denetleyici kodu kabul etti, çalışma kapısı ilk vektörde çıkış 1 verdi. Kaynak geri alındıktan sonra dokuz vektör yeşil.
