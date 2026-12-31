# Dalga 184 ilerlemesi

Yerel dal `codex/dalga184`, görev `b7fdf8848`, kod tabanı `3575b9f33`.
Paralel koşum eki gereği yalnız bölüm kapıları ve ortak denetimler var.
Tam, geniş ve dayanıklılık takımları ile geniş seçici çalıştırılmadı.
Derleme sınırı `make -j2`, aynı anda en çok iki QEMU. Ağ karşı ucu
yalnız dinamik 127.0.0.1 portu. Geçici imajlar bu ağacın build dizininde.

## Konuk araçları ve terminal

- Başlangıçta günlük masa 127 her iki mimaride 30 iş geçti.
- ARM64 için ir_elf kurulumu eski x86 kısıtına takıldı. Kurulu süreçte
  ELF başlığını düzeltmek tek başına yetmedi. Metin yazan küçük program
  139 ile çıktı. Bağlayıcı, ELF ve dizgi adresi artık aynı tabanı kullanıyor.
  Model B yolunun tabanı ayrı kaldı.
- QEMU'da hatalı kaynakta T002, düzeltmeden sonra iki mimaride de
  ekranda deneme ve FAT üzerinde hedef ELF görüldü. ARM64 21712,
  x86_64 22913 bayt. Denetim şablonundaki iki hedef çifti ayrıca sayılıyor.

## Gerçek imajlar ve hata yolları

- a ve b için FAT ilk açılışta dolduruldu. Yalnız b varsa da imaj dolar.
  Dolu disk ve EFI izin hatası için kullanılan ilk yapay dönüşler kaldırıldı.
  Her iki mimaride de üç kaydetme hatası, yer açma, kaydetme ve tekrar
  okuma geçti. Var olan hedef için Dosyalar da ayrıca denetlendi.
- c için doğru metni izleyen komut istemi zorunlu tutulunca ARM64'te
  yanlış kodla çıkış görüldü. Gizli bölge argümanı kaldırıldı, iki konukta
  da program çıktısı ve sonraki satır doğrulandı.
- d için ARM64 ses çıkışındaki eksik hizmet C184-001 olarak kaydedildi.
  x86_64'te gerçek HDA çıkışı WAV dosyasına yazıldı ve ton ölçüldü.
- e için ARM64 çekirdek bellek sınırı C184-002 olarak ayrıldı. İki konukta
  da yarıda kesilen aktarımın ardından aynı oturumda yeniden deneme geçti.
- f için aynı hesaba ikinci parola girişi ve iki ayar baytının doğrulanması
  iki konukta da geçti. Ayarlar değiştirilmeden önceki diğer işler aynı
  veri imajını kullandı. ARM64 ağ işi ayrı imajda koştu.

## Ara kapılar

| Kapı | Sonuç |
|---|---|
| calistir_kullanici_metin | 0 |
| calistir_bm_x86_surec_abi | 0, 10 açılış |
| calistir_bm_x86_boru | 0, 333 sn, konuk derleme ve ret korpusları dahil |
| calistir_arm_masa103 | 0, açılış, klavye, dosya, izleme, 100 pencere turu |
| calistir_gunluk_masa127 | 0, ARM64 806 olay, x86_64 805 olay, her birinde 30 iş |
| calistir_chatgpt_kopru | 0, 322 sınama |
| calistir_kapi_kayit ve calistir_kapi178 | İlk harita desen çakışması giderildi, ikisi de 0 |
| calistir_kapi_butcesi | İlk ayrı sınıf yerine 179 gibi kurulu iki mimari kapısına bağlandı, 0 |
| calistir_kapi_kapsam ve calistir_tarif_tasinabilir | İkisi de 0 |
| calistir_belge154 ve lint | İkisi de 0 |
| calistir_sabotaj158 ve calistir_uretilenler | İlk koşumlar bayat envanter ve yüzey haritasında durdu. Yenileme en sonda. |

## Ek sınamalar

- İlk x86_64 b koşumunda belge ve kaynak denetimi geçti, fakat kapanışta
  günlük uyarısı çıktı. Disk tamamen doluyken açılış kaydı yaratılamıyor.
  Önce açılış uyarısı, sonra kapanış çıktısının tamamı denetlendi. Altı iş
  birlikte ARM64'te 60,65 sn, x86_64'te 79,22 sn sürdü. Bu süreler doğrudan
  Python koşumunun süreleri, make kapısının süreleri ayrıca ölçüldü.
- Normal ve küçük ARM64 imajlarıyla C184-002 ve C184-003 tekrarlandı.
  İlki ağ aygıtıyla girişte bellek paniği, ikincisi ağsız Düzenle açılışında 139.
- ARM64 üzerinde F8, Ctrl+H, büyütme ve F3 girdilerini ayrı ayrı düşürme,
  aynı uzunluktaki kaynak ve HTTP baytlarını değiştirme deneylerinin altısı
  beklenen noktada 1 döndürdü. Geçici deneme dosyaları yalnız build içinde.
- ARM64'te ek 117 kapısı ilk turda PID onayını göremedi. İki aşağı oka
  ayrı seçim işareti denetimleri eklendi. Bekleme sınırları korunuyor.
- Hız 179 önceden derlenmiş ARM imajıyla 83 sn sürdü ve 0 döndürdü.
  Kapı bütçesi birim sınamalarından shellcheck isteyen tek örnek araç
  kurulu olmadığı için atlandı. Çekirdek açılış çıktısındaki 1 GiB üstü
  bellek deneyi küçük QEMU yapılandırmasında atlanıyor. 184 işlerinin hiçbiri
  atlanmadı.

## Teslim ölçümü

29 Aralık 2026, yerel saatle yaklaşık 20.56–21.38. Görev commit'i korunuyor.
`make -j2 calistir_akis184` iki mimari birlikte **80 sn**, çıkış 0.
ELF önbelleği sıcaktı. Boş önbellekle üç dakika sınırı ölçülmedi.
ARM64 Python koşumu 38,47 sn, x86_64 79,46 sn. Her iş sonunda tek
pencere kaldı. Masaüstü kapandığında süreç, ek tutamaç ve soket sıfırdı.
Boş çerçeve başlangıç ve bitişte ARM64 için 3584, x86_64 için 40700.

- 117 tekrarı iki mimaride geçti (111 sn). 117 ve 179 tekrarlarında
  `make -j1 D84_ARM_HAZIR=1` ile bu ağaçta daha önce üretilen ARM
  imajı kullanıldı. ARM ağ kapısı 352 sn, Model B için 123 örnek geçti.
- Yenileme sonunda calistir_sabotaj158, calistir_uretilenler,
  calistir_belge_baglari, calistir_belge154, calistir_kapi_kayit,
  calistir_kapi178, calistir_kapi_kapsam, calistir_kapi_butcesi,
  calistir_tarif_tasinabilir ve lint ayrı ayrı 0 döndürdü. 154 ve 178
  için kök Makefile ile tests/drivers/Makefile.drivers birlikte okundu.
- 65 türev güncel. Sabotaj envanterinde 845 kayıt, 121 statik çözümsüz
  aday ve 0 hata var. 184'ün üç adayı, tekil olduğu koşumda doğrulanan
  pencere sayacı eklemesi ve iki iş sıralama işlemidir. Geniş koşum kaydı
  uyarısı paralel koşum eki nedeniyle korunuyor.
- Kılavuzun kısayolları mevcut metinle eşleşti. Ortak belge envanterinde
  her yol bir kez yer alır. Yeni kök veya belgeler Markdown dosyası
  olmadığından 184 TSV'si yalnız başlık içerir.
- Değişen tüm yollar görev kapsamı içinde. Son commit yalnız araçların
  ürettiği yüzey haritası ile sabotaj envanterine ayrıldı. Yerel dalda
  birleştirme, rebase, push veya PR yapılmadı.
