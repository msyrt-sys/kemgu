# Dalga 139 · Masaüstünde eylem, seçim ve odak

Altı uygulama düğmelerini pencerenin üstünde, durum bilgisini altında gösteriyor.
Dört çözünürlükteki 144 GOP karesi geçti, ölçülen en düşük metin karşıtlığı 5,169 oldu.
Dalga 135'in 22 olayında sunulan piksel toplamı %13,175 ve glif toplamı %9,60 azaldı.

## Görüntüler ve ölçü

[Ölçüm tablosu](codex139_ekran/denetim.tsv) her karenin mantıksal konumunu,
boyunu, sütun ve satır sayısını, yazı çarpanını ve denetim sonucunu içerir.
Arayüz ölçeği tüm resmi büyütür. Yazı çarpanı ayrıca uygulanabilir.
GOP gerçek boyutu önyüklemeden okundu. Konuğun bildirdiği geometri,
bağımsız PSF glifleri ve fiziksel piksellerle karşılaştırıldı.
100 denetiminde 1920×1080 kipinin seri özeti mantıksal başlangıcı
(96, 0) fiziksel bellekten okuyor. Gerçek başlık (192, 0) konumunda.
Bu nedenle GOP denetimi ayrıca fiziksel başlık ve araçların sol
320×112 pikselini hem GOP belleğinde hem QEMU görüntüsünde sınar.

| 1280×800 | Dalga 135 | Dalga 139 |
|---|---|---|
| Masaüstü | [Önce](codex139_ekran/once_1280x800_masa.png) | [Sonra](codex139_ekran/sonra_1280x800_masa.png) |
| Terminal | [Önce](codex139_ekran/once_1280x800_terminal.png) | [Sonra](codex139_ekran/sonra_1280x800_terminal.png) |
| Dosyalar | [Önce](codex139_ekran/once_1280x800_dosyalar.png) | [Sonra](codex139_ekran/sonra_1280x800_dosyalar.png) |
| Düzenle | [Önce](codex139_ekran/once_1280x800_duzenle.png) | [Sonra](codex139_ekran/sonra_1280x800_duzenle.png) |
| Görüntüleyici | [Önce](codex139_ekran/once_1280x800_resim.png) | [Sonra](codex139_ekran/sonra_1280x800_resim.png) |
| Ayarlar | [Önce](codex139_ekran/once_1280x800_ayarlar.png) | [Sonra](codex139_ekran/sonra_1280x800_ayarlar.png) |
| Görev yöneticisi | [Önce](codex139_ekran/once_1280x800_gorev.png) | [Sonra](codex139_ekran/sonra_1280x800_gorev.png) |
| Menü | [Önce](codex139_ekran/once_1280x800_menu.png) | [Sonra](codex139_ekran/sonra_1280x800_menu.png) |
| Hata | [Önce](codex139_ekran/once_1280x800_hata.png) | [Sonra](codex139_ekran/sonra_1280x800_hata.png) |

Aynı dokuz çift 1920×1080 ve %200 için de dizinde. Önce görüntüleri
Dalga 135'in son karelerinin bayt kopyaları. Yeni Dosyalar sahnesinde
ilk dosya seçiliyor. 1024×768 ve %200'deki dört dar pencerenin
[Terminal](codex139_ekran/dar_1024x768_terminal.png),
[Dosyalar](codex139_ekran/dar_1024x768_dosyalar.png),
[Ayarlar](codex139_ekran/dar_1024x768_ayarlar.png) ve
[hata](codex139_ekran/dar_1024x768_hata.png) kareleriyle toplam 40 PNG var.

| Ekran | %100 terminal | %200 terminal |
|---|---|---|
| 1024×768 | 82×27 | 62×17 |
| 1280×800 | 98×28 | 78×18 |
| 1366×768 | 104×27 | 82×17 |
| 1920×1080 | 148×40 | 82×24 |

%200'de ilk üç ekranın kullanılabilir mantıksal alanı 80×24 terminal
için gereken 656×472 pikselden en az bir eksende küçük. Metin sarılıyor.
256×216 pencerede 30×8 terminal hücresi var. Dosya adlarında tam glifli
üç nokta ve F1 ile tam ad korunuyor. Dokuz sahnenin yedisi uygulama
pencereli. Masaüstü ve menü iki boyut geçişinde de penceresiz sınanıyor.

## On iki gözlem

1. Araç düğmeleri 1 piksel çerçeve, 8×4 iç pay ve 6 piksel aralık kullanıyor.
   Daraldıkça önce kısayol etiketi, sonra sığmayan düğmeler kalkıyor.
   Düğme içinde basıp dışında bırakmak eylemi iptal ediyor. Kopyala,
   seçimsizken çalışan programı kesmiyor.
2. Ayarlar 24 piksel satır, üç bölüm çizgisi, 10 piksel ara ve 3 piksel
   beyaz seçim şeridi kullanıyor. Değer sütunu 240 pikselde veya dar
   alanda yarı genişlikte. Seçimle birlikte liste kayıyor.
3. Hata ve Onay aynı kutuyu kullanıyor. İki metin alanına ayrı ayrı
   44 glif sığıyor. Dar pencerede her birine iki satır ayrılıyor.
   Enter onaylıyor, Esc vazgeçiyor. Hata ikisiyle de kapanıyor.
4. Dosyalar sol bölmesi 160 piksel, 48 sütunun altında en çok 80 piksel.
   Çizgi bölmenin içinde. Etkin seçim beyaz ve mavi, edilgen seçim koyu.
5. Görev yöneticisi tam adı 168 piksellik sekmeye sığıyor. Çok sayıda
   pencerede açık sekmeler kullanılabilir genişliği paylaşıyor. Kapanmış
   yuvalar ve başka masalar sayılmıyor. Sayılar sağa yaslı, başlık altı
   çizili. Dar alanda bütün sığmayan sayaç sütunları gizleniyor.
6. Menü 200 piksel genişlikte. 26 piksellik satırlar ve 12 piksel sol pay,
   Kapat önünde çizgi, 6 piksel ara ve açık kırmızı etiket var.
7. Terminalde komut alanının üst çizgisi, dolu imleç ve yer varsa sağda
   soluk ipucu var. Komut büyüyünce ipucu kalkıyor.
8. Düzenle 40 piksellik numara şeridiyle açılıyor. 8 piksellik PSF
   ızgarasında çizgiden sonra iki hücre ayrıldı. Ctrl+L ile numaralar
   değiştirilebiliyor.
9. Başlık 28 piksel, iki düğme 22×22 ve ara 4 piksel. Çizim, sekme odağı
   ve fare aynı yarı açık dikdörtgenleri kullanıyor.
10. KEMGU ile ilk sekme arasında 12 piksel var. Ayraçlar ve soluk
    göstergeler saatin yanında. Görev çubuğu 24 piksel kaldı. 16 piksel
    hücre ve iki tarafta 4 piksel payla 1920×1080 ve %200'de 24 satır
    korunuyor.
11. Simgeler 16 piksel içeride, 72 piksel adımlı. Seçili simgede çerçeve
    ve dolgu var.
12. Alt şeritte yol, sayaç veya durum var. Ad, kopyalama hedefi ve arama
    girdileri üstte. Kısayol etiketleri eylem adının yanında.

## Dalga 137 için kullanıcı belgesi notları

- Düzenle satır numaraları açık başlıyor. Ctrl+L görünürlüğü değiştiriyor.
- Terminalde Kopyala yalnız seçimi alıyor. Seçimsiz Ctrl+C hâlâ çalışan
  komutu kesiyor. Yapıştır için Ctrl+V, Geçmiş için PgUp kullanılıyor.
- Dosyalar üst şeridinde Yardım F1, Aç Enter, Görünüm F2, Ara Ctrl+F,
  Dizin F4, Kopya F5, Taşı F6 ve Çöp F7 var. Çöp görünümünde F7 Geri,
  F8 Geri al ve F9 Boşalt oluyor. Yardım ekranından F1 ile dönülüyor.
- Ayarlar içinde F1 Ağ ve Geri arasında geçiyor. Görev yöneticisindeki
  Süre düğmesi F2 ile aynı işi yapıyor. Onay kutularında E/H yolları
  korunuyor. Enter kabul ediyor, Esc vazgeçiyor.
- Dar pencerede yer kalmazsa görünmeyen araçlar için kısayollar
  kullanılabiliyor. Kullanıcı belgelerine dokunulmadı.

## Renk ve davranış denetimleri

Dört temanın 76 metin/zemin çifti en az 5,169, 20 yüzey çifti en az
3,486. Hesap doğrusal sRGB bağıl parlaklığıyla yapılıyor. Önerilen
renklerden bazıları bu eşikleri geçmedi. Örneğin #64748B numara rengi
#223249 zemininde 2,72 düzeyinde kalıyor. Varsayılan ipucu ve satır
numarası rengi #9EB6D0, araç ipucu #B1CCE8 ve çizgi #829AB5 oldu.
Kontrast sayıları paletin ve varsayılan GOP sahnelerinin ölçüsü.
Kullanıcının seçtiği özel duvar kâğıdının her pikseli için garanti yok.

Sekiz kaynak bozmasına ek olarak 135'in 20 bozması dört kipte denendi.
139'un tek piksel bozması iki ölçekte, normal ve dar boyutta 17'şer kez
denendi. Yanlış başlık kenarı, imleç, ipucu, bölme çizgisi, seçili dosya,
numara şeridi, Ayarlar şeridi ve hata kutusu kendi denetimlerinde düştü.
Altı pencere genişliğinde 9.744 konumun kapatma ve küçültme hedefleri
sınandı. ARM64 QEMU’da sanal tabletle 25 düğmeye basıldı, dışarıda bırakınca
eylem tetiklenmedi. Yardım, Ağ, Bul, süre, hata ve onay ayrı ayrı denendi.

## Çizim ve bellek

Taban `1f77e80c`. ARM64 KVM, 1280×800, aynı olay dizisi. Sayaçlar
sunulan yüzeyleri, yeniden sunulan bölgeleri ve boşluk dışındaki glifleri
sayıyor. Maliyet sınırını 22 olayın toplamına uyguladım. Her olaya ayrı
uygulanırsa menü, terminal imleci ve kaydırma %5'i aşıyor.

| Olay | Önce piksel | Sonra piksel | Önce glif | Sonra glif |
|---|---:|---:|---:|---:|
| dosya aç | 1260544 | 831744 | 300 | 185 |
| belge aç | 1260416 | 831616 | 700 | 585 |
| sürükle | 857600 | 857600 | 124 | 121 |
| dosya kapat | 830720 | 830720 | 108 | 105 |
| kapat | 830720 | 830720 | 108 | 105 |
| köşeye | 531632 | 531632 | 67 | 64 |
| terminal | 12544 | 12544 | 2 | 13 |
| imleç | 12544 | 12544 | 2 | 13 |
| dosya seç | 11264 | 9984 | 7 | 7 |
| belge imleci | 256 | 256 | 2 | 2 |
| yaz | 4352 | 4352 | 30 | 30 |
| kaydet | 2048 | 2048 | 10 | 10 |
| tut | 36545 | 36545 | 41 | 41 |
| menü aç | 27648 | 63600 | 119 | 119 |
| menü seç | 4608 | 10400 | 16 | 16 |
| menü kapat | 27648 | 63600 | 5 | 5 |
| bildirim | 7936 | 7936 | 24 | 24 |
| bildirim sonu | 7936 | 7936 | 0 | 0 |
| kaydır | 4096 | 30208 | 32 | 89 |
| saat | 128 | 128 | 1 | 1 |
| başlangıç | 0 | 0 | 0 | 0 |
| bırak | 0 | 0 | 0 | 0 |
| **Toplam** | **5731185** | **4976113** | **1698** | **1535** |

Pencere açılışında son ızgara boyutu ilk sunumdan önce hesaplanıyor.
Dosyalar ve Düzenle açılırken birer 800×536 sunum eksildi.
Menüde daha büyük düğmeler, terminalde ipucu, belgede numara şeridi
ve satırlar kayarken değişen numaralar ek maliyet getiriyor.

ARM64 üretim ELF dosyası 1.202.432 bayttan 1.277.448 bayta çıktı
(+75.016 bayt, %6,24). Kullanıcı yığınının ayırıcı üst sınırı iki
sürümün 100 turluk ölçümünde de 2.385.344 bayt. Bu sayaç serbest
bırakılmış blokları da içeriyor. Canlı nesne sayısını veya tüm sistem
belleğini ölçmüyor. Taban için masaüstü, pencere ve izleme kaynakları
yerel git nesnelerinden build altında ayrı adlarla derlendi.

## Bir saatlik ARM64 oturumu

Aynı KVM konuğunda 100 belge açma, değiştirme, kaydetme ve kapatma
turu tamamlandı. İlk ve son örnek arasında monoton konak saatiyle
3.600,055 saniye geçti. Denetleyici turları yaklaşık 36,36 saniye
aralıklarla başlattı. Dalga 135 ile aynı olayları karşılaştırmak için
saat, sistem göstergeleri ve dönemsel yenilemeler sabitlendi. Ölçüm
aralıklı belge kullanımını kapsıyor. Sürekli yüksek yükü kapsamıyor.

| Tur başına | Taban, 100 hızlı tur | Bir saat, en az | Bir saat, en çok | Son − ilk |
|---|---:|---:|---:|---:|
| Piksel | 2.095.616 | 1.666.816 | 1.666.816 | 0 |
| Glif | 311 | 251 | 251 | 0 |
| Ayırıcı üst sınırı, bayt | 2.385.344 | 2.385.344 | 2.385.344 | 0 |

Üç doğrusal eğim de sıfır. Son olay kimliği 522, konuk dönüş kodu
sıfır. Kapanışta FAT bilgisi ve `/IS/tur.txt` içeriği doğrulandı.
Bu çalışmada C139 numarası gerektiren bir derleyici kusuru gözlenmedi.

## Yeniden çalıştırma

Aşağıdaki iki hedef ayrı ayrı çalışır. Saatlik deney yalnız dayanıklılık
sınıfına bağlıdır. Komutlar depo kökünden çağrılır.

```sh
make -j1 -f Makefile -f tests/drivers/mk/139-masa.mk calistir_masa139
make -j1 -f Makefile -f tests/drivers/mk/139-masa.mk olc_masa139
```

[İlerleme notu](codex139_ilerleme.md) önceki dalgaların kapılarını,
ilk hataları ve tekrar sonuçlarını içerir.
