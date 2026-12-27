# Dalga 108 çalışma günlüğü

27 Aralık 2026, İstanbul. Başlangıç 11.43, görev a38e78d6, taban
`origin/entegre/107` (703ff5be). Ölçümde başka ağaç kullanılmadı.
Sınır her komuta 8 GiB, QEMU bütçesi üç konuk. Deney diskleri
`build/` altında, istemci bağlantıları yalnızca 127.0.0.1 üzerinde.

- 11.49 · G191 için görev anındaki ağacın `build/g` kopyasında tekil
  hedeflerin ölçümü başladı. Hedef başına 900 saniye, toplam beş saat.
- A · Değişikliklerden önce `calistir_pxe107` ve `calistir_kem_os_arm` geçti.
  12.02'de 1024×768 saat denemesi başladı. 12.08'de 1920×1080, 12.11'de
  1024×768 kesinti denemesi geçti. Her birinde 39 kontrol ve iki aygıtta
  sıfır yazma. İkinci denemede kopyalanmış dosya okunurken hat kesildi.
- B · 1 ve 4 vCPU üzerinde eski çekirdekte zincir, soket, ekran ve ortam
  kırmızı, paket yeşil. Onarımdan sonra her mimari ayarında beş senaryo
  yeşil. 12.13'te `make -j1 calistir_arm_surec108` ile 200'er zincir tekrarlandı.
- D · 12.10'da eski, 12.12'de yeni aktarım yolundan 20'şer açılış. PID
  sonrası ortanca 376,18 ms'den 143,27 ms'ye düştü.
- E · 12.12'de dar PATH ile altı hedef de ATLANDI bildirdi.
  `calistir_kapi_kayit` ve `calistir_kapi_butcesi` geçti.
- 12.14 · `calistir_arm_sabotaj108` ve `calistir_sabotaj108` geçti.
  ARM'de beş karşı örnek, x86'da iki çözünürlükte özet farkı, 32 KiB'ye
  dönüş, eksik dakika, saat, panik ve yapay sızıntı yakalandı.
- 12.16 · `calistir_masa108` iki çözünürlükte 114,08 sn. Aynı çalışmada
  iç disk ve USB için 5 ve 28 okuma, ikisinde de sıfır yazma.
  ARM süreç kapısının aynı çekirdekteki 1 ve 4 vCPU süreleri 9,85 ve
  13,72 sn. Ortak derleme önkoşulları hariç toplam üç dakikanın altında.
- 12.17 · `lint108 calistir_belge_baglari calistir_kilavuz` geçti. Kılavuzda
  QEMU çıktısı doğrulanan 35 komut var.
- 12.49 · A, B ve D değişikliklerinin birikimli `make test_secili TABAN=origin/entegre/107`
  koşumu 23 hedef seçti. Seçicinin iç make çağrısı yerel sarmalayıcı
  ile -j1'e indirildi. Tek hata üretilmiş kapı tablosu ve yüzey haritasının
  eski kalması (rc 2). Buna bağlı belge15 ve kapı seçici çalışmadı. Üretim
  kapanışa bırakıldı. Masaüstü, ARM, 104 oturum ve ayarlar, 107 piksel,
  gecikme, PXE ve köprü geçti. Şemsiye takım çağrılmadı.
- 12.49 · `dalga41-ayarlar` düzeltmeden sonra geçti. Özgün bozuk
  yapılandırma yedekte, yeni yapılandırmada tek klavye satırı var.
- 12.53 · `calistir_arm_surec103 calistir_arm_masa103 calistir_ag104
  calistir_betik105 calistir_ag105 calistir_arm_smp105 olcum104_iki_mimari`
  aynı sırayla -j1 ve rc 0. G191 için ikinci çalışma dizini listenin
  sonundan başladı. İki çalışan aynı beş saatlik sınırı kullanıyor.
- 13.03 · İlk 60 dakika 1024×768 yeşil. Sınanan 60 dakikanın her
  birinde yığın 8.278.336 bayt, serbest çerçeve 93.900, FD ve soket
  sıfır. Yapay sızıntı kırmızı. Bellek önbelleğini de içeren sürümün
  saatlik tekrarı iki konuk isteyen 66 ve 69 kapılarından sonra başladı.
- 13.14 · 61–63 okuyucusunda Alt+Sol hareketinin pencere taşıma ile
  çakıştığı görüldü. Yeni masaüstü ELF'i x86_64 ve aarch64 için derlendi.
- 13.28 · `dalga42-saglamlik` 900 sn sınırında rc 124. Son bellek satırı
  877,5 sn ve 3161 girdi. 30 dakikalık kapı kısaltılmadı.
- 13.32 · Masaüstü Ctrl+C davranışı ayrıldı. Yerel işlemde SONLANDIR,
  SSH komutunda ham girdi, seçim varsa pano. İki mimaride derleme geçti.
- 13.35 · `dalga43-envanter` ölçüm kopyasında başlangıçtaki ana dal
  referansı eklenince 22 mutasyon ve ekran örneği ile geçti.
- 13.45 · `dalga56-oz` ilk sessiz aşamada 88,5 vCPU saniyesini aştı.
  43 tarayıcıdaki Alt+Sağ, iki üst kapıyı da etkiledi.
- 14.08 · `calistir_saat108` ikinci 60 dakikayı geçti. Yığın 9.851.216,
  boş çerçeve 93.899, FD ve soket 0. Newey–West eğimi dört alanda
  sıfır ve yapay sızıntı kırmızı. 120 dakikalık ham ölçüm özetleri
  [dakika tablosunda](codex108_dakika.tsv). G191 228 kapıya ulaştı.
- 14.08–14.27 · Tekil geçişler `dalga63-okuyucu`, `dalga62-qemu`
  (düzen, etkileşim, belge), `dalga61-qemu`, `dalga60-masa`, `dalga42-ssh`,
  `dalga43-etki-olcum` ve `dalga43-tarayici`. `dalga44-ekran` ilk tekrarda
  tek konuk kilidi yüzünden iki derleyiciden birinde QMP'ye ulaşamadı.
  `calistir_arm_sabotaj108 calistir_sabotaj108 calistir_gecikme107 calistir_masa108`
  birlikte rc 0. Son satır, Alt+Sol ve uzak Ctrl+C bozması yakalandı.
  Yedi görüntü korundu. Üç turluk ortanca 107,085 ms.
- 14.39 · G191 bitti. 11.49.09–14.39.55 arasında iki çalışan,
  320 benzersiz kapı, 300 rc 0, 19 rc 2, bir rc 124. Çalışanlardan
  biri ötekinin ayırdığı `dalga48-bekci` kapısına ulaşınca yinelenen
  işlem durduruldu. Tekil kayıt kümesinde eksik veya çift satır yok.
- 14.42 · `calistir_arm_masa103 calistir_betik105 calistir_arm_sabotaj103
  calistir_arm_sabotaj104 calistir_arm_sabotaj105 calistir_sabotaj107` geçti.
  İki konuk için yer ayrılınca `dalga73-hat` geçti.
- 14.43–14.46 · `dalga52-yedek` kesinti ve yeniden açılış dahil,
  `dalga44-ekran` iki derleyiciyle, `dalga46-arm-tani` kayıt, erken
  durma, VirtIO ve durdurma mutasyonu ile geçti. `dalga56-oz` aynı
  88,5 vCPU saniyesinde ikinci kez durdu.
- 14.52 · `calistir_sftp105` güncel kaynakla geçti. C bölümünün
  `make test_secili TABAN=origin/entegre/107` koşumu başladı.
- 14.57 · `dalga43-kapilari` rc 0. İlk ölçümdeki Alt+Sağ hatası giderildi.
- 14.58 · `git fetch origin`, `git merge origin/main`, `git merge origin/entegre/107`.
  Ana daldan gelen Windows düzeltmesinin yolu seçicide tanımsızdı.
  `tools/donusum/kos.py` kendi `calistir_donusum` kapısına bağlandı.
- 14.59 · `calistir_kapi_kayit calistir_kapi_butcesi calistir_belge_baglari lint`
  rc 0. 15.06'da 43 kılavuzunun tarayıcı ve diğer konuk adımları geçti.
  Son adımda eski tablolar nedeniyle rc 2. Üretimden sonra yinelenecek.
- 15.06 · 56 için ayrı tanı sona erdi. İlk girdi ilerliyor, ikinci girdi
  duvar tavanında bitmedi. İki resmî koşum kırmızı olarak kaldı.
- 15.11 · Ek havuzda sondasız eski PS/2 yolunun 90 saniye, sıfır
  duraklamalı ortancası 158,69 ms, p99 değeri 296,55 ms (541 tur).
- 15.21 · C seçimi 27 hedef. Tek hata üretilen iki dosyanın kapanışı
  beklemesiydi, bağlı belge15 ve seçici koşmadı. `calistir_arm_smp_kilit
  calistir_arm_smp_asiri calistir_arm_sabotaj108` rc 0. İki konak
  çekirdeğinde 20 tur, konuk ve durmuş saat karşı örnekleri geçti.
- 15.26 · Sürekli PS/2, `--sure 90 --aralik 0` ile 629 turda ortanca
  136,93 ms, p99 246,26 ms. Ayrıca 50 sondalı tur ve yedi görüntü
  geçti. QMP yanıt süresi ayrı yazıldı. Ana ve taban dalları yeniden
  alınıp birleştirildi. İkisi de günceldi.

- 15.27 · `make -j1 uretilenler_yenile` tek koşumda 65 dosyanın ikisini
  yeniledi. Yüzey ve kapı tabloları ayrı commit'te. Teslim seçimi
  `make test_secili TABAN=origin/entegre/107` ile 31 kapı.
- 15.30 · `calistir_sabotaj108 calistir_sabotaj107 calistir_ilk108`
  rc 0. GOP alanındaki son piksel bozması yakalandı. Yeniden ölçülen
  20 açılışta PID sonrası ortanca 136,80 ms ve aktarım 20,55 ms.
- 15.39 · `dalga43-kilavuz` kapısının tamamı üretimden sonra geçti.
- 15.42 · `calistir_kapi_kayit calistir_uretilenler calistir_chatgpt_kopru
  lint calistir_belge_baglari calistir_kilavuz calistir_kapi_butcesi`
  rc 0. 889 kapı, 65 üretim dosyası, QEMU'da 35 kılavuz girdisi.
  `dalga43-envanter dalga63-konak` teslim ağacında da geçti.
- 15.58 · `make test_secili TABAN=origin/entegre/107` 31 hedefle rc 0.
  Önceki iki koşumda bekleyen belge15 ve kapı seçici de geçti.
  8 vCPU TCG bu kez tek turda 49,914 konak saniyesi ve 28,25 konuk
  saniyesiyle 16.384 bilet tamamladı. İlerleme sürdüğü için 20 saniyelik
  durma sınırı aşılmadı.
- 16.01 · `program103_iki_mimari` rc 0. ARM64 ve x86_64 karşılaştırmasında
  74 programın 74'ünde çıktı ve çıkış kodu aynı.
- 16.01 · Son fetch ve iki merge sonrasında her iki dal da güncel.
  108 commitlerinde 39 farklı yol kapsam içinde. Ana dal farkının
  tabandan devraldığı 15 dosya arasında `LOOP.md` ve `test/altin/sonuc.tsv`
  var. Bu ikisi ve görev metni başlangıçtaki içerikle birebir aynı.
- 16.05 · Diğer dalgalardaki gibi `lint108` için `origin/main` kullanıldı.
  Böylece geçici taban dalı kaldırılırsa denetim çalışmaya devam eder.
  `calistir_kapi_kayit calistir_uretilenler calistir_chatgpt_kopru lint`
  yeniden rc 0. Köprü kartı ve 322 test geçti.
- 16.07 · `calistir_uzun107` 60 dakikada rc 0. PID 1, yığın
  9.875.792 bayt, 90.305 boş çerçeve, bir FD ve bir soket sabit.
  Dört eğim sıfır. Yapay sızıntı reddedildi. İç diske ve USB'ye
  yazma sıfır. Bu saatlik koşumda hat kopmadı. Zorunlu kesinti
  ayrı masaüstü deneyi sırasında sınandı.

### Koşum sınırları

Tam takım veya dayanıklılık üst hedefi çağrılmadı. Kısa 108 kapıları
mevcut zincire, uzun 108 kapıları dayanıklılığa kayıtlı. İki ve sekiz
saatlik çift mimari 105 ömür kapıları bu koşumda çalıştırılmadı.
Sürekli PS/2 ölçümü 105'in 90 saniyelik x86 yolunu kullandı.

G191'in ilk geçişinde Dalga 44'ün bazı betikleri tek make işinden iki
konuk başlattı. Bu sırada ikinci çalışan ve saatlik deney de etkindi.
Anlık toplam için ayrıntılı kayıt bulunmadığından kısa süreli dört
konuk çakışması dışlanamıyor. Tekrarlar ayrı konuk kilitleriyle
sıralandı. İki konuklu kapılar için iki yer boşaltıldı.
