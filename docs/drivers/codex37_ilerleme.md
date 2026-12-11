# Dalga 37 — SSH istemcisi

## 0. RFC 8439 ve RFC 5869

- ChaCha20 akışı, beş uzuvlu Poly1305 ve AEAD, kısmi blok ve boş girdi dahil RFC biçimlerini işler. Doğrulama bütün etiket sözcüklerini karşılaştırır ve çıktı tamponuna ancak doğrulama başarılı olursa yazar.
- Eski HKDF çağrıları var olan SHA-256 çekirdeğine yönelir. Dosya şifreleme örneği türetilen anahtarı kullanır.
- C ve öz x86 QEMU konuklarının her birinde 43 kripto vektörü, 33 SHA-512/HKDF vektörü ve Python `cryptography` ile bağımsız karşılaştırılan 1.000 tohumlu AEAD girdisi geçti. Pozitif çözme ve bozulan son etiket baytında çıktı tamponunun korunması ölçüldü.
- 26 bitlik taşımanın ilk uzva katılmasındaki 5 katsayısı, iki derleyici için ayrı konuk kopyalarında 4 yapıldı. Üç Poly1305 vektörü iki koşumda da farklı çıktı verdi. `calistir_stdlib_check` ve `calistir_kripto_kosum` geçti.

## 1. Aktarım çerçevesi

- SSH sürüm satırı, 35.000 bayt paket tavanı, bilinmeyen ileti türü reddi, 32 bit sıra numarası devri ve istemci öncelikli KEXINIT anlaşması eklendi.
- C ve öz birim kapıları sürüm, algoritma, kısa paket, fazla uzun paket ve yanlış ileti türü şekillerini geçti. Bilinmeyen ileti türü denetimi kaldırıldığında iki test ikilisi de 16 koduyla düştü.

## 2. X25519, Ed25519 ve NEWKEYS

- C ve öz x86 QEMU konukları yerel Paramiko 2.12 ile NEWKEYS alışverişini tamamladı. Paramiko'nun desteklediği Curve25519 takma adı kullanıldı. Gerçek host anahtarının imzasında bir bit çevrilince iki konuk da bağlantıyı reddetti.
- RFC 4253 A–F anahtarları ve ikinci özet bloğu, iki derleyicide Python SHA-256 hesabıyla eşleşti. Dalga 36 OpenSSH regresyonu, Bölüm 1 çerçevesiyle C ve öz konuklarında geçti.
