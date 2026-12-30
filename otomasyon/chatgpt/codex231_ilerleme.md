# Dalga 231 ilerlemesi

Taban `a3d28d855` (ebeveyn `699d706f7`). Başlangıç 12.38 TSİ.
Paylaşımlı koşumda seri QEMU, make -j1 veya -j2 kullanıldı.
Tam, geniş ve dayanıklılık takımları entegrasyona bırakıldı.

1. 12.41 — ARM64 ve x86_64 TCG, 12 olay × 2, ilk kare dahil
   1280×800 RGB tam çizimle eşit. ARM64 ilk çizim 8675104 komut,
   imleç 130807 komut ve 28 piksel. x86 ilk denemede altı nesne eksikti.
   X86_KAHIN_ON nesnelerini kurduktan sonra koşum geçti. Seçici yeni
   ölçüm dosyasına test_tumu seçtiği için test_secili başlatılmadı.

2. 12.43 — İçerik hasarı artık üstteki opak pencereleri ve değişmeyen
   gölgeyi atlıyor. alan.py 60000 → 0 ve 60000 → 30000 piksel.
   Örtüyü kaldırmak 61, bir sütunu kaybetmek 63 verdi. İki konukta
   12'şer RGB eşit. Dört çiftin XOR denemesi x86 açılışı 9256366 →
   9882381, ARM 8675104 → 8697858 yaptı, çıkarıldı. Seçici test_tumu.

3. 12.45 — Satırı ve kırpma aralığını anahtarlayan glif/renk önbelleği.
   İki konukta 12'şer eşlik, kaydırma ARM 4137106 ve x86 4520867 komut.
   Önbellek isabetinde glifi sıfırlamak ilk karede (833,131) farkı verdi.
   Mevcut sekiz baytlık yolları korudum. piksel.py 100000 durum, kopya,
   dolgu ve karışım bozmaları 51/52/53. Menüde ek çağrı maliyeti var.
   Seçici test_tumu.

4. 12.47 — 196 baytlık imleç altı, iz veya RGB okuması. İki konukta
   12'şer eşlik. İmleç 15441/15732 komut, arka plan 0. Tutma sırasında
   pencere değişebildiğinden bu yolu yalnız serbest harekete daralttım.
   Eski kolu beyaz bırakmak (244,165) farkı verdi. Seçici test_tumu.
   genis.py dolgu 669892, kopya 1079102, gri 1638409 komut, üç tavan geçti.

5. 12.49 — ARM64 TCG 104×80 RAM paneli, 231 tohumlu tek dizide
   10000 olayın her birinden sonra 8320 pikselin tümü eşit. Tam çizim
   yolu satır ve glif deseni önbelleğini atlıyor. Son karede yalnız bir
   tarafta son pikseli değiştirince karşılaştırıcı son çifti buldu.
   Seçici test_tumu. İki mimarinin 12 eski RGB özeti ayrıca alındı.

6. 12.52 — calistir_masa231 ve masa231_pc yeşil. Konuk başına 12
   tam çizim, 12 taban RGB özeti, 36 sınır bozması. İlk ARM süresi
   çekirdeği de yeniden kurunca 78,98 sn oldu. İki geçici ELF hazırlığını
   örtüştürdüm. Komutlar TCG'de, sayaç gerektirmeyen dizide hızlandırıcı
   otomatik. Hazır çekirdek ve ELF isabeti ile 4,37 ve 8,38 sn.
   Seçici test_tumu. Kapı haritası ve üretilenler kapanışta.

7. 12.54 — İkinci tur. En pahalı üç olay belge, açılış ve taşıma.
   Simgelerin zarfı konumla birlikte güncelleniyor. Dolgu döngüsü sekiz
   çift yazıyor. ARM açılış 8517927 → 7062780, taşıma 5475004 → 4758440,
   belge 10125521 → 9955059 (%3 altı). Hazır çekirdek, yeni ELF'lerle
   ARM 43,39 sn, PC 37,17 sn. Her iki kapı ve 10000 olay geçti. Seçici test_tumu.

8. 12.57 — Üçüncü tur. Açılış, belge ve taşıma için döngü açma,
   yüzeyi dışarı alma ve iz indisi denemesi %3 altında kaldı, çıkarıldı.
   Menü etiketinde ortak renk tablosu ve harf başına tek çözüm kaldı.
   x86 menü 506628 → 147751. İki kapı geçti. Seçici test_tumu.
   Ölçüm ELF'i sığdı, ayrıca derlenen üretim x86 ELF'i 1596840 çıktı.

9. 13.02 — Üretim boyutu. Ortak işlev denemesi aynı x86 ELF'ini verdi.
   İki çizim öncesi döngüde oturumu bir kez geri yazınca ARM 1409808 →
   1352464 ve x86 1596840 → 1551784 bayt. masa231_boy her iki üretim
   dosyasını denetliyor. 1572864 geçiyor, bir bayt fazlası reddediliyor.
   Seçici test_tumu. x86 kabuk tahliyesi 150 tekrarda sıfır artış.

10. 13.06 — Son çizimle calistir_masa231 40,71 sn, masa231_pc 29,28 sn.
    Hazır çekirdek, yeni ölçüm ELF'leri, dizi ve üretim ELF'leri önbellekte.
    24/24 taban özeti ve tam çizim eşit, 2 × 36 eşik bozması ve 10000
    RAM ekranı geçti. Ölçüm ELF'leri 1348432 ve 1535432 bayt. ARM kabuk
    tahliyesi 120 × 10, ikinci yarı sıfır büyüme. Tahliyesiz örnek beklendiği
    gibi belleği tüketti. calistir_uyg192, calistir_chatgpt_kopru (323),
    calistir_masa218 ve masa218_pc (50'şer olay) yeşil. Seçici test_tumu.
    Ek bozma betiğinin ilk denemesinde geçici kaynak yerine asıl kaynak
    derlendi. Bu denemeyi saymadım. Artık her bozma dosyadan veriliyor.
