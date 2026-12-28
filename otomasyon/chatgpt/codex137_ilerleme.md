# Dalga 137 · ilk gün kılavuzu

14 sayfalık kılavuz komut satırı deneyimi olmayan okurla ilk nottan kapanışa gidiyor.
Yedi adım gerçek tuşlarla ve ekran görüntüleriyle doğrulandı.
Masaüstünde eksik kalan yedi işlem için [bulgulara](codex137_bulgular.md) bak.

## Başlangıç

28 Aralık, 22.54 · Temiz taban `275a7aa0`, dal `codex/dalga137`. ARM64 konakta
x86_64 konuk, tek QEMU, seri make. Yalnız build altındaki geçici imajlar.
Tam takım ve uzak işlemler yok. Seçimi çalıştırmadan önce tabana göre
`python3 -B tools/kapi/kapi_secici.py --taban 275a7aa0` ile kontrol ettim.

## A · 23.02

- Aynı adlı dosyayı hem /ev hem /ram altında ikinci kez yazdım. İlk içerik
  korundu. FAT32 ve RAM hata metinleri farklı. Seri örneğe ikinci yazmayı ekledim.
- Kurulu konukta iki kilit tuşuyla da kilitledim ve örnek hesapla geri döndüm.
  US ardından Ctrl+Boşluk ile “iş” yazdım. Ctrl+Alt+Boşluk ile US, TR-F,
  TR-Q etiketlerini okudum. Masaüstünde F7 çöp, F4 klasör. Tam ekranda F7
  sonrasında FAT dizini ve cd başarılı. Pencereli bağımsız kip kaynak incelemesi.
- Tek komut ve girdi tablolarını teknik başvuruda tuttum. Sürücü belgesindeki
  ikinci uygulama listesini bağlantıyla değiştirdim. Dalga 27 örnek, yardım
  ve belge iddiaları geçti. Soğuk taban calistir_kilavuz 35 yanıtı eşleştirdi,
  218,9 sn duvar / 192,3 sn işlemci ile eski 180 sn sınırını aştı.
- `make -j1 test_secili TABAN=275a7aa0` belge bağlantılarını geçti,
  calistir_uretilenler altı bayat çıktı bildirdi. Türevler son ayrı commit
  için bekliyor. Yeni kapı dosyalarını eklerken eşlenmeyen yolun tam takım
  seçtiğini gördüm. Harita parçasını bu nedenle erkenden ekledim.

## B2 · 23.04

İlk gün sayfasını teknik başvurudan ve seri oturum ekinden ayırdım.
README ve kurulumdan doğrudan bağlantı verdim. Eski başvuru yolu
konuk dizini ve kabuk yardımının kaynağı olarak kaldı. 137 belge
envanteri ve bağlantılar geçti. İlk sayfa provasındaki USB imajında
Terminal 1, Düzenle, Kaydet: ve Kaydedildi pikselleri ile dosya okuması geçti.

## B3 · 23.07

14 sayfa, en uzunu 174 sözcük. Altı uygulamada ekran kesitleri, ayrı
hesap, ağ, saklama, ayarlar ve kapanış adımları, altı sorun. Türkçe
büyük İ ile başlayan iki bağlantı ilk kontrolde düştü. Çapaları
düzeltince 137 belgenin bağlantıları geçti. Donanıma yazılmadı.

## B4 · 23.09

Küçük USB'de 7/7 adım. Açılış, seçili menü satırı, başlıklar, yazı,
kayıt alanı, bildirim, kabuğa dönüş, notun bağımsız okuması ve temiz
kapanış geçti. Yerel derleme denemelerinin tümü 10 GB üstünde başlatıldı.
B sonunda aynı test_secili altı bekleyen türevde durdu.

## C · 23.11

Yedi bulgu, her biri için bugünkü yol ve küçük öneri. Gerçek tuşlarla
iki klasör arasında Ctrl+C ve Ctrl+V sonrası boş hedefi FAT üzerinden
doğruladım. F5 sonrası kopyayı okudum. UTC farkı +180, süreç seçimi
ve Kapat sonrası çalışan kabuk geçti. C sonunda test_secili aynı altı
türevde durdu. Kaynak ve konuk deneyi ayrımı bulgularda.

## D6 · 23.18

- Tek başvuru kaynağı `belgeler/KEMGU_OS_Kullanici_Kilavuzu.md` içindeki
  komut ve masaüstü tabloları. Kullanıcı metnini düzenlemek için
  `tests/drivers/kilavuz137/ilk_gun.md.in` içindeki anlatımı değiştir,
  sonra `python3 -B tests/drivers/kilavuz137/belge.py --yaz` çalıştır.
  Başvurudaki tablolara dokunduysan `make -j1 uretilenler_yenile` ile
  konuk dizinini, yardım metinlerini ve hazır listeleri de yenile.
- `make -j1 -f Makefile -f tests/drivers/mk/137-kilavuz.mk calistir_kilavuz137`
  iki ardışık x86_64 oturumuyla 122,2 sn sürdü. Küçük USB ve geçici
  kurulu disk kullanıldı. Ağ kartı yok. Kök tarif sabit olduğu için
  hedefe ayrıca calistir_x86_surucu_seri alt yapımı üzerinden ulaşılıyor.
- 14 sayfa, 178 komutluk başvuru, kılavuzda 34 ayrı tuş veya birleşim,
  9 ad ve 32 ileti. Tuşların işlevleri ve kaynak kodundaki karşılıkları
  denetleniyor. Ortak anlatım denetimi bağlantıları ve noktalama
  işaretlerini ayıklayıp art arda 12 aynı sözcüğü arıyor. Farklı
  cümlelerle aynı konunun tekrarlanması için ayrıca okuma gerekiyor.
- 12/12 bozma beklenen nedenle reddedildi. Olmayan tuş, menü ve ileti,
  teknik terim, başlık, F7 yerine F4, yanlış ok sayısı, kayıt yolu,
  silinen kaynak iletisi, değişen tuş kodu, başvuruda F7 ile F8'in yer
  değiştirmesi ve başvurudan alınan paragraf. İlk yineleme örneği
  terim denetimine takıldı. Yinelemeyi tek başına sınamak
  için teknik terimsiz paragraf kullandım.

## D7 · Teslim denetimleri

- `make -j1 -f tests/drivers/Makefile.drivers lint` geçti. Aynı alt dosyayla
  calistir_dalga29_kilavuz ve dalga44-kilavuz, ortak calistir_dalga28_kilavuz
  ile geçti. Üretici 65 dosyadan altısını yeniledi, ikinci okumada fark sıfır.
- Haritalar arasında önceden bayat olan sürücü ve yüzey kayıtları da var.
  `test/ornekler/kem_os_kilavuz_indeks.kem` konuk kılavuzunun üretilen
  konum ve sağlama toplamı dizini. Altı çıktı son ayrı commit için ayrıldı.
- D sonunda `make -j1 test_secili TABAN=275a7aa0` 14 hedef seçti.
  calistir_bm_x86_belge15 sekiz örnek, 178 yardım yanıtı ve 30 konuyu
  geçti. calistir_chatgpt_kopru dil kartı ve 322 testi geçti.
  calistir_kapi_kapsam 631/631, calistir_kapi_kayit 943 kapı,
  calistir_kapi_secici, calistir_kapi_yuzey, calistir_belge_baglari ve
  calistir_belge_kapisi geçti. calistir_kilavuz 36 komut ve yanıtı
  105,1 sn duvar, 58,2 sn işlemci süresinde eşleştirdi. Kitap geçti.
- 23.50 · Yerel temiz kurulumda ilk program ve ARM64 oturumu geçti.
  x86_64 seri örneklerinden önce kısayol dizininin eski sürümü bulundu.
  Nedeni kurulumun yalnız son commit'i kopyalaması. Güncel türevler o
  sırada çalışma ağacındaydı. Temiz kurulum tekrarı için altı türevin
  tek commit'te yer alması gerekiyor.
- 29 Aralık, 00.03 · Sürücü alt dosyasıyla dalga45-masa-yardim ve
  dalga43-kilavuz geçti. İkincisi dalga42-kilavuz, ARM64 masaüstü,
  ayarlar, ekran kipleri, oturum, çöp, yerel tarayıcı, galeri, görev,
  arama, etkiler, kısayol, bildirim ve kilidi çalıştırdı.
- `make -j1 -f Makefile -f tests/drivers/mk/97-belge.mk belge97 yedi97`
  geçti. Teknik başvurunun yedi adımı da çalıştı, 33,1 sn.

## Son koşum · 29 Aralık, 00.03–00.33

- Türev commit'i `535b62b0` ardından `KEMGU_ELF_ONBELLEK=1 make -j1 test_secili TABAN=275a7aa0`
  14 hedefin 13'ünü geçti. Son hedef calistir_x86_surucu_seri içindeki
  calistir_girdi98, L013 metni nedeniyle başarısız. Çıkış 2.
  [C137-008](codex137_bulgular.md#c137-008--dalga-98-ve-l013-tanı-metni)
  tek başına da tekrarlandı. Derleyiciye veya eski teste dokunulmadı.
- Bu hedefte calistir_kilavuz137 37,0 sn, 12/12 sabotaj, Başlarken
  7/7 ve kurulu oturum geçti. Kesintiden sonra kalan seri tarifi
  `make -j1 -f Makefile -f tests/drivers/Makefile.drivers _calistir_seri_qmp`
  ile ayrıca geçti. FTDI iki yön, UTF-8, boş okuma ve hatalı komut sınandı.
- Eski calistir_kilavuz 103,4 sn, 36/36. Belge, köprü ve kayıt kapıları
  yeniden geçti. Temiz Linux kopyası 42, 21 ve dil sunucusunu doğruladı.
  ARM64 masaüstü ve PSCI, x86_64 iki masaüstü, 79 seri örnek ve 178
  komut yanıtı ile S5 kapanışı geçti. calistir_kurulum_qemu ARM64,
  x86_64 USB ve sanal PXE açılışlarını doğruladı.
- Kapsam denetimi `git diff --name-only 275a7aa0` ile 21 dosya, kapsam
  dışı sıfır. Tam takım çalıştırılmadı. Görev dosyasında ayrıca ek havuz
  belirtilmemiş. Son kayıt yalnız ilerleme ve bulgular içindir.
