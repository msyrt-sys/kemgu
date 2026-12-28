# Dalga 117 ilerleme notu

28 Aralık 2026, İstanbul. Başlangıç 13.25, taban `412f6eee`. Paralel koşum eki gereği tam takım, geniş takım ve dayanıklılık takımı yürütülmedi. Seçici alt make'i doğrudan `-j10` ile çağırdığı için yerel `MAKE` sarmalayıcısı bunu `-j2` ile sınırladı ve yasak takım adlarını başlatmadan reddetti. Geçici imajlar bu çalışma ağacının build dizininde.

## A. Masaüstü

- Taban `make -j2 calistir_masa109` geçti. 4 dk 03 sn, ARM64 1 ve 4 vCPU için 39 kare ve 156 bölge GOP ile eşit.
- [Envanter](codex117_uygulama.tsv) 24 satır. Önceki karma akışlar yalnız fare kanıtı sayılmadı. Yeni `masa117.py` aynı altı uygulamayı her mimaride klavye ve fareyle ayrı açıp kapatıyor. İş akışında PSF, bağımsız RGB ve kapalı disk okunuyor. İkinci açılış aynı diski kullanıyor.
- İlk denemede son pencere arkasındaki duvarı düz renk sayan kâhin hata verdi. Satıra göre renk üretildi. 18 yuva açılınca görev çubuğundaki ikinci düğme 225 yerine 136 pikselde sınandı.
- Süreç yöneticisinin SONLANDIR isteğinden sonra x86 terminali de kapandı, ARM64 terminali kaldı. Ekran dökümü boş masaüstünü doğruladı. Sinyal 15 artık çökme sayılmıyor. Ön planda Ctrl+C ve çekirdek kapanış yolu değişmedi.
- `masa117.py --sabotaj` deney ELF'lerinde ikinci pencerenin başlığı çizilmedi. 2 mimari × 2 girdi × 6 ayrı uygulama kırmızı, ayrıca her dizinin sonunda yeniden açılan terminal de kırmızı. Odaksız ilk pencere ile boş ikinci başlık doğrulandı. ARM64 69,13 sn, x86 90,16 sn.
- 13.42 · `make -k -j2 test_secili TABAN=412f6eee` 5 dk 29 sn, altı seçili kapıdan beşi geçti. Masa eşliği ARM64 70,40 sn ve x86 49,80 sn, köprü 322 test. `calistir_kapi_secici` önkoşulu iki bayat harita bildirdi, kapanışa bırakıldı. ARM çekirdeğinin küçük RAM açılışlarında [24] üst bellek için beş koşullu atlama satırı var. Masa senaryosunda atlama yok.

## B. Bölge büyümesi

- Dalga 115'in üç gerçek masa turunda aynı global blokta kullanılan alan 44.360 → 44.408 → 44.456. Deney imajında QMP ile süreçleri durdurup bölge başlığını, malloc bloklarını ve son baytları okudum. Son üç metin a, c ve r.png. Geçici sayaç için ürün günlüğünü değiştirmedim.
- Onarımdan önce hızlandırılmış konukta 500'er tur arayla 99, 99, 99, 100, 100, 100, 101, 101, 101, 102, 102 blok. Eski sürücüyü kullanan negatif kontrol üçüncü büyümede de aynı sızıntıyı gösterdi, eşitlik doğrulaması kırmızı. Onarımdan sonra 11 örneğin tamamında 98 blok ve 44.312 bayt.
- ARM64 gerçek HTTP 300 ısınma artı 5.000 yanıt, 76,27 sn. Tepe sürekli 1.079.522.368 ve tahliye 23 → 407. x86 tek tek 5.000 yanıtta tepeden başlangıç çıkarılınca 16.288.128 bayt sabit. Kalıcı kapı ardışık istekleri toplu veriyor.
- 13.46 · RAM taşıma ve eski liste sınaması dahil konak doğrulaması geçti. `make -k -j2 test_secili TABAN=412f6eee` RAM testini eşleyemeyince tam takımı seçti. Koruma bu takımı başlamadan durdurdu (77). RAM testine kendi kapısının eşlemesi eklendi.
- `make -j1 calistir_bm_x86_ramdisk` geçti (8 dk 17 sn). mdir kurulu değildi, LFN denetimi fsck.fat ve yerel okuyucudan geçti. Dolu /ram kopyası beklenen çerçeve sınırıyla reddedildi.

## C. Parçalı G/Ç

- İlk ARM64 denemesinde 100.000 baytın tamamını yedi yazma çağrısı aldı. Sonlandırma -27 döndürdü. FAT planının 64 KiB sınırı ile 128 kümelik zincir sınırını buldum. Yeni akış yolu 1 MiB ile sınırlı, normal yazma ve dizin tavanları aynı. ext4 iki mimaride salt okunur.
- Araç ELF'leri aynı nesil tablosunu kullanıyor. Önceden belleğe alınmış kaynak dosyaları için eski okuma yolu ayrıldı. Sıradan ELF'ler iki mimaride aynı dosya çalışma zamanını alıyor. İlk Dalga 53 tekrarında bir önceki birleşik çekirdekte FAT yordamının eski çağrısı kaldığından T010 görüldü. Güncel ARM birleşimiyle yeniden koşuldu.
- `make -k -j2 test_secili TABAN=412f6eee` ilkinde eski ARM betiğinin eşlemesi eksikti. Eşleme eklendi. 13.58'de ikinci koşum bayat sürücü haritası yüzünden tam takıma yöneldi. İkisinde de koruma 77 ile durdurdu. 13.53'te paylaşım, kayıt, kapsam ve lint117 geçti.
- 13.59 · `make -k -j1 calistir_dosya_parca117 calistir_masa_eslik117` ilk kapısı geçti. Altı dosya sistemi ve mimari birleşimi 42 döndürdü. İki yöntemde de her 1 MiB için 65 okuma ve toplam 69 dosya çağrısı. Üçer ölçümün ortancası ARM64 4,80 ve 3,02 ms, x86_64 118,74 ve 52,88 ms. Toplam komut yerine ELF içindeki iki seri işaret arasını ölçtüm.
- 14.01 · Aynı yapımın ikinci kapısı da geçti. ARM64 59,73 sn, x86_64 55,82 sn. ARM64 için yeni QMP sayımı masa açıkken başta ve sonda (1 süreç, 0 ek tanıtıcı, 0 soket), çıkışta (0, 0, 0). İki kapı ve ARM derlemesi birlikte 4 dk 06 sn.
- 14.02 · Geçici RAM sürücüsünde kısa adın boyunu eski uzunlukta bırakınca konak testi 37 ile kırmızı oldu. Geçici ELF'te LF'yi saymayınca ARM64 konuk sınaması 9 ile ilk satırda kırmızı oldu. Gerçek sürücü ve kullanıcı çalışma zamanı değişmedi.

## D. Teslim denetimi

- 14.03 · `make -k -j2 test_secili TABAN=412f6eee` tüm dosyaları eşledi. Harita yenilenmeden önce seçici yine tam takıma yöneldi ve 77 ile durduruldu. Bu koşumda tam takımın hiçbir türü çalıştırılmadı.
- `git fetch origin`, `git merge origin/main`, `git merge origin/entegre/113`, `git merge entegre/113`. Uzak iki dal zaten geçmişteydi. Yerel dalın 6d714bff ucundan 13 dosya 70946a5e ile geldi. Derleyici ve korpus değişiklikleri bu birleşimin ikinci ebeveyninden geldi. Görev metni 412f6eee ile aynı. Kapsam denetimi entegrasyon ucuna göre yapıldı.
- 14.04 · `make -k -j1 calistir_dosya_parca117 calistir_basamak117` toplam 10 dk 33 sn, iki kapı da geçti. Uzun kapı yalnız dayanıklılık sınıfında. Son x86_64 HTTP ölçümünde 11 örneğin hepsi 47.319.328, ad sınamasında 98 blok ve 44.344 bayt.
- `dalga53_arm_llvm.py build/codegen` yeniden derlenen ARM çekirdeğiyle tutamaç, panik, tablo dolması ve LLVM karşılaştırmasını geçti. `calistir_arm_fd` önce eski x86_64 dizininde ortak modül bağlantılarını bulamadı. İki bağlantı eklendi, ABI 25 ARM ve 78 x86 çağrısıyla geçti.
- 14.11 · Birleşimden sonraki derleyici yapımı dahil `make -j2 -o selfhost/konak.kem uretilenler_yenile` 7 dk 34 sn. Makineye özgü konak dosyasının şablondaki ARM64 ikamesiyle aynı olduğu doğrulandı, tekrar üretilmedi. 65 türevden yalnız `belgeler/KAPI_YUZEY_HARITASI.md` ve `tools/kapi/surucu_kapilari.tsv` güncellendi.
- 14.12 · `make -j1 -o selfhost/konak.kem D84_ARM_HAZIR=1 calistir_arm_fd` mevcut doğrulanmış ARM imajı ile geçti. TCG ve KVM altında hem EL0 dosya zinciri hem bölümlü açılış doğrulandı.
- 14.14 · `make -k -j2 -o selfhost/konak.kem calistir_uretilenler calistir_kapi_kayit calistir_kapi_kapsam calistir_belge_baglari calistir_paylasim_denetimi calistir_chatgpt_kopru lint` geçti. 65 dosya güncel, 927 farklı kapı, 631 çağrı kalıbı, 1.877 sahiplik kaydı ve sıfır çakışma, kart ve 322 köprü testi. `calistir_kapi_yuzey calistir_kapi_secici` ayrıca yeşil. A bölümündeki bayat harita hatası kapandı.
- 14.15 · Birleşimden sonra yeni derleyici ve yeniden oluşturulan çekirdekle dosya kapısı tekrar geçti. 1 MiB için üçer ölçümün ortancaları ARM64 11,07 ve 5,73 ms, x86_64 117,97 ve 39,22 ms. Çağrı sayıları aynı kaldı. Küçük RAM açılışlarında [24] üst bellek yine beş kez koşullu atlandı.
- 14.17 · Birleşim sonrası `make -k -j1 -o selfhost/konak.kem calistir_dosya_parca117 calistir_masa_eslik117` tamamlandı. Eşlik ARM64 61,34 sn, x86_64 60,43 sn. Her iki mimaride 18 pencereyi iki girdiyle yöneten senaryo ve ikinci açılış geçti. Dört dakikalık sınır her mimari için ayrı korundu.
- `git fetch origin` sonrasında üç birleşim ucu da dalda. `git diff --name-only origin/main` devralınan çalışmalarla 319 yol gösteriyor. `git diff --name-only 6d714bff` içinden önceden var olan görev dosyası ayrıldığında kalan 30 yolun hepsi kapsam içinde. Haritalar ayrı teslim commit'inde. Görevde ek havuz veya yeni derleyici kusuru kaydı yok.
