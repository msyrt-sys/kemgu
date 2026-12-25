# Dalga 89 ilerleme günlüğü

24 Aralık 2026 23.17 TSİ. Taban codex/dalga86 (32937de5), görev 510d7bf4.
Kullanıcının paralel koşum eki gereği en çok iki QEMU. Seçici -j10
istediği için yerel MAKE sarmalayıcısı alt çağrıyı -j1 ile sınırlar,
yasak toplu hedefleri çalıştırmadan rc 77 döndürür. Tam takım yok.

## A · H6 · 23.17–23.27

- Başlangıçta calistir_arm_masa_eslik ve calistir_x86_masaustu_temel geçti.
  Uygulama ve ölçüm ayrıntıları [kabul tablosunda](codex89_kabul.md).
- calistir_arm_kabul89 ve calistir_x86_kabul89 geçti. Altışar uygulama,
  3+3 tam tur, sıfır atlama. ARM KVM ve x86 TCG. Eski ARM kapısı yeniden
  geçti. _dalga43-gop altı kip, önizleme iptali, zaman aşımı (1561 tık),
  yeniden açma, bozuk ayar geçti. calistir_kapi_kayit 821 farklı kapı.
- ayarlar_test.kem dogrula.sh yeşil. Kabul edilen yüksekliği 1442 yapınca
  derlenmiş test exit 29, geri yüklemede yeşil. İlk RAMFB deneyi ve bellek
  sınırı [bulgularda](codex89_bulgular.md).
- make test_secili TABAN=codex/dalga86 tam takımı seçti, engellendi.
  Kök Makefile açık liste kullandığından sadece 89-masaustu.mk include eklendi.

## B · H6 · 23.27–23.48

- calistir_arm_girdi89 geçti. İki komut yolu aynı oturum kaydına ulaştı.
  32 pencere, kapasite aşımı, 96 rastgele adım, 60,478 sn, 30.000 olay,
  akış denetimiyle kayıp 0, özel taşmada 64 ret. Önceki bir tekrarda üçüncü
  konuk ekran boyu denetiminde durdu. Hazır satırını hata çıktısına ekledim,
  sorun yeniden görülmedi. İlk ölçümlerdeki kayıplar bulgularda.
- sira89.py build/codegen 2000, pencere_test.kem ve pencere89_test.kem
  geçti. Sürükleme iptalini bozunca çıkış 5, geri yükleyince yeşil.
  x86 dalga43_surec.sh cokme, 10 ısınma ve 5 tekrar, 43.769 çerçeve sabit.
  calistir_x86_kabul89 üç kipte geçti. Alt+ok hareket, Alt+Shift+ok
  boyut, Alt+Tab odak, Tab seçim, Enter ve Alt+F4 kapama yolları eklendi.
  Altı uygulamanın bütün denetimlerinde iki yolun eşliği kanıtlanmadı.
- make test_secili TABAN=codex/dalga86 tam takım seçti ve engellendi.

## C · H6 · 23.44–01.52

- H6_KARE=1 SURE_DK=60 make -j1 calistir_x86_masaustu_temel, rc 0.
  İlk deneme 357. turda Görüntüleyici başlığında durdu. Sonraki koşu
  bağımsız olarak 1.286 tam tur. Bitişte 94.109 boş çerçeve ve kullanıcı
  yığını 0. Uygulama açılışlarında ve kapanışlarında piksel denetimi açık.
- İkinci tam saat, masa89_1s ile aynı dalga76.py --kip temel,
  H6_KAYIT=1 H6_KARE=1 SURE_DK=60. 1.326 tur, rc 0. Koşu başında
  yayımlanmamış olan Dalga 87 araçlarını 1d89feaa nesnesinden build
  altına okudum. Sonrasında origin/codex/dalga87 b8e975b3 içindeki
  kabul_turu.py ve kabul_egilim.py ile cmp bayt bayt aynı. Tekrar
  değerlendirme KISA. make test_secili TABAN=codex/dalga86 tam takım
  seçti, engellendi. [Ölçümler ve kullanım](codex89_bulgular.md).

## D · H5 ve H6 · 01.52–02.03

- akicilik89.py, dört yol × 20 örnek × iki ana sürüm, iki ara deney.
  [Dağılımlar ve geri alınan değişiklikler](codex89_bulgular.md).
  calistir_x86_akicilik89 son sürümde rc 0. Eski duzenle-buyuk-d48
  kaydetme ve 4 MiB + 1 ret deneyi, duzenle_indeks_test.kem geçti.
- make test_secili TABAN=codex/dalga86 tam takım seçti, engellendi.
  Kök dosyadaki tek include satırını da 76-masaustu.mk içine taşıdım.
  Uzun deney yalnız dayanıklılık sınıfında.

## E · Birleşim

- x86 kabulünün D sonrası üç kipi geçti. git fetch origin ardından git
  merge origin/main (2b0a4ccd), origin/codex/dalga85 (zaten içeride)
  ve origin/codex/dalga87 (b8e975b3) tamamlandı. Dalga 87'nin fiziksel
  ARM kontrol listesi ve Pi belgesi 89 kapsamına girmediği için ana
  daldaki halleri korundu. Haritalar kapanışta birlikte üretilecek.
- 63 dosya, kapsam dışı sıfır. calistir_kapi_kayit 831 kapı ve
  calistir_kabul_egilim 6 sınama geçti. Seçici tam takıma düştü,
  paralel koşum eki gereği engellendi.

## Ek havuz · 02.04–02.12

- calistir_x86_ek89 geçti. Dört imaj ve beş açılış. Büyük kopyada
  Esc, salt okunur ESP, dolu disk ve normal kopya. Bozuk, önceden
  yedekli ayar ve eksik dosya. FAT doğrulaması ve eski yedeğin
  korunması geçti. C89-001 en küçük örnek bulgularda.
- Birleşim sonrasında aynı build/codegen çıktısı için yinelenen yerel
  bağlamayı durdurdum. İlk bağlama tamamlanınca calistir_arm_kabul89
  üç kip ve calistir_arm_girdi89 tekrar geçti. 60,012 saniyede 30.000
  olay, iki kuyrukta da sıfır kayıp. Seçici aynı TABAN ile tam takımı
  seçti ve engellendi.
- Boş terminal satırı sınırı mevcut çizim bağlamında ilk kullanımda
  hesaplanıyor. Güvensiz blok sayacı 91'den tekrar 89'a indi. Tavan
  değişmedi. Yeni derleyiciyle 118 kaynak için 133 blok, denetim geçti.

## B · Ek doğrulama · 02.15–02.21

- İlk iki yolun yalnızca Ayarlar ve pencere düzeni için karşılaştırıldığını
  gördüm. RAMFB çubuğuna Görev düğmesi ekledim. Aç, Kaydet ve Ayrıntı
  satırlarında Tab ile alt çizgi, Enter ve fare aynı işleve ulaşıyor.
  İki ayrı konukta altı uygulamanın seçilen alanları, kaydedilen belge ve
  oturum kaydı aynı. Metin girişi her iki yolda klavyeden yapıldı.
- ARM ve x86 üçer kipte tekrar geçti. calistir_arm_masa_eslik ve
  dalga43_arm.sh geçti. test_secili yine tam takım istedi ve engellendi.
  Eşzamanlı derlemeler sırasında 30.000 olay kayıpsız ulaştı ancak
  61,582 sn, 60±0,5 sn sınırını aştı. Kapı doğru biçimde kırmızı oldu.

## Son denetim · 25 Aralık 2026

- git fetch origin ve üç merge yeniden denetlendi. origin/main,
  origin/codex/dalga85 ve origin/codex/dalga87 zaten dalın geçmişinde.
  510d7bf4 içindeki görev metni değişmedi. git diff --check origin/main
  temiz. git diff --name-only origin/main ile 66 yol, kapsam dışı sıfır.
- calistir_kapi_kayit 832 farklı kapı, calistir_chatgpt_kopru kart ve
  321 test, calistir_uretilenler 60 güncel dosya, sürücü alt Makefile
  lint uyarısız geçti. Haritalar bir kez üretildi, yalnız ikisi değişti.
  Son ARM düzenlemesinden sonra yeniden denetimde 0 dosya yenilendi.
- calistir_x86_ek89, calistir_x86_kabul89, calistir_x86_akicilik89 ve
  calistir_arm_kabul89 geçti. Yeni derleyiciyle akıcılık ölçümü önce ve
  sonra 20'şer örnekle tekrarlandı. Kaydırmadaki p95 artışı sürdü.
  Son 2.000 adımda 419 açma, 409 geçiş, 416 boyut, 400 kapama,
  356 taşıma. Her adımda z sırası, odak ve RAMFB bloğu doğrulandı.
- Paralel çalışma eki uyarınca test_tumu ailesi, test_surucu_genis ve
  test_dayaniklilik çalışmadı. Seçici her bölümde test_tumu istediği
  için alt çağrı engellendi. Bu doğrulama yeşil sayılmadı. Sekiz saatlik
  araç hazır. İki ayrı birer saatlik örnek uzun dönem kararı vermiyor.
- Son imajla tek başına `make -j1 -o calistir_kem_os_arm calistir_arm_girdi89`
  rc 0. 60,011 sn, 30.000 olay, en çok 27 bekleyen rapor, iki kuyrukta da
  sıfır kayıp. Taşma deneyi 64 ret ve ardından iki başarılı çift.
  Pencere karşılaştırması ve 96 adımlık kısa koşu geçti.
