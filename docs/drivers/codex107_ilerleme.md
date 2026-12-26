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
