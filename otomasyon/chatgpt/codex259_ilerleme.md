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

5. 21.05 · Üretim çekirdeklerinde --olc --incele 13,39 sn,
   --olc 12,92 sn. 40 + 8 ortak, 3 ortak tuş, PC 17 ek tuş.
   Dört FAT sonucu aynı. ARM seri okları, Ctrl+R, Ctrl+K, Tab ve
   UTF-8 geri silme farkı doğrudan ölçüldü. En yüksek üç ELF
   sayımı iki kez aynı, ARM 23183/23487/24557, PC 26043/26415/27827.
   Seçim test_tumu.

6. 21.06 · calistir_kabuk259 12,40 sn, toplam 14 sn. Geçici konuk
   girdisinde wc -c, iki Ankara araması, geçerli DNS, iç betik $2
   ve ek x ile iki tarafta 14/20/21/39, betik 1, tuş 1 kırmızı,
   make rc=2. Geri alındı. İlk kayıt ve 178 denemesi henüz izlenmeyen
   docs/drivers/codex259* satırını reddetti. C259-001…004 kaydından
   sonra 1318 canlı satır ve 1064 kapı, 178'de 10 test ve 4 bozma
   geçti. Kapsam 631/631, taşınabilir tarif 227 dosya. Seçim 15
   hedefe çıktı. Paralel ek uyarınca şemsiyeler yerine kendi kapıları
   ve ekin belirttiği hedefler koşuluyor.

Ek tur 2 · 21.08 · 19, 20 ve 21 düz aramaları için ortak bul
önek tablosu. ARM 14274/13235/14242, PC 15885/14854/16200.
Eski ve yeni sürümde 13 ek arama geçti. Küçük eşleşmeyen ASCII
desende ek iş var (ARM 4965 → 5073, PC 5632 → 6083).

Ek tur 3 · 21.09 · Aynı üç işte düz deseni ayrıca Regex olarak
derlemeyi kaldırdım. ARM 6724/5788/6685, PC 7494/7127/8008.
Eşleşmeyen ASCII 3903 ve 4705'e indi. İki tabloda 40/40 + 8/8 +
13/13, tuşlar 3/3 ve 20/20, 19,03 sn. Ölçüm duvar süresi değil.
