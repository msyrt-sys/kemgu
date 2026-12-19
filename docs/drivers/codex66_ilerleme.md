# Dalga 66 ilerleme günlüğü

Başlangıç 54121cff, aarch64. Her bölümde önceki bölümün son commit'i
üzerinden `make test_secili TABAN=…` ve `make -f tests/drivers/Makefile.drivers test-dalga66`.

## 1. Ortak ChaCha20-Poly1305

Kütüphane çekirdeği zaten ortaktı. Sözcük dönüşümü, akış, tek kullanımlık
etiket ve AEAD tel biçimi ortak modüle taşındı. RFC 8439 §2.3–2.8,
TLS ve SSH şifre testleri iki derleyicide geçti. Sayaç +1 mutasyonu
ilk vektörü kırdı (çalıştırma rc=1).
Seçici 139 hedef, rc=0 · 23.59
