# Dalga 60 bulguları

## Ölçüm ve bütünleştirme

- Ara takım 10 ilk koşuda yalnız kapı haritasında durdu. QEMU hedefi
  sürücü alt makefile'ında bulunuyordu. Kök takımın köprüsüne görünür
  glif ve renk testi eklendi. İndir ithalatları nedeniyle harita tekrar
  üretildi. Düzeltmeden sonraki koşu geçti.
- Bir satırı beklemek, QMP ekranının altı henüz çizilmeden örnek
  alabiliyordu. Masaüstü deneyi 536×256 içerik alanının her pikselini
  bekliyor. Arka planda bir kanalı bir azaltma testi ilk pikselde durdu.
- Süre ölçümünün ilk konak çağrısında örtük bölge parametresi eksikti.
  İkinci aşama 30.000 yerine 50.000 döndürdü. İki derleyicinin çağrı
  biçimi denetlendi, konak sarmalayıcısına bölge eklendi. Bu bir
  ölçüm aracı hatasıydı. Derleyici değişikliği veya C60 numarası gerektiren
  C ve self-host farkı saptanmadı.

## Sınırlar ve kalan işler

- GET aktarımı 64 KiB, Okuyucu belgesi 4 KiB. 96 küçük işareti ve
  4.096 baytı birlikte içeren sayfa iki QEMU konuğunda açıldı.
  Bir fazlasında açık uyarı var. Pencere sınırları birden çok büyük
  belgenin eşzamanlı açık kalabileceğine dair bellek garantisi vermez.
- Yerleşim ve yazı desteğinin sınırları [T2 belgesinde](../../belgeler/Tarayici_T2.md).
  Daha büyük sayfalar için geçici DOM ve stil verilerinin ömrü kısaltılabilir.
- Testler Spark'ta, masaüstü görüntüleri x86_64 TCG'de ölçüldü.
  Uzak koşucu, gerçek dış web siteleri ve fiziksel aygıt kullanılmadı.
  SSH kimliği üreten eski sürücü hedeflerini de çağırdığı için toplu
  test-drivers hedefi çalıştırılmadı. T2 hedefleri, ilgili önceki
  kapılar ve ölçümlü kök takım kullanıldı.
