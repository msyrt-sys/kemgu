# Dalga 182 · yerel koşum

Başlangıç 29 Aralık 2026 20.04 TRT, ARM64. Sabit taban `fde3b687e` (görev), ebeveyn `af92eeb50`. Hareketli entegrasyon dalıyla değil görevin commit'iyle karşılaştırılıyor. Paralel koşum eki uyarınca tam, geniş ve dayanıklılık takımlarını çalıştırmıyorum. Seçici önce yürütmesiz inceleniyor.

1. Döküm ve ölçüm. 1.518 tarif, 3.681,60 sn duvar, iki hata. İlk 40 farklı hedef en uzun tek tarif sırasıyla seçildi. İki okuyucu testi ile kapı kaydı geçti. Yalıtık kopyada ters zaman aralığını kabul ettim, `test_bozuk` rc=1. Yerel ölçümün ayrı tarif ve bağımsız make günlükleri `build/182/once` altında. Sonuç tablosu bulgu belgesinde. İlk seçimin 11 hedefi arasında ARM imajını aynı yola yazan alt yapımlar var. Ölçümle çakıştırılmadı.

Tabanda seri şemsiyenin iki kâhini T010 verdi. `kare135.kem.in` ve `cizim135.kem.in` sekiz argüman gönderirken üretim kodu hasar bilgisini dokuzuncu argümanla birlikte istiyor. İkinci argüman olarak eksik `&h` eklendi. Derleyici tanısı doğru. İlk seçici ön denetimi envanter TSV'sini eşleyemeyip tam takımı seçtiği için çalıştırılmadı.

2. Linux'ta UART ve QMP dosya bildirimleri süreç çıkışında da uyanıyor. D84'ün sınanmış ARM imajını seri ve kabuk alt yapımlarına geçirdim. 4 test geçti. Yalıtık kopyada pidfd açılmasını kapatma rc=1, alt make'e D84_ARM_HAZIR=0 verme rc=2. İlk bozma düzeneğinde Makefile yoktu, ekleyip beklenen hata yolunu ayrıca doğruladım. Seçici 19 kapı istedi. Paylaşılan ARM ürünü nedeniyle uzun ölçümlerle çakıştırılmadı.

3. Seri QMP'de donanım, sürüm143'te kurtarma ile prova, masa141'de dört ayrı komut Make önkoşulu oldu. 5 test ve kapı kaydı geçti. `KEMGU_TARIF_EK=D141_PARCA=masa141_masa` bozmasında kapsam testi 1 != 4 ile rc=1. Kurulum 585,22 sn ve rc=0. Temiz klonun ürettiği derleyici imajların, imajlar da kılavuz oturumlarının önkoşulu olduğu için bu zincir korunuyor.
