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

2. 20.56 · Açılmayan dosya ile bozuk -n ayrıldı. grep bilinmeyen
   seçenek ve eksik desen için ayrı yol gösteriyor. Önce 38/40,
   her mimaride dört ileti reddi. Sonra 40/40, 17,87 sn.
   Bozuk sayı ve üst sınır tanıları korundu. Seçim test_tumu.

3. 21.03 · PC tuşları 15/20 → 20/20. Ctrl+R, Ctrl+K, boruda baslat
   programı tamamlama, başarısız ve başarılı geçmiş sorgusundan sonra
   durum kodu. ARM ortak tuşlar 3/3, iki konuk 40/40, toplam 12,34 sn.
   ARM'ın ayrı seri döngüsü bu değişikliği kullanmıyor. Seçim test_tumu.

4. 21.04 · Her mimaride sekiz ek betik adımı doğru (11,43 sn).
   İç çağrıdan dönüşte $1, koşullu döngü içindeki liste, işlevin
   dönüş kodu, -e ile ELF hatası ve değişkenle yönlendirme. Konuk
   betiklerinde $1 → $2, süt → bal, 9 → 8 ve once → fark
   aynı koşumda 1, 2, 4 ve 5. adımları iki mimaride reddettirdi.
   Seçim test_tumu.
