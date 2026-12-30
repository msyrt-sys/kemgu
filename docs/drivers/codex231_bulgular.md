# Dalga 231 — Masaüstü çizimi
İlk çizimde konuk komutları ARM64'te %18,6, x86_64'te %17,1 azaldı.
Bir satır kaydırmada azalma %29,0 ve %29,4, menü açmada %63,3 ve %70,8.
Serbest imleç hareketinde arka plan taraması sıfır. İki üretim ELF'i de 1572864 baytın altında.
İki mimaride 12'şer ekran ve ARM64'te 10000 olay boyunca tüm pikseller eşit.

## Ölçüm yöntemi

Taban `a3d28d855`, kaynak `test/kullanici/masaustu.kem`. Tek vCPU,
QEMU TCG, 1280 × 800 ve yüzde 100 ölçek. `tests/masa231/olc231.py`,
Dalga 218'in geçici ELF'ini, konuk giriş döngüsünü ve Dalga 207 sayacını
kullanıyor. Her pencere iki zaman okuması arasındaki kullanıcı ELF'i
komutlarını kapsıyor. Çekirdek, aygıt beklemesi ve QMP karşılaştırması
hariç. Saat ve yük göstergeleri sabit. Dönemsel yenileme ve açılış
animasyonu kapalı. İlk çizim, hasar tamponunu kurmadan hemen önce başlar
ve ilk olay bekleme noktasında biter. İşletim sistemi açılışı ölçülmedi.

Sunum sayısı dikdörtgenler, satırlar ve çubuk hücrelerinin ekrana verdiği
piksel sayısıdır. Aynı piksel iki çağrıda yer alıyorsa ikisi de sayılır.
Ayrı ekran temizleme çağrısı dahil değildir. Tarama, arka plan
bileştiricisinin işlediği dikdörtgenlerin alan toplamıdır. Menü ve görev
çubuğu ayrı sunulur. Komut farkı %3'ün altındaysa kazanç sütunu boştur.
Fiziksel bant genişliği, kare hızı ve giriş gecikmesi bu ölçümden çıkmaz.

| Olay | ARM64 komut | Azalma | x86_64 komut | Azalma | Sunulan piksel | Taranan piksel |
|---|---:|---:|---:|---:|---:|---:|
| İlk çizim | 8675104 → 7062797 | %18,6 | 9256366 → 7677515 | %17,1 | 1024000 | 993280 → 993280 |
| Başlığı tut | 110357 → 107158 | — | 112913 → 109601 | — | 22 | 22 → 22 |
| Pencereyi taşı | 5629257 → 4758461 | %15,5 | 6027701 → 5172017 | %14,2 | 297944 | 549464 → 549464 |
| Bırak | 12880 → 12884 | — | 12359 → 12397 | — | 0 | 0 → 0 |
| İmleci taşı | 130807 → 15465 | %88,2 | 133478 → 15747 | %88,2 | 28 | 28 → 0 |
| Menüyü aç | 458367 → 168254 | %63,3 | 506628 → 147762 | %70,8 | 63600 | 0 → 0 |
| Menüyü kapat | 1547837 → 1248623 | %19,3 | 1659898 → 1357215 | %18,2 | 63600 | 63600 → 63600 |
| Belgeyi aç | 12143118 → 9955177 | %18,0 | 13300681 → 10949216 | %17,7 | 550360 | 519640 → 519640 |
| Sayfa aşağı | 6113795 → 4436328 | %27,4 | 6696916 → 4838448 | %27,8 | 77568 | 107136 → 107136 |
| Bir satır kaydır | 5833593 → 4144591 | %29,0 | 6376720 → 4504989 | %29,4 | 78208 | 107648 → 107648 |
| Metin üstünde imleç | 97445 → 21069 | %78,4 | 100581 → 21345 | %78,8 | 28 | 28 → 0 |
| Ekran köşesi | 72344 → 20380 | %71,8 | 74964 → 20477 | %72,7 | 22 | 22 → 0 |

## Uygulama

- İçerik güncellemeleri üst pencerelerin kenarlarında şeritlere ayrılır.
  Küçültülmüş, kapalı veya farklı masaüstündeki pencereler örtü sayılmaz.
  Çerçeve ve gölgeyi etkileyen taşıma, boyut ve odak değişikliği kendi
  hasar hesabını korur. 300 × 200 pencerede tam örtü 60000 → 0, kısmi
  örtü 60000 → 30000 piksel. Kısmi 8 × 8 bloklar gerektiğinde yeniden
  sunulur. Görünür her pikselin renginin değiştiği varsayılmıyor.
- Aynı pencerede satır ve sütun aralığı sabitken glif adresi ve iki renk
  ilk taramada çözülür. Yeni karede ve pencere değişiminde anahtar
  sıfırlanır. Her hücre için bir tam64 ve iki tam32 saklanır. Kırpılan
  hücreler ve büyütülmüş metin genel yoldan çizilir. Hizalı yüzeylerde
  sekiz baytlık kopya ve dolgu zaten vardı. Dolgu artık döngü başına
  sekiz çift piksel yazar. Kısa, hizasız ve örtüşen işlemlerin geri
  dönüş yolları korunur.
- İmlecin altında kalan renkler 196 baytlık bir yüzeyde tutulur.
  Serbest harekette önce eski artı silinir. Yeni konum izde yoksa RGB
  satırı okunur. Okuma başarısızsa veya iz, ölçek ya da katman koşulları
  uygun değilse olağan bileştirme kullanılır. RGB okumasının çekirdek
  maliyeti komut sütununa dahil değildir.
- İkinci turda en pahalı belge açma, ilk çizim ve taşıma için simgelerin
  sınırı konum değişiminde hesaplandı ve dolgu döngüsü genişletildi.
  Üçüncü turda aynı üç işlem için 8 × 8 denetimini açmak, iz indisini
  artırarak taşımak ve satır yüzeyini döngü dışına almak iki mimaride de
  %3 eşiğine ulaşmadı. Bu denemeler çıkarıldı. Menüdeki gerileme için
  çubukla ortak renk tablosu kullanıldı. Tam sığan etiketlerin her harfi
  bir kez çözülüyor. Kısa satır ve taşan etiketler eski yoldan çiziliyor.

İlk turda 8 × 8 bloğun dört piksel çiftini XOR ile karşılaştırma denemesi
açılışı ARM64'te 8675104 → 8697858, x86_64'te 9256366 → 9882381
komuta çıkardı. Çıkarıldı. İkinci turda ayrı dolgu ölçümü 669892 →
457159 komut oldu. Üçüncü turda yukarıdaki üç pahalı olayda en iyi ek
azalma %1'in altındaydı. Menü açma ilk turda x86_64'te 561823 komuta
yükselmişti. Ortak renk tablosuyla bu gerileme kapandı.

## Boyut ve eşlik

Ölçüm kodu derleyicinin ürettiği işlevleri değiştiriyor. Üçüncü turun
x86_64 ölçüm ELF'i 1564104 baytken üretim dosyası 1596840 bayttı.
Yazma işlemini ayrı bir işleve taşımak dosyayı küçültmedi. İki yenileme
döngüsünde terminal değişiklikleri artık çizimden önce tek yazmada
toplanıyor. Üretim dosyaları ARM64'te 1409808 → 1352464, x86_64'te
1596840 → 1551784 bayt. Sınır hesabına ELF başlıkları ve semboller dahil.

- Her mimaride 12 ekranın RGB baytları önce tam çizimle tek tek, sonra
  tabanın aynı mimarideki QMP görüntüsünün SHA-256 özetiyle karşılaştırılır.
  Tabanın iki mimarideki özetleri ayrıdır. Son baytın bir bitini değiştirmek
  hem özeti hem (1279,799) pikselini bozar. Her olayda komut ve sunum
  tavanlarını bir aşmak ve arka plan taramasının sıfır olma koşulunu ters
  çevirmek ayrı ayrı reddedilir. ELF için sınır ve sınır artı bir sınanır.
- ARM64'te iki terminal, 104 × 80 piksellik iki RAM paneli ve tohum 231.
  Konum, sıra, küçültme, hücre, tema, komşu imleç hareketleri ve köşeler
  dahil 10000 olay. Bir panel gerçek kısmi sunumları alıyor. Öbür panel
  her seferinde bütün satırları yeniden kuruyor. Her olay sonunda 8320
  pikselin tamamı karşılaştırılıyor. Son pikseli bozmak son çifti bulduruyor.
  Bu sınama 10000 tam boy QMP görüntüsü veya 10000 farklı tohum içermiyor.
- Örtüyü yok sayma ve görünür şeritten sütun eksiltme sırasıyla 61 ve 63
  çıkışlarıyla yakalandı. Dalga 218'in 100000 durumluk yüzey testinde
  kopya, dolgu ve gri karışım bozmaları 51, 52, 53 verdi.

- Tam panelin içerik, simge, glif ve dolgu geri çağrılarını ayrıca
  `a3d28d855` sürümünden alarak aynı 10000 olayı tekrar koştum.
  83200000 pikselin tamamı eşit çıktı.
- Beş geçici ELF ayrı ayrı derlendi. Simgeyi kaldırmak açılışta, menü
  harflerini kaldırmak menü açıldığında taban özetini değiştirdi.
  Rengi değişen bloğu atlamak taşımada (96,64), önbellekteki glifi
  silmek açılışta (833,131), eski imleci beyaz bırakmak harekette
  (244,165) noktasında tam çizimden ayrıldı.

## Yeniden koşma

Kök dizinde derleyici, ARM çekirdeği ve x86_64 konuk bağımlılıkları
hazırlandıktan sonra aşağıdaki hedefler sırayla çalıştırılır. Hazır
çekirdek işaretini yalnız aynı kaynakla kurulan imaj için kullanın.

```sh
make -j1 calistir_kem_os_arm
make -j1 -f Makefile -f tests/drivers/Makefile.drivers D84_ARM_HAZIR=1 calistir_masa231
make -j1 -f Makefile -f tests/drivers/Makefile.drivers masa231_pc
git show a3d28d855:test/kullanici/masaustu.kem > build/231-eski.kem
/home/msyrt/sinirli.sh python3 -B tests/masa231/dizi.py --taban build/231-eski.kem
/home/msyrt/sinirli.sh python3 -B tests/masa231/boz.py
/home/msyrt/sinirli.sh python3 -B tests/masa231/olc231.py --rgb --kaynak build/231-eski.kem
/home/msyrt/sinirli.sh python3 -B tests/masa231/olc231.py --rgb --x86 --kaynak build/231-eski.kem
```

Son iki komutun RGB231 satırları olay sırasıyla `taban.tsv` dosyasındaki
ARM64 ve x86_64 sütunlarını verir. Ölçüm aracı taban dosyasını değiştirmez.
`calistir_masa231` ARM64 eşlik kapısına, `masa231_pc` seri QMP zincirine
bağlı. PC adımı iki üretim ELF'ini de denetler. Beş ayrı değişmiş ELF'in
derlenmesi ve geçmiş kaynaktan çizim isteğe bağlı ek sınamalardır.

## Kalanlar

Belge açma iki mimaride de en pahalı olay. Taşıma sırasında eski ve yeni
çerçeve için taranan alan sabit kaldı. Menüde, üst katmanlarda ve yakalama
sırasında genel çizim korunuyor. Panelden satır okumanın gerçek aygıt
maliyeti ayrıca ölçülmeli. Doğrulanmış derleyici kusuru bulunmadı.
