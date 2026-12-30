# Dalga 227 ilerleme

Taban c80b60498 (h0/k119-onar e8e6b8111 üstündeki görev). İnsansız yerel koşum, 30 Aralık 2026 TSİ.

1. 10.59 · ARM64 ve x86_64 TCG'de 11'er sayaç penceresi, Linux CPU 15, OpenSSL armcap=0. İlk AES 1392/1886 komut/bayt. x86_64 VirtIO 16 MiB al/yaz TCP 4,55/7,70, SSH 2287/2210. KEX sonrasından itibaren iki bağımsız yön, her pakette HMAC ve tüm veri karşılaştırıldı. Seçici test_tumu önerdiği için paralel koşum eki gereği çağrılmadı.

2. 11.02 · AES-128/256 için dört blok, 64 bit dilim ve bağa ait genişletilmiş çizelge. İki mimaride 22 pencere, dokuz GCM vektörü, SSH/TLS/XTS testleri geçti. Bozmalar kutu/satır/sütun/üst yarı 16, AES-256 turu 32, taşıma/artış/kalan 41. İlk üst yarı bozması sessizdi, ilk anahtar girdideki sütunları eşitliyordu. Yeni anahtarda her şerit farklı. SSH yaz/al ARM64 317/444, x86_64 369/484. Tekli başlık dört şerit hazırladığı için ikinci tur adayı. Seçim test_tumu, çalıştırılmadı.

3. 11.05 · TLS 1.3 için 96 bit nonce ve beş bayt başlığa özgü GCM. Yön başına tek AES ve H, geniş GHASH. İki mimaride TLS yaz/al 254/213 ve 297/259 komut/bayt. Bağımsız AESGCM ile 12 boy ve her birinde olumsuz biçimler. Delik/indir/boy/inc32/etiket 51, silme 52. Poly1305 mevcut 44/44/42 bit geniş çarpım, ayrıca değiştirilmedi. Seçim test_tumu, çalıştırılmadı.

4. 11.09 · x86_64 TCP gönderimi 7,7022 → 7,4243. Alımda %3 altındaki değişikliği geri aldım. Beş mevcut TCP testi ve yeni tam MSS, pencere, boşluk ve tel testi geçti. Port/bayrak/damga 60, SYN 61, yerel ve eş ölçeği 62/63, zaman 64, ikinci 66, delik 69. Kopya test/ornekler/kem_os_x86_kabuk.kem içinde kaldı, bu dosya kapsam dışı. ARM zamanlayıcı ayarı da runtime içinde. Seçici henüz tam takıma düşüyor.

5. 11.10 · İlk tur uçtan uca ölçüm geçti. Her yönde 16.777.216 bayt ve aynı özet. SSH taşıması 2287,012/2210,045 → 479,546/402,129. TCP 4,5493/7,7022 → 4,5399/7,4243. Ağ QEMU VirtIO ile sınırlandırılmış yerel sunucu. Seçici test_tumu nedeniyle çağrılmadı.

6. 11.11 · calistir_ag227 yeşil. Hazır çekirdekle kapı gövdesi 7,14 sn. 11 ARM penceresi, 22 sayaç bozması, 23 ayrı derlenen kaynak bozması. x86_64 denetimi aynı betikte --pc ile ayrıca koşuluyor. Seçim test_tumu, çalıştırılmadı.

Ek tur 2 · 11.12 · İlk turun en pahalı üç yolu genel GCM, CTR başlık ve SSH alımı. AES anahtar açılımı ve turlar bütünüyle sabitsüre sözcüklerinde. Tek blokta kısa hazırlık, paket kesitlerinde toplu ekleme. ARM64 498/419/319, x86_64 686/565/376. Genel GCM'de x86_64 farkı kazanç sayılmadı. İki mimari ve tüm vektör/bozma takımı geçti.

Ek tur 3 · 11.14 · Genel GCM için iki aşamalı AES satır kaydırma denemesi geriledi ve çıkarıldı. Kalıcı dört sözcüklü sayaç, sözcükle XOR ve TLS tek çıktı tamponu. İki mimaride 22 pencere ve 44 sayaç bozması, 23 kaynak bozması, vektörler yeşil. 16 MiB SSH al/yaz 361,034/375,766. Linux karşılaştırması CPU 15 üzerinde tamamlandı.

11.20 · Son ölçüm programının beş bağımsız yanıtı için birer bitlik bozma ekledim. Blok 9, CTR 18, GCM 12, Poly1305 13 ve ChaCha20-Poly1305 15 kodlarıyla durdu. `tests/ag227/kapi.py --pc build/onbellek197_pc` iki mimaride 13,45 saniyede geçti. Toplam 22 pencere, 44 sayaç bozması ve 28 ayrı derlenen bozma. Genel AES-GCM'nin dokuz vektörü ile yanlış etiket ve boyut denetimleri de geçti.
