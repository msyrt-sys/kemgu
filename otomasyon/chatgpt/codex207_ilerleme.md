# Dalga 207 · Yerel ilerleme

Taban ccfc445e2, üstü 51d1221a2. Başlangıç 30 Aralık 03.07 TSİ.
Paralel koşum eki geçerli. Tam, geniş ve dayanıklılık takımları yok.
Seçici tam takıma genişlerse yalnız adı verilen hedefler çalıştırılır.

1. 03.12 · ARM64 ve x86_64 TCG ölçümleri geçti. 20 pencere ve bir
   türetilmiş geçiş, dört piksel özeti, gerçek 127.0.0.1 TCP eşinde
   17 yankı, 32 KiB ve 4 MiB bayt karşılaştırması. Eklentiye dosya
   adı yol= ile verildi. PC'de bağlantı için sanal geçit ayarlandı.
   Son turda çocuğun iadesi ölçüme karışmasın diye EOF beklendi.

2. 03.13 · İlk beş simge ve mimari farklar belgelendi. Bölüm 1 ve 2'de
   seçici ccfc445e2 için eşlenmeyen yeni yollardan test_tumu seçti.
   Paralel koşum eki nedeniyle çalıştırılmadı.

3a. 03.18 · PC ölçümünde yalnız boru ve PID yolu, ardından bağlam
   kopyalarını azaltan sürüm geçti. 4 KiB tur 318107 → 16595 → 7064,
   1 bayt 15012 → 14346 → 4848 komut. Geçersiz değiştirilebilir
   başvuru T022 verdi. Kayıt okumada mevcut başvuru şekli kullanıldı.
   Genel boş çağrı ve UDP ara sürümde geriledi, ağ adımında ele alınıyor.

3b. 03.22 · Başvuru ile FD okuma, yerel UDP, TCP halka yazısı ve
   kesit bütçesi. 4 MiB 428863685 → 114905277, ayrık başlıkla
   110944886. UDP 1526 → 956. Tüm pencereler ve veri denetimleri
   geçti. Seçici test_tumu seçti, paralel ek uyarınca koşulmadı.

4. 03.22 · sira207.py geçti. QMP 2 ve 4 ayrı vCPU doğruladı.
   Her açılışta 12 kez süreç ve boru yuvası kullanıldı. Kullanıcı
   süreç listesinde bekleme görülmeden bildirim yapılmadı. Veri, EOF,
   sinyalle ölüm, dolu halkada son okurun kapanışı üçer kez sınandı.
   İkinci bekleme -10 verdi. Havuz ve bekleyen maskeleri sıfırlandı.
   Seçici test_tumu seçti, paralel ek uyarınca koşulmadı.
