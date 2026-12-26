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
