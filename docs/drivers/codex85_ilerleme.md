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
