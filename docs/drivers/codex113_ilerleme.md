# Dalga 113 ilerlemesi

27 Aralık 2026, başlangıç 22.46, AArch64. Dalın ilk kaydı 1e441404, entegre/113 tabanı f19a1ca4.
Kurulu araçları kullandım. Kök yapımda bootstrap hedefi yok. build/kemgu ve build/kdl_runtime.o hazırlandı.
Paralel koşum eki gereği tam takım yok. Seçicinin 1e441404 ile ön izlemesi eşlenmemiş stdlib yollarından
test_tumu seçiyor ve araç iç make'i -j10 ile çağırıyor. Bu yüzden her bölümde yalnız kendi kapılarını doğrudan koştum.
Alt yapım komutlarında `make -j2 -f Makefile -f tests/drivers/Makefile.drivers` kullandım.

## A · 22.51

- Taban calistir_olcum112 11/11. Yeni sürüm calistir_stdlib_check (11 davranış grubu),
  calistir_std110 (8 modül), calistir_program110 (6/6), calistir_std113 (10.018/10.018) geçti.
- Geçici kaynakta ayraç eşitliğini ters çevirme 1, sayıyı iki artırma 2, JSON LF yerine o 7,
  dizinde / yerine nokta 16 ile durdu. NUL yerine 1 yazınca dış bayt karşılaştırması reddetti.
- 112'nin değişen sayaçları dört programda kaydedildi. Tablo kapanışta ayrı commit ile güncellenecek.

## B · 22.57

- `python3 -Bu tools/derleme/dongu113.py` iki ayrı tip grubunda 36 + 36 satır,
  her iki işlem de 0 döndü. Ortak kabuktaki son tail komutunun yazımı hatalıydı.
  İki hata günlüğü boş, TSV başlıkları hariç 72 ayrı çift doğrulandı.
  Her satırda üç sürümün çıktısı, ayrıca iki sınır aşımının çıkışı ve tam panik metni eşit.
- calistir_std113 geçti. Deney IR'sinde toplamayı çıkarmaya çevirince beklenen
  33795 yerine -33795 alındı ve kapı reddetti. Dizi işini özgün boyunda da ölçtüm.

## C · 22.58

- calistir_std113 geçti. sayi113.py --olc 10.100/10.100, dört iş beşer tur.
  Geçici öneride eksi sıfırı artı sıfır yapınca 57. baytta ayrıldı.
  git apply --check geçti. Çalışma zamanına yama uygulanmadı.

## D · ilk geçiş, 22.59

Kayıt (910 kapı), paylaşım (0 çakışma) ve gramer (18 test) geçti.
Kitap önkoşulu yüzey haritasının bayat olduğunu bildirdi. Ortak türevler son adımda
yenileneceği için bağımlı kapıları o zaman yeniden çalıştıracağım.

## E · 23.09

- Altı büyük program, dizi ve üç tek etkenli deney beşer tur tamamlandı.
  Yeni gunluk 239, sablon 226 satır KEMGU. C eşleri 206 ve 228 satır.
- calistir_std113 5,90 saniye, atlama yok. Dört günlük ve on üç şablon örneği,
  KEMGU ve C çıktıları ile dönüş kodları aynı. 400 yıl kuralını bozunca günlük
  örneği 2 bayt 7'de, & kaçışını bozunca şablon örneği 2 bayt 4'te ayrıldı.
- calistir_derleme_olcum, calistir_chatgpt_kopru (kart ve 322 test), lint geçti.
  Sürücü, çekirdek ve QEMU değişikliği yapılmadı.
