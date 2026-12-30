# Dalga 259 ilerlemesi

30 Aralık 2026, TSİ. Başlangıç 20.50. Dal codex/dalga259, h0/k120
808494326, görev d69f670c2. Yerel build/d259 günlükleri, make -j1,
seri TCG. Bölüm sonlarında test_secili için önce
`python3 -B tools/kapi/kapi_secici.py --taban h0/k120` ile seçim okundu.
Paralel koşum eki tam, geniş ve dayanıklılık takımlarını yasaklıyor.

1. 20.54 · calistir_kem_os_arm ve onbellek197_pc rc=0. İlk keşif
   ARM 34, PC 39. ARM yerleşik grep seçenekleri okumuyor, PC doğrudan
   ELF bitişinde ayrıca PID basıyor. Aynı programları çağıran 40 işte
   ARM 40, PC 31. 17–23, 26 ve 27'de açık baslat yönlendirmesi kırmızı.
   Üç FAT dosyası iki konukta doğrulandı. Seçim test_tumu, koşulmadı.

   x86_64'te baslat öneki komut ve joker ayrımından önce çıkarıldı.
   Üretim kabuğu 2ccfb706e75e ile 40/40 + 40/40, 11,36 sn.
