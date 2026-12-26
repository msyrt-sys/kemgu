# Dalga 107 ilerleme kaydı

26 Aralık 2026, İstanbul. Taban `origin/entegre/105` (5fdf7fb2), görev
78cc2d2f. Yalnız yalıtılmış QEMU, TCG x86 ve yerel ARM koşucusu kullanılıyor.
Deneyler 8 GiB kapsamlarında, make en çok üç işçiyle koşuyor.

## A — PXE ve HTTP

- 13.56–14.06. USB'de süreç zamanlamasını eski çekirdekte 8042 açık ve
  kapalı olarak karşılaştırdım. 8042 kapalıyken dinleyici açılmadı.
- 14.05. PXE kapısı 67 saniyede geçti. USB'den 1, adla 200 ve hizmet
  betiğinden 1 tam yanıt alındı. Her sonlandırmada 0 süreç, 0 FD, 0 soket.
  NVMe 8, USB 46 okuma yaptı. İki yazma sayacı da 0.
- 14.03. Bir saatlik gerçek zamanlı koşu başladı. Yapay altmış dakikalık
  dizide iş başına 1 KiB, 101,12 bayt/dk eğimle kırmızı (sınır 10,73).
- 14.06. `make test_secili TABAN=origin/entegre/105` için seçicinin sabit
  -j10 isteği yerel make sarmalayıcısında -j1 ile sınırlandı. ARM FAT
  kabuk geçti. Sonraki kapı iki üretilen haritanın eski olduğunu bildirdi.
  Ortak tablolar kapanışa kadar yenilenmedi.
- 14.13. İlk koşuyu onuncu dakikada kestim. Kabuk tur bölgesindeki
  bloklar iş başına 1 KiB yapay sızıntıdan daha fazla dalgalanıyordu.
  180 hızlandırılmış örnekte ham değerlerden geçici kapasiteyi ayırdım.
  İlk iş yüküyle tek seferlik 32.784 bayt artıştan sonra 171 örnek sabit.
- 14.17. İki ısınma turu ile yeniden başlatılan kapı her dakikayı
  gerçek süresinde bekliyor. Isınma örnekleri karara girmiyor.
- 14.22. `make -j1 -k calistir_arm_surec103 calistir_arm_sabotaj103 calistir_ag104 calistir_ag105 calistir_arm_smp105 program103_iki_mimari` yeşil. Son kapıda 74/74 çıktı ve dönüş kodu eşit.
- 14.27. /ev bağını fiziksel disk takma adından ayırdım. Önceki
  çekirdekte 10/10 dakika sabit kaynak kaydını gördükten sonra bu
  koşuyu durdurdum. Son çekirdekle `make -j1 calistir_uzun107` başladı.

## B — Gecikme

- 14.18. Önceki ve yeni kullanıcı ELF'leriyle yedi RGB alanı eşleşti.
  Yalnız sabit PSF hedefini önbelleğe alma deneyi yarar göstermedi.
  Ortak kâhinde bu değişikliği bırakmadım.
- 14.26. `python3 -u tests/qemu/gecikme107.py build/codegen --tur 120`
  137,78/242,48 ms. Aynı yük altında sondasız `omur105.py build/codegen x86_64 --sure 90 --aralik 0`
  500 turda 163,91/308,34 ms verdi. Süre hedefleri bu koşuda tutmadı.
- 14.28. `make -j1 calistir_gecikme107` yeni çekirdekte geçti.
- 14.29. B için seçici 19 kısa kapı seçti. `UEFI_ACILIS_ISCISI=1 make -j1 test_secili TABAN=origin/entegre/105` başladı. Tüm seçici çağrıları aynı -j1 sarmalayıcısını kullanıyor.

## C — Seri masaüstü ve uzun oturum

- 14.23. Sekiz menü satırı varsayımı yanlış uygulamayı açtı. Seri
  kâhin başlık ve içerik farkını yakaladı. Menü düğmesi ve Enter ile
  ilk uygulamayı seçen sürücü iki turu geçti.
- 14.29. `make -j1 calistir_pxe107 D105_GIRDI=seri` geçti. İki kısa
  kapı sıralı 109,4 sn sürdü. İlk açılış ve dört pencere durumunda
  toplam 20 bölge karması bağımsız PSF modeliyle aynı. NVMe ve USB
  yazma sayaçları sıfır. Kapı kayıt denetimi ve lint107 geçti.
- 14.30. B sonrasındaki bbe67ac6 arşivi, aynı derleyici, ARM imajı ve
  x86 nesneleri ile `build/o107` içine kopyalandı. İki uzun komut
  `make -j1 -n calistir_omur105_8s` tarifinden alındı. Üç konuk
  sınırı nedeniyle çok konuklu kontroller önce çalışacak.
- 14.31. B seçimi ağ 105, ARM FAT, belge ve betik 105 kontrollerini geçti.
  Üretilen kılavuz, dizin ve iki harita eski olduğu için durdu.

## D — Kılavuz ve sürüm notları

- 14.31. Hizmet imajını, geçici depoyu ve seri ekran özetlerini yazdım.
  Kılavuzda kullanılan örnek PID 2, kapıdaki ikinci dinleyicidir.
  `make -j1 calistir_surum105` 13 maddeyi doğruladı. Kılavuz dizini
  son üretimde yenilenecek.

## E — Kapılar

- 14.31. Yalnız make, Python, kabuk ve temel metin araçlarının olduğu
  `build/yok107` PATH ile pxe107, gecikme107, sabotaj107 ve uzun107
  kapılarının her biri ATLANDI yazdı. Toplam dönüş kodu 0.
- 14.33. `make -j1 -k calistir_arm_masa103 calistir_arm_oturum104 calistir_ayar104 calistir_arm_sabotaj104 olcum104_iki_mimari calistir_betik105 calistir_arm_sabotaj105` yeşil.
- 14.34. `make -j1 calistir_sabotaj107` 171 sn, yeşil. Tek tek
  derlenen yazılabilir kök, dilimsiz USB hizmeti, sürekli bütün menüyü
  çizme ve örtülen satırı onarmama bozmaları yakalandı. Eksik tur, ileri
  sıçrayan süre, geri dönen konuk saati, açılış ve panik örnekleri reddedildi.
- 14.35 ve 14.38. C ve D için tabandan seçili koşular da yalnız
  yenileme bekleyen dört çıktıdan dolayı durdu.
- 14.37. `make -j1 calistir_sftp105` iki konukla 146 sn, yeşil.
- 14.38. `git fetch origin`, `git merge origin/main` ve
  `git merge origin/entegre/105` sonrası iki dal da güncel. Tek
  `make -j1 uretilenler_yenile` çağrısında 4 dosya yenilendi.
  Yalnız üretici çıktıları 552f1947 içinde.
- 14.40. `make -j1 -k calistir_kapi_kayit calistir_uretilenler calistir_chatgpt_kopru lint`
  878 kayıt, 65 dosya, kart ve 322 köprü testi, dönüş 0.
- 14.41. Ayrı kopyada önceden derlenen çekirdek ve derleyiciyle
  `calistir_omur105 D105_SURE=90` iki mimaride geçti. Her birinde yedi
  tur. ARM64 85,25/100,98 ms ve x86 158,80/194,31 ms, FD 0. Bu kısa
  denemede eğim kararı çıkmadı. Varsayılan iki saatlik koşu ayrı yapılmadı.
- 14.42. `make -j1 calistir_kilavuz` iki imajda 35 komutun çıktılarını doğruladı.
- 15.03. Son üretimden sonra seçici `origin/entegre/105` tabanında
  20 kapı buldu. `make -j1 test_secili TABAN=origin/entegre/105`
  23 dk 43 sn, dönüş 0. Tam takım ve geniş şemsiyeler çalıştırılmadı.
- 15.07. Son ikiliyle x86_64 oturumu 180 saniyede 1.054 tur,
  ortanca 159,76 ms ve p99 296,50 ms. Ayrı kopyadaki 90 saniyelik
  denemede de ortanca sınırı aşıldı.
- 15.28. `make -j1 calistir_uzun107` 60 dk 57 sn, yeşil. Altı iş
  yükü ve 60 HTTP örneği tamamlandı. Dört kaynak eğimi de sıfır.
  Aynı kayıtta yapay 1 KiB/iş kırmızı. NVMe 5 ve USB 28 okuma,
  iki aygıtta da 0 yazma.
- 15.30. `make -j1 calistir_x86_masaustu_pxe` geçti. 50 geçişte
  iki yığın eğimi de 0. On masaüstü adımında USB ile seri özetler aynı.
- 15.30.24. `calistir_omur105_8s` hedefinin iki 28.800 sn komutu ayrı
  kopyada paralel başlatıldı. Her biri 8 GiB sınırında, iki konuk.
  Hizmetler `kc107-omur-aarch64` ve `kc107-omur-x86_64`.
  Kayıtlar `build/o107/build/aarch64.log` ve `build/o107/build/x86_64.log`.
  Bunlar yerel ve git dışında. Saatlik eğimler için ilk 60 örnek
  ısınma sayılır. Uzun koşuların henüz kabul sonucu yok.
- 15.31. Son fetch ve iki merge güncel. Görev commit'inden sonra
  değişen 23 dosya izinli. `git diff --name-only origin/main` 89 dosya
  gösteriyor. 66 yol yalnız devralınan farkta. Özellikle LOOP, görev
  dosyaları ve süreç ömrü kodunda bu dalganın değişikliği yok.
- 15.32. Teslim anındaki son tamamlanmış dakikalar aşağıda.
  aarch64 için 120.5 sn, 9 tur, 2664 boş çerçeve, 0 FD.
  p50 ve p99 64.77 ve 113.83 ms. Kalan süre yaklaşık 478 dk.
  x86_64 için 120.5 sn, 9 tur, 37084 boş çerçeve, 0 FD.
  p50 ve p99 177.52 ve 234.52 ms. Kalan süre yaklaşık 478 dk.
