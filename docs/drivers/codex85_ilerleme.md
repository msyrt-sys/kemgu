# KEMGU 1.0 belge koşumu

Başlangıç 24 Aralık 22.24 TSİ. Taban `7b2fefe7`, devralınan ağaç
`7209d5b1`. Linux aarch64. Seçicinin sabit -j10 çağrısı yerel make
sarmalayıcısında -j1 ile sınırlandı. Tam takım hedefleri engellendi.

## A · Kurulum

- README ve tek kurulum tarifi. Önceki paket karşılaştırması korundu.
  `make calistir_kurulum` temiz yerel klonda geçti. İlk program 42 yazdı.
  `maake all` sabotajı kabukta 127, make'te 2 verdi.
- İlk `calistir_kurulum_qemu` denemesinde kaldırılmış X86_KAHIN_C_ON
  yüzünden x86 nesneleri yoktu. X86_KAHIN_ON ile ARM, USB ve PXE açıldı.
  QEMU tariflerinde cihaz seçenekleri doğrulanıyor ve konsol otomatik bağlanıyor.
- Windows ve Linux x86_64 tohumları depoda. Bu konakta yalnız Linux ARM64
  yerel derlemesi sınandı. Paket kurulmadı. Seçici tabanı 7b2fefe7.

## B · Okur sırası ve canlı kabuk

- Açılıştan başvuruya dokuz bölüm. Menüdeki üç güç işlemi dışarıda,
  20 uygulama ve 178 yardım maddesi karşılaştırıldı. Önceki 200 kâhin
  bloğu tests/drivers/belge/kabuk.txt içinde, aynı ayrıştırıcıyla denetlendi.
- `make calistir_kilavuz` tek x86_64 açılışta 11 girdi, PS/2 ve seri
  yanıtların tamamı eşit, 17,6 sn. Sabotajlar TerminalX → rc 1,
  beklenen merhaba yerine yanlis → QEMU karşılaştırması rc 2.
- `make test_secili TABAN=f0bb2750` üretilen yardım ve haritaların
  bayat olduğunu bildirdi. Paralel koşum gereği kapanışta yenilenecek.

## C · Kullanıcı programları

- Sekiz gerçek kaynak, içlerinden üretilen kod blokları ve QEMU.
  `SUREC_KAHIN=belge15_kahin bash test/bm_x86_surec_harness.sh` ile
  konsol, eksik argüman, pencere (320×200 pikselin tamamı ve tuş),
  dosya, olay, taşıma, ICMP, iki UDP portu ve işlemci seçimi sınandı.
  Örnekte Merhaba yerine Farkli → üretici rc 1.
- `make test_secili TABAN=cb37ceb8` ortak harness nedeniyle tam takımı
  seçti, yerel sarmalayıcı 88 ile engelledi. Üretilen dosya önkoşulu
  kapanışta yeniden sınanacak. Belge kâhini kendi ELF'lerini zaten
  derlediğinden bu çağrıda gereksiz tüm uygulama derlemesi kaldırıldı.
- A seçicisinde eski kitap denetimi ilk örneği eski yolda aradı.
  README'ye taşınan programı giriş yaptım. Kitap ayrıştırıcısı örneği
  derleyip çalıştırdı. A seçicisinde köprü ve kayıt başarılıydı.

## D · Eski belgeler

- Kök ve belgeler alt ağacı dahil 112 kayıt. Dört tarihsel metin
  güncel karşılığıyla arşivde. Önceki C dönemi, tasarım ve dış ağaçlara
  ait 58 dosya adı envanterde açıkça ayrıldı. Sahipli kayıtlar ve
  arşivde bağlantılar sınanıyor, eski komutlar çalıştırılmıyor.
- `make calistir_belge_baglari` geçti. README'de olmayan dosya,
  çapa, make hedefi ve kabuk aracı sabotajlarının her biri rc 2.
  `test_secili TABAN=6ba62229` envanterden geçti, üretilenlere takıldı.
  C doğrudan koşumunda örneklerden sonra eski konuk dizini
  `kilavuz konular` karşılaştırmasında beklendiği gibi reddedildi.

## E · Sürüm notları

- Eski büyük harfli taslağı istenen ada taşıdım. Tohum, denenebilir
  yollar, uyumluluk ve 1.0 sonrası kapsamı H6/H8 ile karşılaştırıldı.
  README ve envanter bağlandı. Bağlantı kapısı geçti, hedefte tek harf
  değişikliği rc 2. `test_secili TABAN=902d283d` üretilenlerde durdu.

## F · H6 hazırlığı

- `make calistir_gop_tam_hd` q35, TCG, imzalı PXE, seri, GOP
  1920×1080 ile geçti. İlk kare ve altı aç/taşı/kapat turu için
  dört bölge bağımsız QMP kesitlerine eşit. Görüntüleyicinin taşınmış
  başlık karmasını değiştirince kayıt denetimi reddetti.
- Kabul aracının mevcut testleri geçti. Fiziksel H5 satırlarından
  dördü yalnız QEMU kipinde kapsam dışı. G6'ya bağlanılmadı.
  `test_secili TABAN=78d249a7` üretilenlerde durdu.

## G · Bütünleştirme

`git fetch origin` ve `git merge origin/main` ile 6c3583d0 güncel.
Açık #537 için `git merge origin/codex/dalga84` ile 1abd49e8 alındı.
Belge envanteri geçti. Programların dinamik globunu göremeyen kaynak
grafiği için gerçek kaynaklar belge15 önkoşuluna da eklendi.

## Son tam takım

24 Aralık paralel koşum eki gereği bu ağaçta çalıştırılmadı.
Teslim takımını entegrasyonda Claude çalıştıracak. Yerel sonuçlar
yalnız bölüm kapılarını ve ortak denetimleri kapsar.

## Ek 1 · Dosya hataları

- Önceki QEMU ölçümünde olmayan kaynak için cp/kopyala «bulunamadi»,
  mv/tasi «/ram tasima hedefi» döndürdü. RAM taşıma işleminde bulunmayan
  kaynak ile kök ve dolu hedef ayrıldı. Kök ve dolu hedef reddi korundu.
- Kılavuzun tek tablosu üzerinden 24 hata senaryosu eklendi.
  `make calistir_kilavuz` 35 girdiyle 78,5 sn içinde geçti.
  `test_secili TABAN=693c94cc` bayat sürücü haritası yüzünden tam takımı
  seçti, çalıştırma engellendi. Bağlantı denetimi geçti.

## Ek 2 · İmajdaki yardım

- Kısa liste USB veri bölümüne ve PXE RAM diskine kılavuzdan yazılıyor.
  `make calistir_kilavuz` ile Dosyalar'da seçim ve Enter sonrası Düzenle
  başlığı ile yedi satırın her birini PSF piksel kâhini doğruladı.
  Tek açılışta tüm oturumlar ve yardım 73,6 sn. Bağlantı denetimi geçti.
- `test_secili TABAN=a4d618c1` USB imaj betiği eşlenmediği için tam
  takımı seçti. Sarmalayıcı bunu çalıştırmadan durdurdu.

## Kapanış denetimi

- İlk lint çağrısında envanter devralınan 84 görevini seçti ve yeni
  belgeleri reddetti. Etkin görev için 85 listesi, D bölümündeki arşiv,
  üretilen yardım dosyaları ve iki görev nesnesinin bütünlüğü denetleniyor.
  `origin/main` farkındaki `runtime/mimari/x86_64/kem_guc_hw.kem`
  3d4b23b4'ten geliyor. Yalnız 7209d5b1 ile aynı nesne kabul edildi.
  Dalga 85 bu dosyaya yazmadı. Yasak yol, farklı görev ve değişmiş
  miras nesnesi denemeleri reddedildi.
- `make -f tests/drivers/Makefile.drivers lint` uyarısız geçti.
  Kök makefile'da lint hedefi yok. Kayıt, seçici, kitap, belge bağları
  ve üretilenler geçti. Köprü dil kartı ve 319 sürücü testini tamamladı.
  Güncel dizinle kılavuz ve kısa yardım 111,2 sn sürdü. Kısa yardımın
  işareti veya tablodaki bir komut silinince denetleyici hata verdi.
- Son koşumda temiz klon ve ilk program, ARM64 kabuğu, USB ve imzalı
  PXE masaüstü geçti. USB imaj aracını ayrıca beş ELF ile çalıştırdım.
  FAT'tan geri okunan yardım dosyası kılavuzla aynıydı.
- `make calistir_bm_x86_belge15` sekiz program, 178 yardım yanıtı,
  29 konu, arama ve düzenleyici ekranını doğruladı. Önceki dizin farkı
  kapandı. `make calistir_gop_tam_hd` son çekirdekle de geçti. Eksik
  olay, fazladan hazır, yarım satır ve hata satırı sabotajları reddedildi.
- `make calistir_kapi_yuzey calistir_u045_tavan` geçti. T045 ihlali yok.
  `test_secili TABAN=1aec9cf3` birleşimden gelen eşlenmemiş dosyalar
  nedeniyle tam takım seçti ve yerel sarmalayıcı engelledi.
- Son fetch sonrası iki birleşim de güncel. Üretilen 60 dosyanın
  altısı değişti. Hepsi tek ayrı commit'te. 24 Aralık 23.04 TSİ,
  yaklaşık 40 dk. A–G ve iki ek tamamlandı. Üç yeni kapı eklendi.
  Tam takım, fiziksel kabul ve diğer konaklarda kurulum bu ölçüme dahil
  değil. Yeniden üretilebilir derleyici kusuru bulunmadı.
