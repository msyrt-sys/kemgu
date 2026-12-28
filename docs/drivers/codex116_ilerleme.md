# Dalga 116 ilerleme

28 Aralık 2026, İstanbul saati. Taban `5e50d3b8`, dal `codex/dalga116`. A bölümü başka çalışmaya ayrıldı. Geniş koşum için yalnız `kc114/build/g116` altındaki tablo ve günlükler okundu.

## B · Kabuk eşliği

- 11.22 · G200 için ARM64’teki `ael_cocuklari_ayir` ve `av_oksuz_adim` ile G242 için `av_kesme` zaten vardı. `ael_dilimler` değişmedi.
- 11.26 · Aynı `surec108.kem` zinciri ARM64’te geçti. Eski x86_64 imajında A, B’yi bekledi, C’nin kaydı `3 bitti surec108.elf 2` olarak kaldı. A’nın beş saniyelik sınırı doldu ve çıkış 14 oldu. Öksüz biti ve havuz iadesi birlikte denetlenerek hem çocuk önce hem ebeveyn önce bittiğinde kayıt toplanıyor.
- 11.27 · Eski x86_64 imajı HTTP 200 döndürdü fakat seri 0x03 sonrasında 60 saniye içinde istem dönmedi. Ön plan bekleyişine seri iptal eklendi. Kabuğun arka plan beklemesi 130, kesilen ön plan 143 döndürüyor.
- 11.30 · ARM64 komut zinciri için ortak `kb_zincir` kullanıldı. Betik hatalarının kaynak satırı, x86_64’teki `boru_kahin.py` ve deneme dosyalarının satırlarıyla denetlendi. Boruda x86_64 için `cat` adı `kedi.elf` ile çözüldü. İki konukta da aynı statik QEMU kullanıcı ağı ayarlandı.
- 11.35 · QMP ile komut başına örneklemede x86_64 ilk DNS yüklemesinde 44.715 → 44.710 boş çerçeve görüldü. `ag_dns_s_kur` ilk yüklemede beş çerçeve ayırıyor. İkinci açılış ve kapanış eklendi. G200 ve G242 sonlarında 44.710 → 44.710 ölçüldü.
- 11.46 · `calistir_arm_surec108` geçti. 200 öksüzden sonra 3.584 boş çerçeve, sıfır süreç ve sıfır soket ölçüldü.
- 11.49 · Kayıt, kapsam, belge bağları, paylaşım, lint, türev dosyalar ve seçici denetimleri geçti. Konak koşucu testi 2 GiB kapsamda kendi makine payını ayıramadı. Ayrı çalıştırılan `calistir_kapi_butcesi` geçti. Konuk bellek tablosunda 240 kapı doğrulandı.
- 12.07 · `calistir_kem_os_arm_ag` içinde ağ, kabuk ve masaüstü geçti. Ardından yerel `panik0` beklenen SIGABRT’yi verdi ama Apport ile 6,11 sn sürdü. Aynı ikili `prlimit --core=1:` ile 0,04 sn sürdü. Bu sınır yalnız yerel denemeye uygulandı. Beş saniyelik beklenti korunuyor.
- 12.09 · `calistir_kabuk_eslik116` iki mimaride 152 komutu (129 farklı komut) hem birbirine hem sabit beklentilere göre doğruladı. Her iki mimaride bir ve dört vCPU ile G200 ve G242 ikişer kez geçti. İlk denemedeki x86_64 imajı her iki kusuru da gösteriyordu.
- 12.11 · Geniş kayıt 64/318. `dalga39-https-qemu` için ayrı tekrar sırada. [Yinelenen sınamalar](codex116_yinelenen.md) için tarif ve iddia karşılaştırması tamamlandı. `--genis` ile seçici, kısa kapılara ek olarak 287 dalga hedefi ve 31 kök kapısını tarıyor. `secici_ornekleri.py` iki kabuk kaynağını, ortak testleri ve alt make ayrımını denetliyor.

## C · Geniş kapılarda ayrıştırma

- 12.13 · `dalga39-https-qemu` burada da kırmızı. Genel hatayı yazan `tls` yerine aynı çağrının dönüş kodunu da yazan geçici tanı imajıyla −105 ölçüldü. QMP kaydı yedi sahipsiz TIME_WAIT ve bir FIN_WAIT_1 gösterdi. Sekiz yuvalı istemci tablosu en eski güvenli kapanışı seçemiyordu. Dinleyicinin 32’ye büyüme yolu korundu.
- 12.34 · Seçili sınamada 4 vCPU ile `KESME HAM` bildiriminin ardından `HAM 3` yerine `^C` geldi. Test ELF’i olay maskesini bildirimden sonra kuruyordu. İlk bekleme sıfır süreyle bildirimden önceye alındı.
- 12.42 · Dalga 43’teki aynı ARM adımı bağımsız geçip şemsiyede kaldı ve kılavuzda tekrar geçti. Tablet tıklaması ile klavye Enter olayı arasına seçilen dizinin piksel denetimi eklendi. Kılavuzun kırmızısı daha sonraki türev dosya önkoşulunda.
- 12.50 · `dalga44-kilavuz` yalnız yerel ağaçta yinelendi. Haritalar güncel, bir örnek, bir komut satırı ve bir kâhin doğrulandı.
- 13.09 · Ürün onarımından sonra `dalga39-https-qemu` değişmemiş beklentilerle geçti. Doğru ve yanlış sunucu adları, iki parmak izi, indirmeler, HTML ve düz metin gövdeleri ve FAT denetimi geçti.
- 13.18 · Geniş kayıtta `dalga46-arm-tani` panik başlığını gördü, ABI satırına ulaşamadı. Yerel iç tarif eski beklentiyle geçti. `av_tani_panik_yaz` sekiz sektörü sırayla yazıyor. Birinci sektör görünür olduğunda diğer yedisi henüz yazılmamış olabilir. Kâhin aynı 15 saniyede başlıkla birlikte günlük bölümündeki ABI satırını da bekliyor.
- 13.24 · `dalga46-arm-tani` tam tarifiyle geçti. İşaretli, işaretsiz ve salt okunur ESP, erken tanı, aygıt reddi ve durdurma mutasyonu doğrulandı.
- 13.25 · `_dalga43-arm` ek seçim denetimiyle geçti. `calistir_arm_kesme111` 1 ve 4 vCPU’da ham 0x03 ve 20.000 bayt dahil geçti.
- 13.50 · `dalga43-kapilari` (1.422,77 sn) ve `calistir_kapanis111` geçti. İki mimaride 48 kısa bağlantı yanında bir kalıcı bağlantı, sıfır RST ve kesilen beklemenin ardından devam eden arka plan işi doğrulandı.
- 14.00 · `calistir_bm_x86_boru` ve `calistir_bm_x86_kaynak_omru` geçti. Kaynak ömrü sınaması 1 ve 4 vCPU üzerinde çalıştı.
- 14.05 · `dalga45-masa-yardim` ve `dalga43-kilavuz` geçti. İkinci hedefte az önce aynı ağaçta geçen 13 ortak Dalga 43 önkoşulu GNU make `-o` ile yeniden çalıştırılmadı. `dalga42-kilavuz` ve türev denetimli `calistir_dalga28_kilavuz` çalıştı.
- 14.05 · Seçili koşumda 4 vCPU’lu imajdan 12 saniyede ilk istem alınamadı. `calistir_arm_surec108` tek başına mevcut imajla 32,04 saniyede geçti. İki turda da 200 öksüz sonrası süreç ve soket sayısı sıfırdı.
- 14.27 · `make -j1 test_secili TABAN=5e50d3b8` 19 kapının tümüyle geçti. Bu tekrar önceki seri istem ve yerel QEMU başlatma zaman aşımlarını da kapsıyor. Koşucu birim testi, makine belleğini doğru görebilmesi için ayrı konak sürecinde aynı hedefle çalıştı. Diğer seçili hedefler `SINIR=2G` ile seri çalıştı. Sürücü köprüsünde 322 birim testi ve ARM ağ kapısında 123 LLVM örneği doğrulandı.

## D · Teslim

- 14.36.46 · Üç saatlik bekleme sonunda [tablo](codex116_genis.tsv) 213 satır olarak alındı. [Bulgularda](codex116_bulgular.md) 207 yeşil ve altı kırmızı sonucun dağılımı ile kesite yetişmeyen 105 ad var. Yerel kopyanın baytları kesitle aynı.
- 14.37 · `git merge entegre/113` (`e4c070e5`) ve ardından `git merge origin/main` (`d1728817`) uygulandı. İkinci hedef günceldi. Dalga 115’in süre bekleyişi ve derleyici değişiklikleri bütünleşme dalından geldi. Doğrudan değişiklikler `git diff --name-only e4c070e5` ile ayrıca kontrol edildi. Üretilen iki harita ve ham tablo ayrı commit’te.
- 14.38 · `make -j1 calistir_kapi_kayit calistir_kapi_kapsam calistir_belge_baglari calistir_paylasim_denetimi` ve `make -j1 calistir_kapi_butcesi` geçti. 928 kapı kaydı, 246 QEMU bellek kaydı, sıfır paylaşım çakışması. Konak koşucu testlerinde 58 testten biri atlandı.
- 14.53 · Birleşik kaynaklardan kurulan derleyici ve imajlarla `make -j1 calistir_kabuk_eslik116` geçti. ARM64 ve x86_64 için 152/152 komut eşit. Ardından `make -j1 calistir_uretilenler lint calistir_kapi_secici calistir_kapi_yuzey` geçti. 65 türev güncel. Tam takım çalıştırılmadı.
