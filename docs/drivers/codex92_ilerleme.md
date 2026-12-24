# 1.0 belgeleri · ilerleme

25 Aralık 2026, Linux ARM64. Başlangıç 02.07 (Türkiye).
Dal `codex/dalga92`. İlk taban `f06bd676`, görev kaydı `a975ceaa`.
Kaynaklar ve beklenen sonuçlar UTF-8. Koşumlar bu ağacın `build/`
dizininde, en çok iki sanal makineyle yapıldı.

## A · Depoya giriş

- 02.09 — Beş satırlık programı çalıştırdım. `42` çıktı. Beklenen
  satırı geçici kopyada `41` yaptım. Denetim gerçek çıktıyla ayrıştı ve 1 döndü.
- `make test_secili TABAN=origin/entegre/86-90` geçti. Seçicinin iç
  `-j10` çağrısını yerel make sarmalayıcısıyla tek işe indirdim.
  İki hedef, dokuz ölçüm kolu, sekiz program kaynağı, 178 komut ve 29 konu geçti.

## B · Kurulum

- 02.16 — `make calistir_kurulum` konak denemesi 322 saniye.
  Boş klonda tohum, 42, 21, LSP açılışı ve kapanışı doğrulandı.
  CI paket kümeleriyle karşılaştırma geçti.
- `make -j2 kurulum_imajlari` 108 saniye. ARM kabuğu, USB ve yalıtılmış
  sanal PXE açıldı. Ayrıca iki grafik oturumu, PSCI ve S5 kapandı.
- Eksik Linux ve Windows paketleri, farklı derleme satırı, karışık blok,
  yazılabilir imaj, aygıt yolu, ağ kartı ve geçersiz imaj komutu reddedildi.

## C · Kullanıcı kılavuzu

- 02.19 — Tek x86_64 USB oturumunda 78 örnek ve 178 yardım yanıtı,
  ARM64 oturumunda üç örnek geçti. Saat ve tarih dışında yanıtlar
  sabit. Yardım sorgusu her programın işlevini çalıştırmaz.
- `make calistir_kilavuz` ayrıca 35 klavye girdisi ve 20 menü öğesini
  doğruladı (50,4 saniye). `make calistir_chatgpt_kopru` kart ve 320 test geçti.
- İki dağıtıcıya bellekte yeni ad ekleme, tuş değişimi, iki türevin
  birer baytını eksiltme, fazla çıktı ve bozuk saat sınandı.

## D · Sürüm ve ilk okuma günlüğü

1. İlk programda çalışma zamanı nesnesini yalnız varsayılan derleme
   üretmiyor. Her ortamda iki hedefi birlikte verdim. Girişteki kaynağı
   kaydedip komutları yeniden çalıştırınca değişen sayı sonucu değiştirdi.
2. Sanal makine yolunu çıktıdan kopyaladım. Örnek dizin adını tahmin
   etmek yerine terminalden okuttum. x86_64 ilk açılışta masaüstünü
   kendisi başlattı. Hemen yeniden açınca `HATA masaustu zaten acik`
   aldım. Kapanan sürecin çıkış satırını bekleyince yeniden açılış geçti.
   ARM64'te küçük q tek tuş. Enter gerekmiyor.
3. USB kabuğunda örnekleri sırayla uyguladım. `/ev` başlangıç diziniydi.
   Küçük imajda eksik programları ve bağlantısız ağ yanıtını açıkladım.
   Kalıcı değişiklik gerektiren işlemler için yalnız kullanım bilgisi var.
   Başvuru dizini ile konuk yardımının ortak kaynağı önceki kullanıcı kitabı.
4. Tarihî metinleri sürüm dizininden işaretledim. Kapsam dışında kalan
   belgeleri taşımadım. Kısa dosya adları için 40 bağlama özel kayıt var.
   Ölü bağlantı, çapa, komut, hedef ve iki dosya adı örneği yakalandı.

## E · Teslim

- 02.22 — `git fetch origin`, `git merge origin/main` (güncel),
  `git merge origin/entegre/86-90` (522ac6d6) tamamlandı.
  Başlangıçtaki görev dosyası aynı kaldı.
- Eşzamanlı dal kuralı gereği tam takım çalıştırılmadı. Sonraki bölümlerde
  seçicinin tam takıma dönebildiği görüldü. Bölüm kapıları ayrı çalıştırıldı.

## Ek havuz

- İngilizce giriş, kurulum ve dil turu kapsam içindeki
  `belgeler/kullanici/en/` altında. Görevdeki `belgeler/en/` dizini
  izin listesinde bulunmuyor. Çevirideki komut, kaynak ve çıktı
  giriş sayfasıyla karşılaştırılıyor.
- İlk üç dersi yeniden düzenledim. İngilizce turla birlikte
  dokuz çalıştırma ve iki beklenen ret geçti. Derlenmeyen parça yok.
- İlk birleşik temiz koşumda, iç içe klon dizini QMP yolunu 114 bayta
  çıkardı. Sınır 107 bayt. Derleyici ile aracı iki kardeş geçici
  dizine ayırdım. Soket denetimi değişmedi.

## Kapanış ölçümleri

- Üretim yalnız kapanışta bir kez yapıldı. `make uretilenler_yenile`
  64 üründen iki yeni başvuru yazdı. İkisi de tek ayrı commit'te.
  `make calistir_uretilenler` 64 güncel, sıfır yenileme bildirdi.
- `make calistir_kitap` ilk kez tanı sıralamasında durdu. Mevcut
  altın kayıtlarda T001 sayısı 310, kitapta 284 idi. On beş başlığı
  kayıtlardan sayıp sıraladım. Örneklerin aynı kaldığını karşılaştırdım.
  Son deneme 13 araç testi, 91 koşum ve 28 beklenen ret. Parça yok.
- İlk üç dersin giriş programlarını kitaptaki dört komutla ayrıca
  çalıştırdım. Sırayla “Merhaba”, “13 / 8”, “mutfak / 19 / bağlantı yok”
  aldım. LSP'de ilk program temizdi. Kapanış parantezini kaldırınca
  P122 geldi, geri alınca tanı kalmadı. Üç uzantı testi geçti.
- `make calistir_kapi_kayit` 827 ayrı kapı ve 104 gerekçeli istisna
  saydı. Bunlar kayıt sayılarıdır. `calistir_kapi_secici`,
  `calistir_belge_kapisi` ve `calistir_bm_x86_belge15` geçti.
  `calistir_belge_baglari` 133 belge, 58 tarihsel veya dış yol ve 40
  açıklanmış kısa ad denetledi.
- Son seçimin on hedefi ayrı çağrılara dağıtıldı. Tam takım, geniş
  sürücü takımı ve dayanıklılık takımı çalıştırılmadı. İlk imaj
  üretiminde düşük RAM nedeniyle beş üst bellek atlama satırı vardı.
  Hedeflenen iki masaüstü ve sanal PXE adımları çalıştı.
- Kısa klondaki ilk imaj yapımında ARM QMP soketi oluşmadı. İki
  Makefile'ın QEMU başlatıcıları birbirini çağırıyordu. Klona dış
  başlatıcı yollarını aktarmadım. İç çağrıya ait başlatıcı korunuyor.
  Ayrıca fsck satırında aynı dizin öneki görüldü. Artık yalnız tek
  başına basılan dizin adı kabul ediliyor.
- Eski ayrıştırıcıyla başlamış iki süreç aynı dizin önekli fsck
  satırında durdu. Son `make -j1 calistir_kurulum` temiz klon
  denemesi 567,8 saniyede geçti. Süre on dakikanın altında. İlk
  program, dil sunucusu, ARM64, USB, sanal PXE, 3 + 78 + 178 girdi ve
  konuk kapanışları doğrulandı. Bu koşumun üst düzey günlüğünde
  atlama satırı yok.
- Son `make -j1 -f tests/drivers/Makefile.drivers lint` 7,4 saniyede
  uyarısız geçti. 11 yeni Python testi var. Üç gömülü yardımın birer
  baytı geçici kopyalarda eksiltildi, üçü de reddedildi.
- 02.48 — Son fetch ve birleşim kontrolü tamamlandı. Yaklaşık 41 dakika.
  `origin/entegre/86-90` ile fark 34 yol, görev dosyası dahil.
  Kapsam denetimi geçti. Listeye bellekte `selfhost/deneme.kem`
  eklenince denetim reddetti. `origin/main` farkı 257 yol. Bu dalganın
  dışındaki yollar tabandan devralındı. Tek gözlem C92-001.
