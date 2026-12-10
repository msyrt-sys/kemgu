# Dalga 35 ilerleme kaydı

Dal `codex/dalga35`. Görev başlangıcı `f7a27e5d`. Test ağları yerel QEMU
sanal ağı ve `127.0.0.1` ile sınırlıdır.

## 1. Tek uzun x86 FAT32 sürecinde heap

- FAT32 çağrıları geçici bölge kullanıyor. Süreç bağlamı planlayıcı
  yuvasında, açık yol metni tanıtıcıyla birlikte yaşar. Blok önbelleği
  kalıcı tamponları yeniden kullanır.
- 256 MiB QEMU konuğunda aynı PID ile 1.000 tur tamamlandı. Tur 10 ile
  tur 40 arasında C derleyicili konukta 1.689.168 → 1.689.168 bayt ve
  öz derleyicili konukta 2.082.864 → 2.082.864 bayt ölçüldü. Çalışma
  süreleri 50,46 ve 72,57 sn. İki imajda `fsck.fat` rc=0. Her tur
  dosyayı silip yeniden açmayı denedi ve `-2` doğrulandı.
- Sabotaj: derlenen kopyada çağrı tahsisleri yeniden kabuk bölgesine
  yönlendirildi. İki konukta da 279.825 bayt/tur büyüme ölçüldü ve
  4.096 bayt/tur sınırı aşıldı. Sabotaj ayrı derleme girdisindeydi.
- İki derleyicili önbellek birim testi ve T045 geçti. Derleme ölçümünde
  kabuk için en yüksek RSS 219.956 KiB. Kayıtlar
  `build/dalga35-omur-1000.log`, `build/dalga35-sabotaj-1.log` ve
  `build/dalga35-kapilar-1.log`.
- `calistir_bm_x86_dosyalar`, `calistir_bm_x86_boru`,
  `calistir_bm_x86_ramdisk` ve `calistir_bm_x86_kabuk_tahliye` geçti.
  Kayıt `build/dalga35-regresyon-1.log`.

## 2. Tek x86 sürecinde TCP ve boru heap ölçümü

- Aynı PID, `127.0.0.1` üstünde 60 TCP bağlantısı açtı. `gonder` ve
  `al` çağrılarının verisi ile iki yönde EOF doğrulandı. Boru yükü bir
  borunun halkasını 1.000 × 17 bayt ile dört kez sardı. Yazar kapandıktan
  sonra EOF, okur kapandıktan sonra `-9` doğrulandı.
- İki derleyici ve iki iş yükünde 10. turdan 40. tura canlı heap artışı
  sıfır bayt. Boru açma ve doğrudan soket aktarımı artık geçici bölgeyi
  kullanıyor. Ölçüme göre kapı sınırı 1.024 bayt/tur.
- Sabotaj: TCP göndermede ve boru okumada baytlar ayrı derleme girdilerinde
  sıfırlandı. İki derleyicide de ilk turda TCP kod 34, boru kod 42 ile
  kâhini kırmızıya çevirdi. Kayıtlar `build/dalga35-omur-tcp.log`,
  `build/dalga35-omur-boru.log` ve `build/dalga35-sabotaj-2-*.log`.

## 3. Yerel DNS istemcisi ve TTL

- x86 `ag dns tcp <IPv4>` DNS/TCP çözümleyicisini seçer. `cozumle`
  uzunluk önekli DNS yanıtını birden çok okumada toplar. Seçimi
  kapatmak DHCP/UDP çözümleyicisine döndürür ve önbelleği sıfırlar.
- QEMU `guestfwd` konuktaki 10.0.2.100:53'ü yalnızca 127.0.0.1'e bağlı
  Python kâhinine iletti. İki derleyicide TTL 3 sırasında tek sorgu,
  TTL 0 sırasında tekrarlanan sorgu, NXDOMAIN ve yarım yanıt doğrulandı.
  Mevcut UDP DNS kapısı iki derleyicide de geçti.
- Sabotaj: TTL saklama devre dışı bırakılınca ikinci çağrı yeni adresi
  gördü ve iki kâhin de beklenen önbellek isabetini reddetti. Kılavuz
  örneği kapıya bağlı, kabuk yardım verisi güncellendi. Kayıtlar
  `build/dalga35-dns-son.log`, `build/dalga35-dns-udp.log` ve
  `build/dalga35-sabotaj-3.log`.

## 4. HTTP kalıcı bağlantı

- x86 `indir` aynı sunucuya ait URL/dosya çiftlerini açık bağlantıda
  çalıştırır. Eş boşta bağlantıyı kapatmış ve yanıt başlamamışsa GET
  yeni bağlantıda bir kez denenir. Kesik yanıt, var olan dosyayı korur.
- İki derleyicide konak `curl --keepalive`, `sunucu http` üzerinde
  üç isteği tek bağlantıda tamamladı. Python eşinde `indir` ilk iki
  URL'yi aynı TCP akışından, üçüncüyü yeni akıştan aldı. FAT32 baytları
  eşleşti, `fsck.fat` ve IPv6 regresyon kapısı geçti.
- Sabotajlar: istemcide yeniden bağlanma kapatılınca üçüncü URL
  sunucuya ulaşmadı. Sunucu her yanıttan sonra kapatılınca `curl`
  bağlantı sayısı 1/0/0 yerine 1/1/1 oldu. İki derleyici de kırmızı.
  Kayıtlar `build/dalga35-http-son.log`, `build/dalga35-http-ipv6.log`
  ve `build/dalga35-sabotaj-4-*.log`.

## 5. ext2 sembolik bağlar

- `bag -s` yazılabilir ext2 üzerinde kısa hedefi inode'a, uzun hedefi
  veri bloklarına yazar. `okubag` son bağlantıyı izlemeden hedefi döndürür.
  `cat` bileşenleri izler ve 16 bağ sınırında `ELOOP` verir. Aynı durum
  `ac` sistem çağrısında `-40` olarak doğrulandı.
- C ve öz derleyici ile x86 QEMU; kısa, bloklu, mutlak, asılı ve döngülü
  bağları sınadı. `debugfs` hedefleri doğruladı, `e2fsck -fn` iki diskte
  de rc=0. x86 salt okuma ve ARM ext2 okuma kapıları da geçti.
- Sabotaj: `okubag` son bağlantıyı da izleyince iki derleyicide ilk
  hedef yerine `HATA sembolik bag degil` geldi. Kayıtlar
  `build/dalga35-bag-son.log`, `build/dalga35-sabotaj-5.log` ve
  `build/dalga35-ext2-arm-tekrar.log`.
- 4. bölümün geniş HTTP regresyonu da iki derleyicide geçti. Kayıt
  `build/dalga35-http-regresyon.log`.

## Ara tam takım 5

- `make -k -j10 --output-sync=target test_tumu_olcum`, `887eff25`
  üzerinde 19 dk 52 sn, 241/241 kapı, `rc=0`.
- Disk denetimi sonunda sıfır geçici dizin ve sıfır yeni kalıntı.
  İlk beş bölümün 43 tanı dizini `build/dalga35-tani/bolum-1-5/`
  altında arşivlendi. `calistir_bm_x86_belge15` süre bütçesi uyarısı
  152,548 sn / 142 sn, kapı sonucu yeşil. Sürücü lint'i geçti.
- Kayıtlar `build/dalga35-ara-takim-5.log`,
  `build/dalga35-ara-takim-5-zaman.tsv` ve
  `build/dalga35-ara-takim-5-rapor.txt`.

## 6. FAT32 Türkçe uzun ad yazımı

- Ortak FAT32 yazıcısı ad boyunu UTF-16 birimiyle sınırlar. Ayrılmış
  `0xFFFF` dolgu işaretini ve bozuk UTF-8 dizilerini ad olarak reddeder.
  Kısa adlar için gereksiz Unicode kodlama kaldırıldı.
- İki QEMU konuğu Türkçe uzun adları yazdı ve tekrar okudu. Bağımsız
  Python okuyucu 13 UTF-16 birimlik tam yuva, çoklu yuva sırası, LFN
  sağlama toplamı, `~1`/`~2` çakışma çözümü ve FSInfo sayacını doğruladı.
  `fsck.fat` iki imajda rc=0. İki derleyicili birim kapıları 255 birim
  sınırını ve `0xFFFF` reddini de doğruladı.
- Sağlama toplamının bir biti değişince iki konuk da uzun adla dizine
  ulaşamadı. Kaynak geri alındı. Kayıtlar `build/dalga35-lfn-son.log`,
  `build/dalga35-lfn-birim.log` ve `build/dalga35-sabotaj-6.log`.

## 7. Dosya izleme kuyruğu

- `izle yol` tek bir dosyayı veya dizinin doğrudan girişlerini izler.
  Başarılı mutasyonlar ve kullanıcı sürecinin yazıları 32 olaylık FIFO
  kuyruğuna eklenir. `izle oku` olayları ve taşma sayısını döndürür.
- İki derleyicide oluşturma → yazma → yeniden adlandırma → silme sırası,
  başarısız silme, izleme dışındaki yollar, tek dosya ve 34 yazıdan
  sonra 32 kayıt ile iki kayıp doğrulandı. `fsck.fat` rc=0.
- Sabotajda taşıma olayı `YAZ` olarak bildirilince iki kâhin de FIFO
  çıktısını reddetti. Kılavuz, yardım ve örnek kapısı güncellendi.
  Kayıtlar `build/dalga35-izle-son.log` ve `build/dalga35-sabotaj-7.log`.

## 8. İş denetimi ve tamamlanan işler

- `isler`, süreç yuvası iade edildikten sonra en son 16 arka plan
  sonucunu iş numarasıyla tutar. `on N` saklanan sonucu alır, `$?`
  değerini günceller ve kaydı kaldırır. Oturum kapanırken kayıtlar silinir.
- İki derleyiciyle seri konsol ve PS/2 QMP kapısı doğrudan ön planda
  Ctrl+Z, `arka`, `on`, sonlanmış işi sürdürme reddi ve yuva dönüşünü
  doğruladı. Yuva 2'nin PID kaydı QMP'de değişirken `on 2` çıkış 7 verdi.
  Önceki geniş iş denetimi kapısı da iki derleyicide geçti.
- İlk sabotaj yalnız saklamayı atladığında eski süreç kaydı yerinde
  kaldı ve ayırt edici sonuç vermedi. Son sabotaj yuvayı iade edip
  iş numarasını sildi. İki derleyicide `isler` satırı kayboldu ve kapı
  kırmızıya döndü. Kayıtlar `build/dalga35-is-son.log`,
  `build/dalga35-is-regresyon.log` ve `build/dalga35-sabotaj-8-son.log`.

## 9. Tab tamamlama

- Tek aday, imlecin sağında kalan aynı komut veya yol bileşenini de değiştiriyor. Sonraki yol bileşenleri ve argümanlar korunuyor. Çoklu adaylar listeleniyor ve ortak önek tamamlanıyor.
- `calistir_dalga35_tab` gerçek PS/2 olaylarıyla komut, çoklu dosya adayı, yol ortasında tamamlama ve eşleşme bulunmamasını C ve self-host üzerinde seri çıktıdan doğruladı.
- Sabotajda önceki tamamlama gövdesi ile `ec|ho ikinci` her iki derleyicide de bilinmeyen komut verdi. Doğru gövdeyle sonuç `ikinci`. Günlükler `build/dalga35-tab-son.log` ve `build/dalga35-sabotaj-9.log`.

## 10. Bul ve alan ayıraçlı sıralama

- `bul` ad, tür ve bayt boyu süzgeçlerini birleştiriyor. Tırnaklı desen boşluk içerebiliyor. `-tur f` ext2 özel girdilerini eliyor. `find -name` ve `bul -tip` kabul edilmeye devam ediyor.
- `sirala -t` ayrı veya bitişik tek baytlık ayıraç, boş alanlar, anahtar aralığı, sayısal sıra ve anahtara göre tekilleştirme ile doğrulandı.
- `calistir_dalga35_bul` aynı ext2 ağacını GNU find ile ve FAT'a yazılan dört çıktı dosyasını GNU sort ile C ve self-host üzerinde karşılaştırdı. Eksik desen, geçersiz tür ve çok baytlı ayıraç hata verdi. `lint` geçti.
- Birinci sabotajda tam eşik (32 bayt) yanlışlıkla sonuçlara girdi. İkinci sabotajda ayıraç yok sayılınca ilk sıralama dosyası GNU çıktısından ayrıldı. İki sabotaj da her iki derleyicide kırmızı. Günlükler `build/dalga35-bul-son.log` ve `build/dalga35-sabotaj-10-{bul,sort}.log`.

## Ara tam takım 10

- `make -k -j10 --output-sync=target test_tumu_olcum`, `6e72eb90`
  üzerinde 19 dk 44 sn, 240 ölçülen kapı, başarısız kapı yok, `rc=0`.
- Disk denetimi başta ve sonda sıfır geçici dizin bildirdi. Önceki 37
  tanı dizini `build/dalga35-tani/bolum-6-10/` altında saklandı.
  `calistir_bm_x86_belge15` 151,466 sn / 142 sn bütçe uyarısı verdi ve geçti.
- Kayıtlar `build/dalga35-ara-takim-10.log`,
  `build/dalga35-ara-takim-10-zaman.tsv` ve
  `build/dalga35-ara-takim-10-rapor.txt`.

## 11. Pencere odağı ve boyutlandırma

- Köşe tutamacı pencereyi öne alıyor. Fareyi bırakma ile gelen hareket aynı HID raporunda gelirse son boyut da ekrana yansıyor.
- `calistir_dalga33_x86 DALGA33_X86=pencere` C ve self-host üzerinde QMP görüntülerini bağımsız piksel modeliyle karşılaştırdı. Sınır, asgari boyut, odak, birleşik bırakma raporu ve bıraktıktan sonra boyutun sabit kalması doğrulandı.
- Sabotajda bırakma hareketini atlayan önceki yordam, her iki derleyicide 292×172 piksel beklenen aşamada kırmızı. Günlükler `build/dalga35-pencere.log` ve `build/dalga35-sabotaj-11-son.log`.

## 12. Dosya yöneticisi penceresi

- `baslat dosyalar --pencere [yol]` boyutlandırılabilen tek bir GOP penceresinde dizin girdilerini listeliyor. Çift tıklama alt dizine giriyor, metni düzenleyiciye ve resmi görüntüleyiciye açıyor. Delete sonrası E onaylıyor, H veya Esc iptal ediyor.
- `calistir_dalga35_gezgin` pencere satırlarını PSF piksel kâhiniyle, geçerli ve pencere dışındaki tıklamaları QMP ile, silme sonucunu FAT okuyucusu ve `fsck.fat` ile doğruladı. Sabotajda çift tıklama devre dışı bırakılınca her iki derleyicide alt dizin satırı görülmedi.
- İlk self-host koşumunda, uygulama başarıyla döndükten sonra PS/2 sürücüsü fazladan asenkron fare satırı yazdı. Kâhin tam uygulama çıkışından sonra QMP ile sonlandırıp kalıcı FAT sonucunu doğruluyor. Düzeltilen kapı üç yalıtılmış tekrarda iki derleyiciyle geçti. Günlükler `build/dalga35-gezgin-tekrar-{1,2,3}.log` ve `build/dalga35-sabotaj-12.log`.

## 13. Resim görüntüleyici penceresi

- `goster --pencere` ve dosya yöneticisinden açılan PNG, GIF ve JPEG görüntüleri GOP penceresinde oranı korunarak en yakın komşuyla ölçekleniyor.
- `calistir_dalga35_resim` Pillow kaynak pikselleriyle iki farklı PNG boyutunu ve GIF'i birebir eşledi. JPEG tepe farkı 3, ortalama farkı 0,105. Kısa PNG hata kodu 2 verdi. Dosya yöneticisinden PNG penceresi açma regresyonu C/self üzerinde geçti.
- USB fareyle otomasyonda basma olayı aralıklı kayboldu. Kâhin PS/2 kullanıyor ve yalnız kabuğun asenkron sıfır hareketli bırakma bildirimini seri karşılaştırmasından çıkarıyor. Son üç yalıtılmış koşum her iki derleyicide yeşil.
- Sabotajda yatay örnekleme sol sütuna sabitlendi ve PNG piksel kâhini iki derleyicide kırmızı. Günlükler `build/dalga35-resim-final-{1,2,3}.log`, `build/dalga35-gezgin-resim.log` ve `build/dalga35-sabotaj-13.log`.

## 14. ZIP ve unzip

- x86 kabuğunda `zip` depolama kipinde ZIP üretir. `unzip` depolanan ve deflate ile sıkıştırılan üyeleri geçerli dizine çıkarır. Üyelerin CRC-32 değerleri ilk yazmadan önce kontrol edilir.
- `calistir_dalga35_zip` iki derleyicide konuk arşivini Python zipfile ile açtı, Python arşivindeki iki yöntemi çıkardı ve bozuk CRC denemesinde önceki üyenin bile yazılmadığını doğruladı. FAT denetimi, sürücü takımı ve lint geçti.
- Sabotaj, deflate sonrası hesaplanan CRC karşılaştırmasını kaldırdı. Hatalı arşiv iki derleyicide kabul edilince seri kâhini kırmızı. Günlükler `build/dalga35-zip.log` ve `build/dalga35-sabotaj-14.log`.

## 15. Düzenleyicide geçmiş, arama ve değiştirme

- Tek değiştirmeyi geri alma, aramanın bulduğu geçici konum yerine düzenleme öncesi imleci geri getiriyor. Aynı baytlarla değiştirme kayıt durumu ile geçmişi koruyor.
- `calistir_dalga35_duzenle` iki derleyicide ileri/geri aramayı, boş sorguyu, onay iptalini, tekli ve toplu değiştirmeyi, Ctrl+Z/Y ile imleç ve kayıt durumunu doğruladı. Kalıcı içerik bağımsız FAT okuyucusuna eşit ve `fsck.fat` temiz.
- Eski imleç kaydı ve aynı baytların geçmişe eklenmesi ayrı ayrı geri getirildi. İki sabotaj da iki derleyicide beklenen piksel karşılaştırmasını düşürdü. Günlükler `build/dalga35-duzenle-son.log` ve `build/dalga35-sabotaj-15-{imlec,kayit}.log`.

## Ara tam takım 15

- `make -k -j10 --output-sync=target test_tumu_olcum`, `ef6743f0`
  üzerinde 19 dk 55 sn, 240 ölçülen kapı, başarısız kapı yok, `rc=0`.
- Disk denetiminde sıfır geçici dizin ve sıfır yeni kalıntı. 33 tanı
  dizini `build/dalga35-tani/bolum-11-15/` altında saklandı.
  `calistir_bm_x86_belge15` 153,510 sn / 142 sn bütçe uyarısı verdi ve geçti.
- Kayıtlar `build/dalga35-ara-takim-15.log`,
  `build/dalga35-ara-takim-15-zaman.tsv` ve
  `build/dalga35-ara-takim-15-rapor.txt`.

## 16. ARM64 uzun FAT32 sürecinde heap

- ARM64 dosya çağrılarındaki bölgesiz FAT ve yol tahsisleri çağrıya
  ait geçici bölgeye yönlendirilir. Vekil, dönüşte önceki bölgeyi geri
  yükler. Açık dosya ve çalışma dizini kayıtları süreçle birlikte yaşar.
- 256 MiB ve iki CPU'lu ARM QEMU konuğunda PID 1 ile 1.000 FAT32 turu
  tamamlandı. Tur 10 ile 40 arasında canlı heap C derleyicisinde
  1.398.336 → 1.398.336, öz derleyicide 1.529.568 → 1.529.568 bayttı.
  Her turda yazılan bayt okundu ve silinen yolun yeniden açılışı `-2`
  döndürdü. Konuk çıkışından sonra FAT kopyaları ve FSInfo doğrulandı.
- Mutasyon, yalnız ayrı derleme girdisinde geçici bölgeye yönlendirmeyi
  kaldırdı. İki derleyicide de 32.792 bayt/tur artış ölçüldü ve 4.096
  bayt/tur sınırı aşıldı. Günlükler `build/dalga35-arm-omur-kapilar.log`
  ve `build/dalga35-sabotaj-16-{kemgu,codegen}.log`.
- `fsck.fat` iki bölümde de rc=0. ARM tanıtıcı ve yalıtım kapıları,
  T045 ve lint geçti.

## 17. ARM64 ZIP, `bul`, sembolik bağ ve DNS

- ARM seri kabuğu ortak `zip`, `unzip`, `bag -s` ve `okubag`
  yordamlarını çağırır. `bul` ortak ad, tür ve boyut süzgeçlerini kullanır.
- ARM çözümleyici `ag dns tcp` ile belirtilen IPv4 eşine TCP/53
  sorgusu gönderir. Aynı adın olumlu kaydı TTL boyunca saklanır.
  TCP seçimini kapatmak önbelleği boşaltır ve DHCP/UDP yoluna döner.
- `calistir_dalga35_arm_parite` C ve öz derleyicide Python zipfile,
  GNU find, debugfs, `e2fsck -fn`, `fsck.fat` ve yalnız yerel QEMU
  `guestfwd` kullandı. Bozuk CRC, eksik süzgeç, `ELOOP`, NXDOMAIN ve
  eksik DNS yanıtı beklenen hataları verdi.
- Mutasyonlar C ve öz derleyicide aynı farkı üretti. CRC denetimi
  kaldırılınca `unzip` bozuk arşivi kabul etti. Boyut eşiği dahil
  edilince `tam.txt` sonuçlara girdi. `okubag` son bağlantıyı izleyince
  normal dosya tanısı döndü. TTL kaydı kapatılınca ikinci sorgu
  192.0.2.17 yerine 192.0.2.19 verdi. Kayıtlar
  `build/dalga35-arm-parite.log` ve `build/dalga35-sabotaj-17-*.log`.
- ARM ağ ve seri kabuk regresyonları ile x86 sembolik bağ kapısı
  iki derleyiciyle geçti. T045 sıfır ihlal saydı. Kayıtlar
  `build/dalga35-arm-parite-regresyon.log` ve
  `build/dalga35-arm-parite-x86-bag.log`.

## 18. Kullanıcı kılavuzu ve örnek kapıları

- Kılavuz yerel HTTP, Tab tamamlama, iş denetimi ve ARM seri kabuğu
  örneklerini ilgili QEMU kapılarına bağlar. `test_dalga35` Dalga 35
  senaryolarını ve kılavuz/yardım doğrulamasını tek hedefte toplar.
- Kılavuz doğrulayıcısı 153 örnek, 436 komut satırı ve 132 kâhin
  saydı. Gömülü kılavuz dizininde 64 konu doğrulandı.
- `test_dalga35` geçti. 16 x86_64 ve iki ARM64 Dalga 35 kapısı
  iki derleyiciyle çalıştı. `calistir_bm_x86_belge15` her iki
  konukta gömülü yardım/kılavuz ve altı kaynakta 155 komut doğruladı.
- HTTP örneğinin kâhin işareti kaldırılınca ve ayrı kopyada örnek yolu
  değiştirilince denetim iki kopyayı da reddetti. Günlükler
  `build/dalga35-kilavuz-lint.log`, `build/dalga35-kilavuz-kapilar.log`
  ve `build/dalga35-sabotaj-18.log`.

## 19. Sabotaj envanteri ve teslim kapıları

- 19 bölümün davranış değişiklikleri, mutasyonları ve gözlemleri
  [sabotaj envanterine](../../belgeler/KEMGU_OS_Sabotaj_Envanteri.md#dalga-35)
  işlendi. Geçici kopyadan 16. bölüm çıkarılınca sıralama denetimi
  başarısız oldu. Kayıt `build/dalga35-sabotaj-19.log`.
- `test-drivers` geçti. Kayıt `build/dalga35-surucu.log`.
  16–17. bölüm tanıları `build/dalga35-tani/bolum-16-19/` altında.
- `make -k -j10 --output-sync=target test_tumu_olcum` aynı kaynak
  ağacında art arda iki kez çalıştı. İlk koşum 19 dk 43 sn, ikinci
  koşum 20 dk 07 sn sürdü. Her koşum 240 ölçülen kapı, `rc=0` ve
  sıfır geçici dizinle tamamlandı.
- `calistir_bm_x86_belge15` iki koşumda da geçti. 142 sn süre
  bütçesine karşı 154,222 ve 153,626 sn uyarıları kaydedildi.
  Günlükler `build/dalga35-son-takim-{1,2}.log`, zaman çizelgeleri
  `build/dalga35-son-takim-{1,2}-zaman.tsv` ve raporlar
  `build/dalga35-son-takim-{1,2}-rapor.txt`.

## Ek 1. Yerel DNS AAAA ve ters çözümleme

- `cozumle --aaaa` ve `cozumle --ters`, seçili DNS/TCP eşinden
  AAAA ve IPv4/IPv6 PTR kayıtlarını alır. Konak kâhini ters sorgu
  adlarını Python `ipaddress` ile üretti ve sıkıştırılmış PTR hedefi
  döndürdü. Bozuk işaretçi ve geçersiz IP reddedildi.
- `calistir_dalga35_dns` ve `calistir_dalga35_arm_parite` iki
  derleyiciyle geçti. ARM derleme kopyası PTR'yi AAAA olarak
  ayrıştırınca iki kâhin de `gecersiz yanit` farkını yakaladı.
  Günlükler `build/dalga35-ek1-kapilar.log` ve
  `build/dalga35-sabotaj-ek1-{kemgu,codegen}.log`.

## Ek 2. Dosya yöneticisinde sürükle-bırak

- Sol düğmeyle dosyayı dizin satırına bırakmak `tasi` çağrısını
  çalıştırır ve dizin listesini yeniler. Dolu hedef ile pencere
  dışına bırakma dosyaları korur. Çift tıklama bırakma kenarında açılır.
- C ve öz derleyiciyle GOP satırları, mevcut hedef, iptal, kalıcı
  baytlar ve `fsck.fat` doğrulandı. İlk bağımsız FAT okumasında `alt`
  adının harf biçimi düzeltildi. Taşıma çağrısı atlanınca iki GOP
  kâhini de son dizin satırını reddetti. Günlükler
  `build/dalga35-ek2-kapilar.log` ve `build/dalga35-sabotaj-ek2-*.log`.

## Ek 3. Sabit Huffman ile ZIP sıkıştırma

- `zip --deflate` iki mimaride sabit Huffman ile yazar. ZIP yazıcısı
  64 bayta kadar önceki dizileri eşleştirir. Gzip yazıcısı mevcut
  tek bayt uzaklık kuralıyla çalışır.
- Python `zipfile` arşiv yöntemini, sabit Huffman blok bitlerini,
  3.840 baytlık tekrarlı üyede boyut düşüşünü ve iki mimaride açılan
  dosyanın baytlarını doğruladı. Eski gzip yazma kapısı da geçti.
- İki ARM derleyici kopyasında depolama kipi yöntem denetimini,
  tek bayt uzaklık ise boyut denetimini düşürdü. İkinci mutasyonun
  ilk öz derleyici kopyasında yinelenen LLVM tipi C35-001'e işlendi.
  Kayıtlar `build/dalga35-ek3-kapilar.log`, `build/dalga35-ek3-gzip.log`
  ve `build/dalga35-sabotaj-ek3-*.log`.

## Ek 4. İş numarasıyla `bekle`

- ARM seri kabuğunda `bekle %N` mevcut iş toplama yordamına bağlandı.
  ARM kâhini tamponlanan çıktı, sıfır ve sıfır dışı çıkış kodu, yanlış
  biçim ve ikinci kez bekleme reddini doğruladı. x86 kâhini `%3`
  ile PID 11'in çıkış 9 sonucunu aldı.
- İki mimari ve iki derleyici geçti. ARM derleme kopyasında komut
  yönlendirmesi kaldırılınca iki seri kâhin de çıktıyı reddetti.
  Günlükler `build/dalga35-ek4-kapilar.log` ve
  `build/dalga35-sabotaj-ek4-*.log`.

## Ek 5. Özyinelemeli dosya izleme

- x86 `izle -r <dizin>` aynı bağlı dosya sisteminde dizin ağacını
  izler. Yol öneki bileşen sınırında karşılaştırılır. Sonradan
  oluşturulan dizinler doğrudan kapsama girer.
- İki derleyicide derin dizinde oluşturma, yazma, içeri ve dışarı
  taşıma, silme, kök izleme ve kardeş dizin eşiği doğrulandı.
  Normal izleme ve kuyruk taşması regresyonları da geçti.
- Mutasyonda derinlik sıfırlanınca iki konukta kuyrukta yalnız
  doğrudan giriş kaldı. `fsck.fat` rc=0. Kayıtlar
  `build/dalga35-ek5-kapilar.log` ve `build/dalga35-sabotaj-ek5-*.log`.

## Ek havuz sonrası doğrulama

- `test_dalga35` 16 x86_64 ve iki ARM64 kapısını iki derleyiciyle
  tamamladı. Gömülü kılavuz kapısı iki konukta geçti. Kılavuz
  denetimi 157 örnek, 451 komut satırı ve 132 kâhin saydı.
- `test-drivers`, lint, T045 ve `calistir_derleme_olcum` geçti.
  Kabuk için öz derleyicinin LLVM üretiminde tepe RSS 222.024 KiB,
  `--check` aşamasında 102.788 KiB ölçüldü. Tanılar arşivlendikten
  sonra disk denetiminde sıfır kalan ve sıfır yeni geçici dizin vardı.
- Kayıtlar `build/dalga35-ek-son-kapilar.log`,
  `build/dalga35-ek-son-derleme.log` ve `build/dalga35-ek-son-disk.log`.
