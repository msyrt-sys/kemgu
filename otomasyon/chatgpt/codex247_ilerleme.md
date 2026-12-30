# Dalga 247 · yerel çalışma

Taban 3bddef794 (h0/k119-onar 3043b446a üzerinde görev kaydı).
Tüm koşumlar sinirli.sh altında, make -j1, aynı anda tek QEMU. Paralel
koşum ekine göre seçicinin tam veya ortak geniş kapsamlı önerilerini
çalıştırmadan yalnız kendi kapılarımı ve kapanış listesini çalıştırıyorum.
Seçim önizlemesi `python3 -B tools/kapi/kapi_secici.py --taban 3bddef794`.

- [x] 1 · 17.41–17.49. Taban calistir_aygit238 13,10 sn, 100.000 istek,
  24 pencere ve 168 bozma. Dört aygıtta beşer QEMU açılışı, 40 satır.
  Her satırda dört evre, toplam, yazmaç, zil ve süre bozmaları kırmızı
  (320). İlk denemede USB metin çapasının iki eşleşmesini daralttım.
  Virtio saat ayracını çağıranla aynı sınıfa aldım (E013). Yeni dizin
  henüz haritasız olduğu için seçici test_tumu önerdi, çalıştırılmadı.
