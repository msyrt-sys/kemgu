# Dalga 188 ilerlemesi

29 Aralık 2026, 21.48 TSİ · codex/dalga188 · görev 9ebc4cc98, paket117 54c98b2f8.
Paralel koşum eki uyarınca tam, geniş ve dayanıklılık takımları entegrasyona bırakıldı. Seçiciyi çalıştırmadan önce hedef listesini inceliyorum.

## 1. Ölçüm

- Depo kökünden gerçek kaynaklar ve hedef nesneleriyle clang 18.1.3. Alt dizinden çağrı T040 verdi, o örnek dışarıda. İlk ölçümde masaüstü ve kabuk için clang 22,58 ve 38,19 sn. Derleyici ön yüzü 0,77 sn, tam LTO öncesi 48,08 sn.
- 100 satır sayıldı, programın çıkışı Python toplamıyla doğrulandı. Bozuk JSON reddedildi. Seçici eşlenmeyen yeni araç için tam takım istedi, koşulmadı. Çok çekirdek ve ayrıntılı tablo bölüm 2 ile tamamlanacak.

## 2. Bölme ve satır içi alma

- LLVM 18 ile sekiz işlev kümesi ve sıralı bağlama. İlk parçalı çekirdekte tanımsız calloc, çağrıya nobuiltin eklemek yetmedi. İşlev düzeyinde no-builtin-malloc ve no-builtin-calloc ile bağlama ve gerçek QEMU açılışı geçti. Tek ve beş parçalı ilk ölçüm 36.753.765 ve 46.562.337 konuk komutu.
- Derleyicide tam LTO 241,56 sn, doğrudan sekiz nesne 62,27 sn. İlk ThinLTO ile çıktı birebir ama iki iş yükünde yaklaşık %2,6 gerileme. Büyük Ayr için yalnız geçici IR'da beş işlevin eniyilemesini kapattım. LLVM 18 opt deneyinde bağımsız instcombine sabit nokta hatası verdi. Teslim yolu clang ve lld kullanıyor. Düzeltilmiş sekiz parçalı ThinLTO 24,09 sn.
- Python seçicisi tam takım istedi, paralel koşum eki gereği çalıştırılmadı. 100 satırın tek, parçalı ve ThinLTO çıktısı 496. 11 → 99 gövde değişikliğinde sekiz bit kodundan yalnız biri değişti.

## 3. Parça önbelleği

- calistir_derleme188 sekiz sınama 2,50 sn, calistir_kapi_kayit 993 kapı, 94 gerekçeli istisna. Özel depoda eşzamanlı iki istemci toplam dört parça derledi. Boş, kesik ve başka anahtardan taşınmış üç nesne ayrı ayrı reddedildi. Dört parçadan biri değişince yalnız bir clang çağrısı.
- Geçici kopyalarda sağlama denetimini kaldırmak bağlamayı düşürdü. Bayrakları anahtardan çıkarmak aynı anahtarı verdi, adet sınırını kaldırmak 2 yerine 4 kayıt bıraktı, temiz koşumu kaldırmak 4 yerine 0 parça derledi. Dördü de kırmızı. Seçici yine tam takım istedi.
- calistir_codegen_bootstrap 374835 satır, 754 dosya, 624 hatalı örnek. calistir_derleme_olcum 67,21 sn ve calistir_hiz172 22 iş yeşil. Üçünde de atlama yok.

## 4. Geliştirme

- Depo aracı ve Linux paketi -O0 ile çalışıyor. Yüz satırda üç temiz çağrı dış saatle 0,13 / 0,15 / 0,11 sn, sonuç 496. Her iki yolda beş hatalı programın her biri SIGABRT ve beklenen panik tanısıyla durdu. calistir_derleme188 dokuz sınama 22,62 sn, atlama yok.
- calistir_surum143 (143 ve 153 mk dosyaları) 182,15 sn, iki dil arşivi ve iki OS arşivi eş, yalıtılmış kurulum ve iki konuk geçti. Seçici tam takım istedi. Kurulum kılavuzuna seçim ve temiz koşum eklendi.

## 5. Kapılar arasında paylaşım

- calistir_anotasyon 722 kaynak, 2296 varyant, 0 hata, 87,97 sn. calistir_esdeger 722 kaynak, 3886 varyant, 18002 yer, 0 hata, 155,13 sn. İki kapının ortak kos işlevi aynı nesneyi kullanıyor. test_ortak gerçek çağrıları saydı, iki IR üretimi, bir nesne derlemesi ve iki bağlama. Her iki çıktı da 496.
- Ortak depo 16 bölme, toplam 256 MiB ve en fazla 8192 nesne. Özel test deposu ayrı. Üç kapatma anahtarı da eski kayıtları devre dışı bırakıyor. Harita eklendiğinde seçici 12 hedefe indi. Paralel koşum eki gereği iki büyük şemsiyeyi açmadan doğrudan ilgili kapıları çalıştırıyorum.

## 6. Bulgular ve ek deneyler

- C188-001 tek IR nedeniyle her seferinde bölme, C188-002 büyük Ayr değerlerinin SCCP maliyeti, C188-003 çıplak hedefte beklenmeyen calloc çağrısı. Yeniden üretim ve kazanç sınırları [bulgularda](../../docs/drivers/codex188_bulgular.md). Derleyici ve çalışma zamanı kaynakları değişmedi.
- Ek deney olarak LLD'nin bağımlılık anahtarlarıyla oluşturduğu arka uç kayıtlarını da doğruladım. Ek depo 64 MiB ve 128 kayıt. Bütün kayıtları kısaltınca tanı ve yeniden üretim geldi. Derleyici 9/9 ve kabuk 8/8 isabetle 1,44 ve 1,78 sn, her iki tekrarda 0 yeni arka uç kaydı. Temiz, ilk kayıtlı ve isabetli iki hedefin dört cmp komutu da 0 döndü.
- Son ayarlarla CPU 5–8 ve 15–18 üzerinde temiz derleyici 226,23 → 26,90 sn (8,41×). 24 çiftte tüm IR baytları aynı. CPU 19 son çift oranı ortancaları 0,9852 ve 1,0034. Temiz çekirdek 25,49 → 12,97 sn (1,97×). 4× hedefi çekirdekte açık. -O1 ve sıcak yardımcıları zorla satır içine alma deneyleri iki ölçütü birlikte karşılamadı.
- Bölüm 2'deki ilk sayımlarda örnekleme anı oynadı. Sonuç için ELF girişi ile ke_kabuk_hazir arasında iki program sayacını izledim. Üçer sıralı QEMU açılışında tek ve ThinLTO ortancaları 49.199.532 ve 48.995.477 komut. Konuk komutu gerçek donanım süresinin vekilidir. Tüm açılışlar geçici build/ disklerinde ve ağ kapalı.
- Sabotajda ilk deneme esdeger modülünün arama sırası yüzünden özgün modülü yükledi. Geçici kopyanın __file__ yolunu denetleyip tekrar ettim. C188-003 niteliklerini kaldırınca iki bağlayıcı yolu da tanımsız calloc ile kırmızı. Tek gövde değişince hem bağımsız hem ThinLTO için 1/4 parça, yeni sonuç 584.

## Kapanış · 29 Aralık 2026, 22.22 TSİ

- Son calistir_derleme188 12 sınama, 17,95 sn, atlama yok. calistir_codegen_bootstrap, calistir_derleme_olcum, calistir_hiz172, calistir_surum143, calistir_anotasyon ve calistir_esdeger geçti. Sayılar ve süreler yukarıda. calistir_chatgpt_kopru kart ve 322 test geçti (106,56 sn).
- calistir_tarif_tasinabilir 156 dosya, calistir_kapi_kapsam 631 kalıp, calistir_kapi_kayit 993 farklı kapı ve 94 gerekçeli istisna. calistir_kapi_butcesi 58 sınama içinde bir atlama, shellcheck kurulu değil. Ağdan indirme yapılmadı. calistir_sabotaj158 845 kayıt, mevcut 121 çözülemeyen kayıt, 0 hata. Geniş ölçüm yok.
- calistir_kapi178 ilk turda henüz izlenmeyen envanteri gördü. Envanter dizine alınınca geçti. Kurulum sayfası codex92_belgeler.tsv içinde zaten kayıtlı, yeni kullanıcı belgesi olmadığı için codex188_belgeler.tsv yalnız başlık içeriyor. calistir_belge154 kurulumdaki seçeneği çekirdek bayrağı saydı. Kurulu başlatıcı yolunu açıkça yazınca geçti. calistir_belge_baglari 150 belge geçti.
- İlk calistir_uretilenler yalnız KAPI_YUZEY_HARITASI.md farkını bildirdi. Kendi aracıyla bir kez yeniledim. Son calistir_uretilenler 65 dosya güncel. make -j1 -f tests/drivers/Makefile.drivers lint 12,28 sn, uyarı yok. Kök Makefile değişmedi. Harita ayrı son commit.
- Paralel koşum eki uyarınca seçicinin geniş şemsiyeleri ve teslim takımı çalıştırılmadı. Yerel kapsam başlangıcı 9ebc4cc98. Birleştirme, uzak işlem veya PR yok.
