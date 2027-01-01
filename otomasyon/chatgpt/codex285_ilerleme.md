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

## Kapanış · 04.05 TSİ

Harita ve kaynak commit'lerinden sonra seçimde 13 hedef çıktı.
ARM ve x86 şemsiyeleri yerine paralel ekteki bölüm ve kapanış
kapıları çalıştırıldı. Tam, geniş ve dayanıklılık takımları
çalıştırılmadı. Kayıt denetimindeki takım adları sayımdır.
Uzak koşucu kullanılmadı.

İlk seçimin iki hedefi son kaynakta ayrıca çalıştırıldı.
`make -j1 calistir_belge_kapisi calistir_bm_x86_belge15` 136 sn
içinde geçti. 9/9 kol, 8 kaynak, 178 komut ve 30 konu doğrulandı.
Önceki kesintilerdeki geçici diskler ve derleme dosyaları temizlendi.

Kök ve sürücü tarifleri birlikte `make -j1 -k -f Makefile -f tests/drivers/Makefile.drivers`
ile çalıştırıldı. Tüm kapanış hedefleri mevcut. İki koşum da 0 döndü.
İlk koşum 116 sn sürdü. İkinci koşumda hazır çekirdek için
`D84_ARM_HAZIR=1` kullanıldı ve 111 sn sürdü.

| Hedef | Sonuç |
|---|---|
| calistir_kilavuz285 | 4,39 sn ve son koşumda 4,05 sn. 7 bağlantı, 4 kare, 18 metin ve 2 Terminal bozması |
| calistir_klavye278 | 6 grup, 65 × 17 PNG ve FAT |
| calistir_kabuk259 | ARM64 ve x86_64 ayrı ayrı 40/40, 25,77 sn |
| calistir_html273 | ARM64 ve x86_64 ayrı ayrı 74/74, 49,04 sn |
| calistir_belge_baglari | Ön denetimde ve kapanışta 165 belge |
| calistir_sabotaj158 | 23 test, 1.246 kayıt, 517 çözülemedi, 0 hata |
| calistir_kapi_kayit | 1.449 canlı satır, 1.089 kapı, 94 gerekçeli istisna |
| calistir_kapi178 | 10 test ve dört ret |
| calistir_kapi_kapsam | 631/631 |
| calistir_uretilenler | 65 güncel, 0 değişiklik |
| calistir_tarif_tasinabilir | 252 dosya |
| lint | Geçti |
| calistir_chatgpt_kopru | Dil kartı ve 323 test geçti |

Kapı atlanmadı. Ortak ARM açılış önkoşulunda dört kez üst bellek
(RAM en çok 1 GiB) ve dört kez HASHCRACK iç sayacı (7 atlandı)
yazıldı. Bunlar kılavuz sınamasının parçası değil. Sabotaj158
geniş koşum kaydı olmadığı için yerleşim, yaş ve kaynak farkını
doğrulayamadı. Envanter günceldi. Kapanış öncesi yalnız kapı yüzey
haritası eskiydi. `make -j1 uretilenler_yenile` bir kez çalıştı,
65 dosyadan yalnız bu harita değişti (510 → 511).

Dört ekranın geçici kopyalarında ayrı ayrı bir pikselin tek biti
değişti. Her defasında doğru pencere reddedildi. Terminal listesinde
indir yerine al yazılması ve ls dağıtıcısının adının değişmesi de
ayrı ayrı reddedildi. Son iki ret 18 örnekten ayrı sayıldı.

Görev commit'inden itibaren 22 yol izinli kapsamda. Derleyici,
çekirdek ve görev metni değişmedi. Dal codex/dalga285 üzerinde.
Birleştirme, push ve PR yok.
