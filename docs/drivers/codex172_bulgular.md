# H0 · C karşılaştırmasının bulguları

[Özet](codex172_hiz.md) · [Ham ölçümler](codex172_olcum.tsv) · [İlerleme](../../otomasyon/chatgpt/codex172_ilerleme.md)

## Öncelik sırası

Aşağıdaki sıra her işin **kendi deney boyunda** kazanılan kullanıcı CPU süresine göre.
Aynı işlemcide farklı zamanda koşulan karşı deneyin kendi temiz KEMGU ikilisi taban
alındı. Özet tablodaki sürelerden çıkarma yapılmadı. Her sütun üç örneğin en
küçüğünü verir. Adımlar soldan sağa birikimli. Değişen kodun iki küçük ve tam
boy çıktısı da temiz kodla eşit. Sekiz işin tümünde K/C > 1,30, yedisinde K/G de
bu sınırı aştı. Ölçümde yanlış program sonucu veya derleyici çökmesi görülmedi.

| Sıra | İş | Temiz ms | Geçici IR adımları ve kalan ms | Toplam fark ms |
|---:|---|---:|---|---:|
| 1 | Özyineleme | 516,190 | Yerel bölge yerine çağıranın bölgesi 59,378 | 456,812 |
| 2 | Yapı dizisi | 469,294 | Sabit öğe genişliği 160,661 → indis dalını çıkar 77,555 | 391,739 |
| 3 | İç içe yapı | 458,494 | Sabit öğe genişliği 167,966 → indis dalını çıkar 79,746 | 378,748 |
| 4 | Matris | 490,792 | İndis dalını çıkar 144,460 → birleşik çarpma ve toplamaya izin ver 124,666 | 366,126 |
| 5 | Karma tablo | 127,923 | Genişlik 116,051 → indis 125,433 → işaretsiz bölüm ve kalan 76,453 | 51,470 |
| 6 | Elek | 133,487 | Genişlik 130,854 → indis 108,570 → önceden ayrılan alana doğrudan ekle 86,629 | 46,858 |
| 7 | Hızlı sıralama | 112,735 | Genişlik 100,256 → indis 84,169 | 28,566 |
| 8 | JSON altkümesi | 114,305 | Bilinen metin uzunluğu içinde doğrudan bayt oku 94,185 | 20,120 |

### Kanıt ve yorum

- **Özyineleme.** `fib` gövdesinde bir `kdl_bolge_olustur`, iki dönüş yolunda
  birer `kdl_bolge_serbest` var. Gövdede tahsis yok. İki alt çağrıya gelen
  bölgeyi iletmek sürenin %88,5'ini kaldırdı. Bu fark LLVM'nin artık
  uygulayabildiği çağrı iyileştirmelerini de içerir.
- **Yapılar.** Tek güncelleme çiftinde yedi `kdl.al.y1`, iki `kdl.yaz.y2`
  var. Yardımcılar `icmp ult` ile indisi, `icmp eq` ile öğe boyunu denetliyor.
  İkinci dalın genel yolu `kdl.kopya` çağırıyor. Ölçülen 308,633 ve 290,528 ms
  kazanım genişlik dalını sabitlemenin etkisi. Genel yolun her erişimde
  çalıştığı sonucuna varılamaz. İndis dalının da çıkarılması 83,106 ve
  88,220 ms daha kazandırdı. Clang `-O2 -S -emit-llvm` çıktısında vektör
  hesap komutu sayısı düz C'de 6, temiz K'de 0, son deneyde 4. Aynı son IR
  `-fno-vectorize -fno-slp-vectorize` ile 110,643 ve 113,634 ms.
  Vektörleşmenin 33,088 ve 33,888 ms katkısı toplam farkın içindedir.
- **Matris.** En iç döngüde iki `kdl.al.i64`, bir `kdl.yaz.i64`, skaler
  `fmul` ve `fadd` var. C'de iki vektör `llvm.fmuladd.v2f64` çağrısı var.
  Sınır dalları kaldırılınca dört vektör aritmetik komutu çıktı. Bu IR'ın
  SIMD kapalı süresi 335,972 ms, açık süreye farkı 191,512 ms. Ardından
  `contract` 19,794 ms kazandırdı. Bu veriler tam temsil edilen küçük
  tamsayılar. Genel kayan noktalı kodda yuvarlama farklı olabilir.
- **Karma tablo.** İndis dalını ayrıca kaldırmak **9,382 ms kaybettirdi**.
  Asıl katkı üç `srem` ve bir `sdiv` için işaret bilgisinden geldi.
  Tohum pozitif ve yineleme 16384 modunda, bu işte ara değerler negatif olamaz.
- **Elek ve sıralama.** Okuma ve yazma yardımcılarındaki genişlik ve indis
  dalları ayrı değiştirildi. Elekte `kdl.ekle.i32` içindeki kapasite ve
  genişlik sınamaları ayrıca ölçüldü. Tam n göz ayrılıyor, n kez ekleniyor.
  Sıralamanın özyinelemeli gövdesinde Fibonacci'deki bölge çifti yok.
- **JSON.** Yalnız iç içe sayısal diziler okunuyor. İki `kdl.bayt_g` çağrı
  noktası da boyu bilinen metinde çalışıyor. Yardımcıda önbellek sınırı
  ve `kdl.bayt_ilerle` yolu var. Bilinen aralıkta doğrudan okuma %17,6 kazandırdı.
  Tam JSON dilinin maliyetine genellenemez.

Bu değişiklikler yalnız deney girdileri için geçerli. Ürün için öncelik,
gerekmeyen bölgeyi ispatla elemek ve döngüye girmeden önce sabit genişlik ile
erişilen aralığı doğrulamak. Eşdeğer denetimler korunmalı. Deneylerin
kazançları birbirine eklenemez. Özellikle elek indis adımında yayılım %28,8,
matris indis adımında %25,7. Küçük farkların sıralaması değişebilir.

## Yerleşikler ve standart eşlem

`python3 -B tools/hiz/mikro.py` 4096 işlemden oluşan blokları çoğaltır.
Her blokta tohum değişir. Döngü, hazırlık ve sonuç toplama dahil. Metin
işlemlerinde çıktı boyu ve bir bayt okunur. Eşlem `stdlib/eslem.kem` içindeki
128 anahtarlı doğrusal sözlüktür. Ana karşılaştırmadaki karma tablo ayrıdır.
Her işte iki küçük örnek ve ölçülen toplam Python hesabıyla doğrulandı.

| En pahalı on işlem | İşlem sayısı | En az ns/işlem | Üç kullanıcı örneği, µs |
|---|---:|---:|---|
| Eşlemde olmayan anahtarı ara | 1048576 | 66,872 | 73456, 74003, 70120 |
| Metin değiştir | 1572864 | 45,301 | 73667, 74404, 71252 |
| Eşlemde bul | 2097152 | 35,676 | 76107, 76578, 74819 |
| Eşlemde güncelle ve oku | 2359296 | 34,075 | 81743, 80417, 80393 |
| Büyük harfe çevir | 2359296 | 34,013 | 84505, 80247, 82487 |
| Küçük harfe çevir | 2621440 | 28,881 | 75709, 80084, 78694 |
| Metin birleştir | 7602176 | 11,398 | 89538, 88702, 86648 |
| Tamsayıyı metne çevir | 6553600 | 10,271 | 67893, 67312, 67493 |
| Metni kırp | 6291456 | 10,163 | 63938, 66046, 66719 |
| Metni kes | 8388608 | 10,051 | 85059, 84318, 84675 |

Kalan üç işlemde metinden tamsayıya dönüşüm 3,118 ns, boş diziden başlayarak
ekleme ve okuma 0,615 ns, 4096 göz önceden ayrıldığında 0,603 ns.
Son iki ölçüm 142606336 işlemde sırasıyla 87768 ve 86027 µs.
Büyüme maliyeti bütün eklemelere dağılmıştır. Aradaki fark küçük.

## Yeniden ölçme

Depo kökünde, Linux'ta çalıştırılır. Makineye ait tavanlar
[burada](../../tests/hiz172/tavan.tsv), iş boyutları ve küçük örnekler
[iş listesinde](../../tests/hiz172/isler.tsv). Kök Makefile değiştirilmedi.
Sürücü alt yapımı konak grubundan `calistir_hiz172` hedefine ulaşır.

```sh
make -j2 build/kemgu build/kdl_runtime.o build/kdl_runtime_mmio.o
make -f Makefile -f tests/drivers/mk/172-hiz.mk calistir_hiz172
python3 -B tools/hiz/duman.py
python3 -B tools/hiz/ir.py
python3 -B tools/hiz/ir.py --boz
python3 -B tools/hiz/kapi.py --tur 20
python3 -B tools/hiz/kapi.py --kalibre
```

Son iki komut ilk satırda benzersiz bir dizin basar.
`python3 -B tools/hiz/rapor.py DİZİN` ilgili dizindeki örnekleri özetler.
Kalibrasyon yalnız geçici dizine yeni tavan önerir. Ölçüm kapısı izlenen
dosyaları güncellemez. Kalıcı bir iyileşmede aynı makine ve seçeneklerle
yeniden ölçüp tavanı düşürün.

- Her `.kem.in` gövdesine aynı argüman okuma ve yazdırma kodu eklenir.
  `build/kemgu --check` ve `--llvm` çalışır. Clang 18.1.3 iki dili de
  `-O2` ile derler. KEMGU normal `build/kdl_runtime.o` ile bağlanır.
  Dosya boyutu semboller dahil diskteki bayt sayısıdır. Statik çalışma
  zamanı maliyetini de içerir. C dizilerinde G kipinde `GOZ` indisleri
  işaretsiz karşılaştırır. Derleyici kanıtladığı denetimi kaldırabilir.
  G bütün dil garantilerini modellemez.
- Her ikili için küçük işte 11 ve 24 tohumları hem birbirinden farklı hem
  Python hesabına eşit olmalı. Büyük işte 24 kullanılır. Tüm örneklerin
  standart çıktısı bayt bayt eşit olmalı ve kayıtlı sonucu vermeli.
  SHA-256 dört baytlık tam mesajın sekiz sözcüğünü XOR ile katlayıp
  sonraki mesaja geçirir. Küçük örnekte her tur Python hashlib ile hesaplanır.
  Dosya işi yalnız özel dizindeki 8192 baytlık metni okur. Görev ve ana
  iş parçacığı aynı CPU'yu paylaşır.
- Donanım sayacı erişimi kapalıydı. En hızlı çekirdek türünde tek CPU'ya
  sabitlenir. Küçük C başlatıcı `wait4` ile her çocuğun kullanıcı ve
  sistem sürelerini, tepe RSS'ini ayrı alır. Tabloda yayılım
  `100 × (en büyük / en küçük − 1)`. Taban, düz C tamsayı döngüsünün
  75281 µs süresidir. Aynı tabana bölünen iki sürenin oranında bu çarpan
  sadeleşir. Kapı her işte doğrudan aynı işin C ve G sürelerini kullanır.
  Sıra her örnekte döner. Sistemde bekleme ile çekirdek süresi oran dışında.
  Örneğin sayı dönüşümünde en hızlı K örneği 73994 µs kullanıcı yanında
  51601 µs sistem süresi harcadı. Duvar süresinde aynı avantaj beklenmemeli.

## Kapı ve bozma

Her iki oran için tavan kalibrasyon oranının 1,15 katıdır. Kısa örnekte
üç kipin her birinde aynı sayıda çağrı biriktirilerek 50 ms aşılır.
İki örnekle başlayan kapı bir aşım görürse bağımsız üç, yine aşarsa beş
örnekle doğrular. Her grupta en düşük kullanıcı süreleri karşılaştırılır.
Bu üç grubun her birinde en az bir oran tavanı aşarsa iş kırmızı olur.
Yanlış çıktı hemen reddedilir. İki oran da tabanın %90'ından düşükse
tavanı yeniden değerlendirme uyarısı çıkar.

İlk sürümde 2 ve 3 örnekle 20 turun 7'sinde ilk aşım oldu.
17. turda beş Fibonacci süresi de 613–623 ms aralığında kaldı.
Tek yanlış kırmızı 1/20 (%5). Beş örneklik üçüncü doğrulamayı ekledikten
sonra aynı tavanlarla **ayrı bir 20 tur** ölçüldü. Her seride ikililer bir kez
derlendi, CPU 19'a sabitlendi. Son seride 440 işten 7'si ilk aşım verdi
(5 özyineleme, 1 elek, 1 sayı). Bunlar 6 tura dağıldı ve hepsi ikinci grupta
geçti. **0/20 yanlış kırmızı** gözlendi. Bu seride üçüncü gruba gerek kalmadı,
dolayısıyla değişikliğin etkisini tek başına bu sonuçla ispatlamak mümkün değil.
Turlar derleme hariç 15,98–33,94 sn sürdü.

| Geçici IR değişikliği | İş | Temiz K/C | Son grupta K/C ve K/G | Karar |
|---|---|---:|---:|---|
| Döngü gövdesine bölge aç ve kapat | Tamsayı | 1,003 | 1,887 / 1,922 | Kırmızı |
| Boyu yeniden yükle ve indisi ikinci kez denetle | Genel kap | 1,117 | 2,299 / 2,240 | Kırmızı |
| Her hızlı okumada dört baytı geçici göze kopyala | Karma tablo | 1,664 | 5,532 / 5,521 | Kırmızı |

İlk bozma koşusunda ölçücü değişiklik adını K kipi sanıp durdu. Bu sonuç
sayılmadı. Bozuk ikili artık özel dizinde temiz ikilinin yerine geçiyor.
Çift denetim ilk denenen karma tabloda 1,860 / 1,926 ile tavan altında
kaldı. Genel kap her adımda okuyor ve yazıyor. Aynı ikinci denetim burada
üç grupta da yakalandı. İkinci boy yükü `volatile` ile korunuyor.
Üç değişikliğin de iyileştirilmiş IR'da kaldığı ve çıktıyı koruduğu ayrıca
denetlenir. Bozma ve uzun ölçüm normal hız kapısının dışında çağrılır.
