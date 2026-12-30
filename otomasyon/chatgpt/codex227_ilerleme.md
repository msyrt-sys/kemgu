# Dalga 227 ilerleme

Taban c80b60498 (h0/k119-onar e8e6b8111 üstündeki görev). İnsansız yerel koşum, 30 Aralık 2026 TSİ.

1. 10.59 · ARM64 ve x86_64 TCG'de 11'er sayaç penceresi, Linux CPU 15, OpenSSL armcap=0. İlk AES 1392/1886 komut/bayt. x86_64 VirtIO 16 MiB al/yaz TCP 4,55/7,70, SSH 2287/2210. KEX sonrasından itibaren iki bağımsız yön, her pakette HMAC ve tüm veri karşılaştırıldı. Seçici test_tumu önerdiği için paralel koşum eki gereği çağrılmadı.

2. 11.03 · AES-128/256 için dört blok, 64 bit dilim ve bağa ait genişletilmiş çizelge. İki mimaride 22 pencere, dokuz GCM vektörü, SSH/TLS/XTS testleri geçti. Bozmalar kutu/satır/sütun/üst yarı 16, AES-256 turu 32, taşıma/artış/kalan 41. İlk üst yarı bozması sessizdi, ilk anahtar girdideki sütunları eşitliyordu. Yeni anahtarda her şerit farklı. SSH yaz/al ARM64 317/444, x86_64 369/484. Tekli başlık dört şerit hazırladığı için ikinci tur adayı. Seçim test_tumu, çalıştırılmadı.
