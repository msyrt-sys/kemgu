# Dalga 285 ilerleme kaydı

31 Aralık 2026, TSİ. h0/k121 f577e24ab, görev ve seçim tabanı
0a8ffa476. Yerel TCG, her denemeye ayrı FAT. İmaj ve derlemeler
build/ altında. Hazır araçlarla çalışıldı, ağdan indirme yapılmadı.

1. 03.45 · Sekiz fark ve bağlam ayrımı. ARM64 çekirdek kapısı geçti
   (38 sn). Üretim masaüstü x86_64 1.573.520, ARM64 1.379.320 bayt.
   ARM64 üzerinde /ram yazımı HATA bulunamadi, /ev yazımı başarılı.
   make -j1 test_secili TABAN=0a8ffa476 iki hedef seçti. Belge kapısı
   9/9. x86 belge15 hazırlanırken iki koşum 143 ile kesildi.
2. 03.49 · Yedi bölümlü kılavuz ve dizin. Denemede ag durum sıfır
   adresler verdi. İkinci yazma HATA var döndürdü, not değişmedi.
3. 03.51 · GTK açılışı ve giriş, ardından ayrı ekransız koşumda
   Terminal, Dosyalar, bağlantı, geri, iki arama, ağ, seri ve kapatma.
   GTK denemesi girişte sonlandırıldı. Kapı konuğu PSCI ile kapandı.
   İlk PgDn varsayımı yanlıştı. İlk basışta metin bir satır kayıyor.
4. 03.54 · Kısa yardım HTML'den, pwd yanıtı seri kabuğun kendi
   tablosundan. İlk PC ELF 4.096 bayt büyüdü. Salt okunur bölüm
   0x16078 bayttı. Yinelenen satırlar kısalınca 0x15f58 oldu.
   İki üretim ELF'inde boy farkı sıfır. ARM64 koşumu 28,72 sn.
5. 03.54 · Dört pencere 3,08 sn içinde kaydedildi. Ayrı açılışta
   3,51 sn içinde tüm RGB baytları eşleşti.
6. 03.55 · İlk metin denetimi 9/18. Alt+Sol yerine Alt+Sağ ve
   ag durum yerine ag bul yazılan geçici sayfaları kapı reddetti.
   Sağlam oturum 2,77 sn. Seçici 2–5 ve harita öncesi 6. bölümde
   test_tumu istedi. Paralel ek gereği çalıştırılmadı.

## Ek havuz

- 03.55 · İkinci turda bağlantı, yanıt ve arama girdisi eklendi.
  Aynı hatalardan 15/18 yakalandı. Sağlam oturum 3,08 sn.
- 03.56 · Üçüncü turda bağlantı adını hedefiyle, yanıtı komutuyla
  eşledik. İki arama konumunu da denetledik. 18/18 ret.
  Gerçek masaüstünde yedi bağlantıya gidip geri dönüldü.
  Dört pencere yeniden eşleşti. Sağlam oturum 4,29 sn.
