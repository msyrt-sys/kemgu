# Dalga 199 ilerleme

30 Aralık 2026, 01.06, dal codex/dalga199, görev de7faaebe, taban
codex/dalga196 (6cac2dbc0). Tam, geniş ve dayanıklılık takımı yok.
Seçim için önce python3 -B tools/kapi/kapi_secici.py --taban codex/dalga196
ile yasak hedef kontrolü yapılıyor.

## 1 · Kıyas

01.10. Okunabilir vmlinuz sayısı sıfır. Statik ARM64 yalın TCP konuğu,
aynı kullanıcı ağı ve 196 sunucusu. CPU 12'de beş çift, 32 KiB ve 4 MiB
medyanları ms olarak yalın 1,947 ve 56,108, taban 1,214 ve 153,232.
QEMU özellikleri 0x30bf8024. Taban calistir_ag196 geçti, 16 bozma.
İlk modelde used hizası hatası boy denetiminde durdu. ARP yuvası
sarıldığında başlık artığı zaman aşımına yol açtı. İkisi de düzeltildi.

`make -j1 test_secili TABAN=codex/dalga196` C199-001 ile kırmızı.
Üretim değişikliği yokken uygulama132.py derlemesinde kullanıcı ELF'inde
kdl_metin_tam_gecerli dış sembolü bulundu. Kapsam dışı. Derleyici
kaynağına veya kullanıcı çalışma zamanına müdahale edilmedi.

## 2 · Zaman çizgisi

01.12. İz imajı ayrı dizinde, tabanın TCP kaynağına bağlı.
Üç koşumda 1024 toplu bildirim, sıfır pencere ve cwnd duruşu.
Ortadaki süre 196,238 ms, ilk engellenen yazıdan iadeye 126,592 ms.
QEMU ana iş parçacığı 81,554 ms, vCPU 75,389 ms, sunucu 28,823 ms CPU.
Sayaç sınırları bulgularda. Hazır ARM imajıyla seçili tekrar C199-001.

## 3 · Uçuş ve iade

01.19. ELF istemcisi için 256 ve üzeri split kuyruk, her zincire
dört tanımlayıcı. Aynı anda 64 zincir ve iki kayıt, ters sıra,
indeks sarması, erken ACK, sıfırlama ve hatalı iade modelden geçti.
Altı bozma doğru çıkışlarla reddedildi (10, 12, 13, 14, 15, 17).
ARM imajı, onarım181 ve 196 geçti. Seçili takım C199-001.
NO_NOTIFY uygulandıktan sonra tek 4 MiB örneği 46,949 ms.

## 4 · Segment boşaltma

01.23. TSO4, sağlama bağımlılıkları, kısmi sağlama, 65495 bayt sınırı,
tek MSS yeniden iletim ve RX büyük çerçeve. Beş bozma 20, 24, 24, 25, 28.
QEMU kullanıcı ağı özellikleri sağlamıyor. Gerçek QEMU fallback ve model
yardımlı yol ayrıldı. 196, 181 ve 186 geçti. İlk 176 çalıştırmasında
pompa gövdesi çıkarılırken fazladan kapanış ayracı kaldı. Gönderim
durumunu iki dalın içinde kaydederek modelin kaynak sınırını korudum.
TCP ortak modülü değiştiğinden seçici 214 hedef ve G6 provası seçiyor.
Paralel koşum ekine göre seçimi kaydedip yalnız kendi kapılarımı ve
istenen ortak kontrolleri çalıştırıyorum.

## 5 · Alış

01.25. Düzeltilen 176 geçti, 70 sn. 181 ve kuyruk/TSO modeli geçti.
Sıralı alımda tek kopya. 17 + 32768 + 4194304 = 4227089 bayt doğrudan
kullanıcıya geçti, QMP okumasında tutulan tampon sayısı sıfır. Beş çiftte
32 KiB ve 4 MiB alış medyanları taban 1,664 ve 104,241 ms, yeni 0,595
ve 36,418 ms. Seçim aynı G6 provası şemsiyesini içeriyor.

## 6 · Intel TX

01.27. E1000 ve I219 TCP yolu tabanda ag_tx_toplu ve ag_tx_yayim
kullanıyor. Donanım yazmaçlarını değiştirmedim. İki modelde 31, 1,
3 paket, DD bekleme ve sarma sınandı. Beş bozma 71, 72, 72, 72, 74.
dalga46-i219 ve calistir_bm_x86_e1000 geçti. x86 TCP hedefleri tek
tek sırada. Seçici yine G6 provasını içerdiğinden dar kapılar kullanıldı.
