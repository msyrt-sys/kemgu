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

5. 03.28 · 2 ve 4 vCPU'da hata önceliği, hizasız sarma, iki okuyucunun
   ilerlemesi, UDP taşması ve kısaltma, seri Ctrl+C ve sonuç 143 geçti.
   calistir_bm_x86_uefi_kabuk, calistir_bm_x86_smp_surec_boru ve
   calistir_bm_x86_surec_abi geçti. calistir_bm_x86_uefi_smp adı yok.
   Seçim test_tumu olduğu için paralel ek uygulandı.

6. 03.39 · Üç PC açılışı ve ortanca tablo. Sıkışık TX deneyi 4 MiB'ı
   110,94 milyondan 35,58 milyona indirdi. Dört baytlık ara sürümün
   yük kopyası kaldırıldı. PC soket kapısı da geçti. ARM64 konakta
   --kvm beklendiği gibi reddedildi, TCG'de kalibrasyon alanı okundu.
   Seçici test_tumu seçti, paralel ek uyarınca çalıştırılmadı.

7. 03.42 · calistir_ipc207 iki kez geçti (42 ve 41 sn). Başarılı
   imajla aynı kullanıcı programı ayrı geçici kopyalarda dört üretim
   bozmasını yakaladı. Veri ve kapanışta dört tık süren takılma, FD
   yönünde 42, halka başında 54 görüldü. Tavan ve sıfır için 40 ret.
   Yerel sayaç deneyi de tek ve çok blokta 40 sınırı doğruladı.
   Seçici yine test_tumu seçti. Ek havuz 207 dosyasında tanımlanmamış.

## Kararlar

- VARSAYIM · Görevin x86 çekirdek kapsamı ve sözcük kopyası isteği
  için mevcut düşük düzeyli çekirdek kalıpları kullanıldı. Kullanıcı
  ELF bayrakları, vektör yazmaçları, sayfa izinleri, derleyici ve
  ARM64 kaynakları değişmedi. Yeni bir C207 derleyici kusuru bulunmadı.
- VARSAYIM · Boş çağrı 999, FD aynı süreçte boru, geçiş tek bayt
  turun yarısı. Son PC değeri üç açılışın ortanca satırı. Hedeflerden
  ARM64 oranı 19/20, üç kat azalma 6/20. Süreç başlatma 4,854 kat
  ARM64. Gerekçeler ve iş başına tablo bulgular belgesinde.
- ccfc445e2 tabanına göre seçici önizlemesi her bölümde tam takıma
  çıktı. Son durumda kem_surec_hw.kem için yalnız ek kurallar var.
  test_secili yürütülmedi. Paralel ek gereği tam, geniş ve
  dayanıklılık koşumları yapılmadı. Makineye paket indirilmedi.

## Son doğrulama

03.45 · Dolu boruda üç bayt isteyen yazıcı iki bayt yer açıldığında
bekledi, üçüncüde ilerledi. İlk taban karşılaştırmasında Ctrl+C
gözlemcisi yalnız sıfırıncı yuvaya baktığı için zaman aşımı aldı.
kg_surec_yuvasi son PID'ye göre dönüyor. Sekiz yuvada tek bekleyeni
ve havuz bitini arayan gözlemciyle aynı davranış ELF'si hem ccfc445e2
hem de son çekirdekte 2 ve 4 vCPU'da geçti. Son calistir_ipc207
43 sn (iç ölçüm 42,5 sn), 20 pencere, 24 çocuk turu, iki davranış
dizisi, dört ayrı bozuk imaj. Seçici önizlemesi yine test_tumu.
