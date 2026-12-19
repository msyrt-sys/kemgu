# Dalga 66 ilerleme günlüğü

Başlangıç 54121cff, aarch64. Her bölümde önceki bölümün son commit'i
üzerinden `make test_secili TABAN=…` ve `make -f tests/drivers/Makefile.drivers test-dalga66`.

## 1. Ortak ChaCha20-Poly1305

Kütüphane çekirdeği zaten ortaktı. Sözcük dönüşümü, akış, tek kullanımlık
etiket ve AEAD tel biçimi ortak modüle taşındı. RFC 8439 §2.3–2.8,
TLS ve SSH şifre testleri iki derleyicide geçti. Sayaç +1 mutasyonu
ilk vektörü kırdı (çalıştırma rc=1).
Seçici 139 hedef, rc=0 · 23.59

## 2. HKDF ve eşitlik

RFC 5869 A.1–3 ara ve son değerleri, SHA-256 abc, farklı boy,
ilk/orta/son bayt, 8161 bayt reddi ve yapı denetimi geçti.
Fark birikimini silince çalıştırma rc=7, erken dönüş eklenince yapı rc=1.
Vektör testleri artık ağ köprüsünün otomatik listesinde.
Seçici 6 hedef, rc=0 · 00.03

## 3. Donanım rastgeleliği

İki derleyici, her biri için x86 RDSEED, RDRAND, kaynaksız ret ve
ARM cortex-a72 kaynaksız ret, virtio-rng, max RNDR. Seri raporlar
QEMU işlemci seçeneklerine göre sınandı. ARM üzerinde kaynak yokken
sıfır döndürülünce kaynaksız ret sınaması kırıldı.
Seçici 11 hedef, rc=0 · 00.12
