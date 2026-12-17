# Codex Dalga 52 ilerleme kaydı

## 1. Kullanıcı ELF fizibilitesi

Spark'ta 73 kullanıcı programı sayıldı. Standart birleştirme yolunda
lexer'ın modül adı çakışması iki çağrıda da T024 ile durdu. Ayrı nesne
yolunda lexer ve birleşik sürücü dört kez derlendi. İki derleyici her
kaynak için aynı çözümlenmemiş sembolleri verdi. Standart birleştirme
yolu ile ayrı nesne yolu arasındaki derleme sonucu farkı, bu ölçümün
negatif denetimidir. [Sembol envanteri](dalga52_oz_barindirma.md)

## 2. x86_64 konukta `kemgu --token`

Mevcut lexer ayrı nesne olarak kullanıcı çalışma zamanına bağlandı.
`make -f tests/drivers/Makefile.drivers dalga52-token` iki QEMU koşusunda
`/ev/ornek.kem`, Türkçe tanımlayıcılı kaynak ve boş dosyanın dökümünü
konaktaki `build/codegen --token` ile bayt bayt karşılaştırdı. Eksik
dosya çıkış 1, geçersiz seçenek çıkış 2 verdi. Sekmeleri boşluğa çeviren
sarmal mutasyonu her iki derleyicide ilk karşılaştırmada reddedildi.
Lint geçti. Eski kapsam denetimine Claude'un sabit görev commit'i eklendi.
Ham kayıtlar `build/dalga52/02-*` altında.

## 3. x86_64 konukta ayrıştırma ve tip denetimi

Birleşik sürücüden yalnız çözümleme ve denetim girişleri bağlandı.
İki ELF de konak AST ve tanı dökümlerini eşledi. Geçerli kaynak,
Türkçe tanımlayıcı, kısa ondalık, sözdizimi hatası ve tip hatası
sınandı. Uzun ondalık kaynak iki ELF'te de çıkış 1 verdi. Konuk heap
üst noktası 332.240–660.320 bayt, süre bir veya iki tıktı.
[Ölçüm tablosu](dalga52_oz_barindirma.md)

## 4. Düzenleyicide F7

Kayıtlı `.kem` belgesinin ilk altı tanısı düzenleyicinin altında
gösteriliyor. Tanı satırı tıklanınca ilgili bayt sütununa gidiliyor.
İki derleyiciyle QMP piksel kâhini tip tanısını, tıklama sonrası imleci
ve geçerli kaynak için başarı durumunu doğruladı.
[QEMU ekranı](dalga52_ekranlar/04_denetle.png)

F7 yerine F8'i dinleyen deneme sürümü her iki derleyicide piksel
kâhinindeki T020 satırında zaman aşımına uğradı.

## 5. USB yedekleme

Dalga 41 ZIP yolu üzerine dizin seçimi, zaman damgası/boyut/SHA-256
bilgi kaydı, artımlı kip, CRC doğrulamalı liste ve seçili geri yükleme
eklendi. Değişen dosyaların üstüne yazmak açık `--degistir` seçeneği
gerektirir. Var olan 64 KiB ZIP sınırı sürdü.

İki derleyicide Python `zipfile` ve bağımsız FAT okuyucusu, aynı boyut
ve zaman damgasında değişen dosyayı artıma alınmış, sabit dosyayı
artım dışında buldu. Her iki derleyicide SHA-256'yı karşılaştırmadan
çıkaran sürüm artımlı geri yüklemede hata verdi. Dalga 49 yöntemiyle
ilk veri yazımı diske boşaltıldıktan sonra QEMU durduruldu. Yarım ZIP
FAT dizininde yayımlanmadı ve yeniden açılışta listelenemedi. Dalga 41
yedek kapısı ve lint de geçti. Ham kayıtlar `build/dalga52/05-*`.

Geniş `test-drivers` hedefi, kapsam dışında bırakılan Dalga 44–46
bağımlılıkları fark edilince durduruldu. Yedek, düzenleyici ve araç
kapıları ayrı olarak çalıştırıldı.

## Ara tam takım 5

İlk koşuda `calistir_kapi_yuzey`, kullanıcı ELF hattına eklenen
self-host kaynak bağımlılıklarının yüzey haritasına yansımadığını
bildirdi. Harita kendi üreteciyle yenilendi ve ilgili kapı geçti.

Aynı koşumun `calistir_baremetal_diff` kapısı, çekirdek çalışma
zamanı dizininde duran kullanıcı ELF yardımcılarını sınıflandıramadı.
Dosya, mevcut x86_64 kullanıcı çalışma zamanı dizinine taşındı.

İlk tam takım 24 dk 14 sn sürdü ve çıkış 2 verdi. 262 kapı geçti,
dört kapı kırmızıydı. Ham kayıtlar `build/dalga52/tam-05/`.

- Yüzey haritası yenilendi. Kendi kapısı geçti.
- Kullanıcı ELF çalışma zamanı taşındı. Bare-metal parite kapısı
  42/42 geçti.
- Kabuk self-host derlemesi 280.240 KiB tepe RSS ile 280.000 KiB
  sınırını aştı. Yedek ve ZIP ağacı aynı yordamı kullanınca tepe RSS
  267.548 KiB'a düştü. Tavan aynı değerle geçti. Eski ve yeni yedek
  kapıları, iki derleyicide SHA-256 mutasyonu ve ARM çekirdek kapıları
  doğrulandı.
- MBR matrisi ELF yardımcı dosyası düzenlenirken geçici bir Python
  sözdizimi hatası gördü. Yardımcı dosya kararlı durumda ayrıştırıldı.
  MBR kapısı üç bağımsız koşumla tekrar doğrulanıyor.

MBR matrisinin üç bağımsız tekrarı geçti. Spark'taki ikinci tam takım
çıkış 0 verdi. 265 kapı geçti, 22 dk 3 sn sürdü. Boşta geçici dizin
sayısı başlangıçta ve sonda sıfırdı. Paralel koşumda kabuk için
self-host tepe RSS 267.976 KiB ölçüldü. Ham kayıtlar
`build/dalga52/tam-05-tekrar/`.

## 6. RTC ile zamanlanmış yedek

- `yedek_zamanla gunluk|haftalik` ilk RTC zamanını, hedef FAT birim
  seri numarasını ve hedef dizini `/ayarlar/yedek.cfg` içinde saklar.
  Aynı dönem için tarih damgalı tek ZIP oluşturulur. Takvim yeniden
  açılışta okunur ve eşleşen USB takıldığında bekleyen yedek başlar.
- Tamamlanma sayacı masaüstünde bildirim ve bildirim geçmişini besler.
  Günlük ve haftalık kapılar iki derleyicide de yanlış USB ile beklemeyi,
  sekiz gün sonra doğru USB takıldığında günlük ve haftalık dönemleri,
  bildirimin piksellerini ve konaktan ZIP'in baytlarını denetledi. Örnek `dalga52_ekranlar/06_yedek.png`.
- FAT'ın `SISTEM` ve `KAYIT` kısa adları yedek kapsamı dışında
  tutulur. ZIP CRC denetimi sırasında açılan üyeler geri yüklemede
  yeniden kullanılır. Artımlı yedek, geri yükleme ve güç kesintisi
  kapısı iki derleyicide geçti.
- Birim seri numarası eşleşmesi kaldırılınca iki derleyicide de yanlış
  USB'ye yedek yazıldı ve negatif kapı kırmızı oldu.
- Derleme ölçümünde büyük bağımlılıklar sona alındı. Öz derleyici tepe
  RSS değeri 278.712 KiB, mevcut tavan 280.000 KiB. Sürücü lint,
  kapı-yüzey haritası ve sistem çağrısı ABI denetimi geçti.
  Ham kayıtlar `build/dalga52/06-*`.

## 7. Kabuk betiğiyle dosya listesi işleme

- Var olan `.ks` yürütücüsü değişken, `eğer/değilse`, `iken`,
  `için`, işlev, çıkış kodu, boru ve yönlendirmeyi birlikte çalıştırdı.
  `calistir_bm_x86_boru` kapısına iki dosyayı belirtilen sırada sayan ve
  aradaki eksik dosya için `değilse` koluna giren birleşik senaryo eklendi.
  `<`, `|` ve `>>` çıktısı konakta FAT'tan okunarak karşılaştırıldı.
- Ayrı betikte `dön 7` sonraki satırın çalışmasını önledi. İki derleyici
  aynı tanıyı ve `$?=7` sonucunu verdi. Dönüş kodu sıfıra sabitlenince
  iki derleyicide de beklenmeyen satır çalıştı ve kapı kırıldı.
- Birleşik örneğin çekirdek tahsis farkı C ile 1.442.848, öz derleyiciyle
  1.705.184 bayt. Ham kayıtlar `build/dalga52/07-*`.

## 8. Kullanıcının başlangıç betiği ve bildirimi

- Kimlik doğrulaması tamamlandıktan sonra `.baslangic` kullanıcının ev
  dizininden kendi UID/GID'siyle yürütülür. Eksik dosya oturumu engellemez.
  `bildir` komutu son metni aynı kullanıcının masaüstüne geçirir.
  Masaüstü bildirimi gösterir ve bildirim geçmişine ekler.
- Kâhin yanlış parola ile betiğin çalışmadığını, doğru parola ile
  UID/GID değerlerini ve bildirim piksellerini, diğer hesaba geçildiğinde
  eski bildirimin taşınmadığını iki derleyiciyle doğruladı. Örnek
  `dalga52_ekranlar/08_baslangic.png`.
- Başlangıç dosyasının yolunu değiştiren mutasyonda başarılı girişten
  sonra betik işareti kayboldu. ABI, kılavuz lint ve derleme ölçümü geçti.
  Öz derleyici tepe RSS değeri 278.464 KiB. Ham kayıtlar
  `build/dalga52/08-*`.

## 9. Betik izi ve fiziksel hata satırı

- Mevcut `calistir -x` yürütülen komutları kaynak satırlarıyla yazar.
  İç içe iki betikte iz dış dosyanın 5. satırında iç betiğe geçti.
  Hata tanısı iç dosyanın 4. satırını gösterdi. Satır içi komutlar,
  CRLF ve ilk hatada durma senaryoları da geçti.
- Burada belge gövdesi çalıştırılan komut gibi izlenmedi. Sonraki
  komutlar fiziksel 4. ve 5. satırları korudu. Kapı iki derleyicide
  yeşil, iz satırı bir artırılan mutasyon iki derleyicide kırmızıydı.
  Ham kayıtlar `build/dalga52/09-*`.

## 10. Super ile masaüstü araması

- Tek başına Super, mevcut Dosya arama penceresinin masaüstü arama
  kipini açar. Aynı sorgu uygulama adlarını, ayar başlıklarını ve
  `/ev` dosya adlarını tarar. Sonuç seçimi uygulamayı, Ayarlar
  penceresini veya ilgili belgeyi açar.
- Kâhin Super+V, sonuçsuz sorgu, Hesap makinesi ve aynı sorguda
  Ayarlar ile belge sonuçlarını ayrı ayrı piksellerden doğruladı.
  Örnek `dalga52_ekranlar/10_arama.png`. Ham kayıtlar
  `build/dalga52/10-*`.
- Tek Super koşulu ters çevrilince iki derleyicide de arama penceresi
  açılmadı ve piksel kâhini kırmızı oldu. Eski Dosya arama kapısı
  385 dosya, Türkçe harf eşleştirme ve blok sınırıyla iki derleyicide
  geçti. Kullanıcı kılavuzu, yardım ve kapı-yüzey denetimi yeşil.

## Ara tam takım 10

- Spark'ta `make -k -j10 --output-sync=target test_tumu_olcum` çıkış
  kodu 0 verdi. Süre 22 dk 28 sn. Zaman raporunda 264 kapı yer aldı;
  `test_tumu` üst hedefi de geçti. Geçici dizin sayısı önce ve sonra 0.
- Öz derleyicinin x86 kabuk tepe RSS değeri 278.484 KiB. Birleşik
  kabuk betiği kâhini iki derleyicide, kullanıcı ELF'leri ve önyükleme
  kapıları iki mimaride geçti. Ham kayıtlar `build/dalga52/tam-10/`.

## 11. Son kullanılan dosyalar

- Dosyalar ve Düzenle içinde `Ctrl+Shift+O` oturumun son 12 dosyasını
  açar. Yeniden açılan dosya tek kayıt olarak listenin başına çıkar.
  Listeden açma mevcut belgeyi değiştirmeden yeni pencere kullanır.
- İki derleyicide boş liste, Düzenle'de kayda giren dosyaların
  Dosyalar'da görünmesi ve listeden açma piksellerle doğrulandı.
  Örnek `dalga52_ekranlar/11_son_dosyalar.png`.
- Yeniden açılan kaydın sırasını koruyan mutasyon her iki derleyicide
  beklenen üst satırı bozdu. Ham kayıtlar `build/dalga52/11-*`.

## 12. Ekran görüntüsünü panodan yapıştırma

- Başarıyla kaydedilen son PNG panoda açık bir okuma akışıyla tutulur.
  Dosyalar'da `Ctrl+V` aynı baytları hedef dizinde ilk boş
  `ekran_NNN.png` adına yazar. Metin kopyalanınca görüntü panosu bırakılır.
- Boş pano, mevcut hedefi koruma ve aynı içeriği iki kez yapıştırma
  iki derleyicide denetlendi. Konak kâhini iki kopyayı kaynak PNG ile
  bayt bayt, kaynak kareyi de QMP görüntüsüyle piksel piksel karşılaştırdı.
  Örnek `dalga52_ekranlar/12_png_pano.png`.
- Pano okuma akışının yayımlanmadığı mutasyon iki derleyicide de
  yapıştırma sonucunu bozdu. Dalga 45 görüntü alma ve pano geçmişi
  kapıları geçti. Ham kayıtlar `build/dalga52/12-*`.

## 13. ARM64 konukta sözcük çözümleme

- Özgün lexer, ayrı Model B kullanıcı ELF'i olarak üretildi. ARM64
  MiniFS ve seri çıktı SVC'leriyle ASCII, Türkçe ve boş kaynak
  konakla bayt bayt eşleşti. Eksik dosya ve geçersiz kip, sırasıyla
  1 ve 2 çıkış değeri verdi.
- İki derleyici hem KVM hem TCG'de geçti. Tab ayırıcılarını boşluğa
  çeviren mutasyon iki derleyicide çıktı farkı verdi. Kâhin mevcut
  ARM kapısına eklendi. Konuk ELF'i diskteki Model B yuvasından
  başlatıldı. Ham kayıtlar `build/dalga52/13-*`.

## 14. Kullanım kılavuzu

- Konuk ELF'inin üretimi ve yerleşimi, üç kaynak aracı komutu,
  düzenleyici F7 denetimi ve ARM64 MiniFS sınırı belgelendi.
- Temel ve artımlı yedek ile seçili geri yükleme aynı örnek dizinde
  gösterildi. Betik izleme bölümüne iç betiğin fiziksel hata satırı
  ve çıkış kodu eklendi. Gömülü kılavuz kaynak Markdown'dan üretildi.
- Doğrulayıcı 196 örneği, 514 komut satırını ve 160 kâhini eşleştirdi.
  Konuk aracı örneğindeki kipi geçersiz bir seçeneğe çevirmek
  doğrulayıcıyı kırmızı yaptı. Lint geçti.

## 15. Konuk araçlarının süre ölçümü

- 53 B ve 5.412 B kaynaklar için `--token` ve `--parse`
  sürelerinin üç koşumluk medyanları kaydedildi. Orta kaynakta
  konuk token medyanı 610–620 ms, ayrıştırma 100 ms. Konak
  medyanları sırasıyla 2,559–2,582 ms ve 2,027–3,027 ms.
  Tablo `dalga52_oz_barindirma.md` içinde.
- Ölçüm kipi token ve AST çıktılarını konakla bayt bayt karşılaştırdı.
  Bellek ölçümünü sıfıra sabitleyen mutasyon iki derleyicide reddedildi.
  Ham kayıtlar `build/dalga52/15-*`.

## Ara tam takım 15

- Spark'ta `make -k -j10 --output-sync=target test_tumu_olcum` çıkış
  kodu 0 verdi. Süre 22 dk 28 sn. 264 kapı ve `test_tumu` geçti.
  Geçici dizin sayısı başlangıçta ve sonda 0.
- Öz derleyicinin x86 kabuk tepe RSS değeri 278.624 KiB. ARM64 token
  eşitliği iki derleyiciyle KVM'de doğrulandı. `calistir_kem_os_arm_ag`
  kapısının süresi yeni konuk koşuları da dâhil 61,232 sn oldu.
  Ham kayıtlar `build/dalga52/tam-15/`.

## 16. Dalga 51 doğrulamaları ve HLT eşiği

- ARM64 EFI'nin 128 MiB bellek çakışması iki derleyicide aynı aralıklarda
  görüldü, 256 MiB kalıcı B ve A'ya geri dönüş geçti. ACPI kapısı iki
  derleyicide TCG için HLT geri dönüşünü doğruladı. Yük altında ARM SMP
  ilerlemesi ve asal eleği yeniden ölçüldü. [Bulgular](codex52_bulgular.md)
- `python3 tests/qemu/dalga48_yuk.py hlt --cpu 16 17 --tur 2`
  iki konak CPU'sunda %100 meşguliyet kaydetti. İki derleyicinin iki
  turunda da BSP 51/52 (%98,1), üç AP 52/52 HLT örneği verdi.
  Yüksüz koşuda en düşük sonuç 48/52 (%92,3). Yeni taban %90 ve
  örnek sayısı pozitif olmalı. Bu değer kısa tık ölçümünde 14 örneğin
  birinin HLT dışında kalmasına izin veriyor.
- Örneklerin iki beşte birini etkin gösteren mutasyon eski %50
  denetiminden geçecek kadar HLT örneği üretti. Yeni kapı bunu
  iki derleyicide reddetti. Ham kayıtlar `build/dalga52/16/`.
- Yeni eşikle aynı yükte C 49/52, self-host 51/52 BSP örneği verdi;
  üç AP yine 52/52 idi. `dalga51-tik` 14/14 ve 13/14 BSP örneğiyle
  geçti. Lint uyarısız tamamlandı.

## 17. Ardışık teslim takımları

Spark'ta `9ac5e9c3` üzerinde iki tam takım sırayla koştu.
İkisinde de `make -k -j10 --output-sync=target test_tumu_olcum`
çıkış kodu 0 verdi. Her koşumda 264 kapı ve `test_tumu` geçti.
Geçici dizin sayısı her koşumun başında ve sonunda sıfırdı.

| Takım | Süre | Ham kayıt |
| --- | ---: | --- |
| 1 | 21 dk 54 sn | `build/dalga52/tam-final-1/` |
| 2 | 21 dk 52 sn | `build/dalga52/tam-final-2/` |

Bu iki koşumun ardından ek havuza geçildi.

## Ek 1. Konuk kaynak örnekleri ve yeni belge şablonu

- `kemgu.elf --ornekler /ev/ornekler` temel program ve sayaç
  örneğini konukta oluşturuyor. İki derleyicide seri ve FAT kâhinleri
  örnekleri, eksik üst dizin hatasını ve kullanıcının değiştirdiği
  dosyanın yeniden çalıştırmada korunduğunu doğruladı.
- Düzenle'de `Ctrl+Shift+N` yeni şablonu açıyor. Değiştirilmiş
  belge açıkken uyarı gösteriliyor. Kayıt sonrası diskteki şablon
  baytları iki derleyicide doğrulandı. Kısayolu M'ye taşıyan iki
  mutasyon şablon pikselini üretmedi. Kılavuz ve lint geçti.
  [QEMU ekranı](dalga52_ekranlar/18_sablon.png)

## Ek 2. Yedek sıkıştırma ve süre raporu

- `yedekle --deflate` seçili ve artımlı ZIP'e mevcut Deflate
  yazıcısını uyguluyor. Eşitleme tamamlanınca giriş ve ZIP baytları,
  ZIP'in yüzdesi ve süre yazılıyor. 64 KiB arşiv sınırı korundu.
- Python `zipfile` ve FAT kâhinleri iki derleyicide 5.551 bayt girişten
  680 bayt ZIP ve %12 oran okudu. Süre C'de 38.834 µs, self-host'ta
  44.693 µs oldu. Küçük artımda başlıklarla 215 bayttan 720 bayt
  oluştu, rapor %334 verdi. Her iki arşiv için CRC, geri yükleme
  ve içerik denetimleri geçti.
- Deflate seçeneğini ZIP yazıcısında devre dışı bırakan iki mutasyon
  reddedildi. Kesinti, eski yedek ve RTC yedek kapıları geçti.
  Derleme belleği kapısında self-host tepe RSS 278.960 KiB oldu.
  Kılavuz, yardım ve lint geçti. Ham kayıtlar `build/dalga52/ek2/`.

## Ek 3. Betik işlevlerinde Tab tamamlama

- Kabuğun mevcut işlev adayları kullanıldı. Yeni kâhin `calistir`
  bitince geçici işlevin istemde bulunmadığını, `kaynak` sonrasında
  iki adayın listelendiğini ve ortak önekin tamamlandığını doğruladı.
  İmleç komut adındayken tek aday argümanları korudu.
- `make -f tests/drivers/Makefile.drivers dalga52-betik-tab` iki
  derleyicide geçti. İşlev adaylarını çıkaran mutasyon iki
  derleyicide aday listesi denetiminde reddedildi. Kılavuz,
  gömülü yardım ve lint geçti. Ham kayıtlar `build/dalga52/ek3/`.

## Eklerden sonra tam takım

Spark'ta ek havuzun son commit'i `d138f987` ile
`make -k -j10 --output-sync=target test_tumu_olcum` 22 dk 57 sn
sürdü ve çıkış kodu 0 verdi. 264 kapı ve `test_tumu` geçti.
Geçici dizin sayısı önce ve sonra sıfırdı. Self-host kabuk
derlemesi 278.968 KiB tepe RSS ile 280.000 KiB tavanının
altında kaldı. Ham kayıtlar `build/dalga52/tam-final-ek/`.
