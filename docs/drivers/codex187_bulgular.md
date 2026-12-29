# Dalga 187 · JSON, metin arama ve sayı yazma

ARM64 Linux, 29 Aralık 2026. Görev tabanı `29288a01d`.
[İlerleme ve kapı sonuçları](../../otomasyon/chatgpt/codex187_ilerleme.md)

## Hız

Sekiz işin tamamında eski KEMGU'ya göre hız arttı. En büyük fark sabit
ASCII deseninde görüldü. Kaçışsız dizgide, bayt saymada, regex ve geniş
üslü sayılarda aşağıdaki dar C döngüleri hâlâ daha hızlı.

| İş | Düz C MB/sn | Eski KEMGU MB/sn | Yeni KEMGU MB/sn | Yeni / eski | Yeni hızın C'ye göre farkı |
|---|---:|---:|---:|---:|---:|
| JSON, 8192 ASCII baytı | 2508,9 | 186,9 | 378,0 | 2,02× | −84,9% |
| JSON, 513 sayılık dizi | 35,0 | 28,7 | 108,1 | 3,77× | +209,2% |
| Alt dizgi, üç bayt | 762,0 | 459,0 | 1249,9 | 2,72× | +64,0% |
| Tek bayt konumu | 761,1 | 1250,2 | 3341,5 | 2,67× | +339,1% |
| Tek bayt sayısı | 20517,6 | 3080,0 | 3450,2 | 1,12× | −83,2% |
| Regex, sabit sınıf | 3730,8 | 79,2 | 850,1 | 10,73× | −77,2% |
| İkili64, sekizde birler | 45,1 | 34,9 | 91,0 | 2,61× | +101,8% |
| İkili64, geniş üs | 43,6 | 15,2 | 27,8 | 1,83× | −36,1% |

[Ölçüm](../../tests/hiz187/olc.py) her işi aynı çekirdekte (19) üç
sürüm arasında sıra değiştirerek yedi kez koşar. Her örnek en az 50 ms
işlemci süresi, tabloda en iyi hız. Yük ortalamaları (1/5/15 dk)
29,10/31,24/28,52 ile başladı, 30,20/31,37/28,62 ile bitti. Derleme
Clang -O3, ortak çalışma zamanı nesnesi. MB = 10⁶ bayt. Her çağrıda
sonuç kontrolü, KEMGU tarafında bölge açma ve kapama dahildir.

[Karşılıklar](../../tests/hiz187/olc.c) yalnız bu girdileri kapsar.
JSON okuma ve tekrar yazma birlikte ölçülür. C tek düz dizgi veya
tek katlı sayı dizisini işler, sayılar için strtod ve %.17g kullanır.
Arama ve regex girdisi 8195 bayt, eşleşme sonda. C aramada memcmp,
saymada basit döngü, regex için üç baytlık koşul kullanır. KEMGU regex
ölçümü desen derlemeyi içerir. Sayı yazımında her iki tarafa aynı iş
miktarını vermek için 256 sayının %.17g çıktı boyu esas alındı. C
gösterimi daha fazla basamak içerebilir. Bu sonuçlar simdjson veya
başka bir üçüncü taraf kitaplığıyla karşılaştırma sayılmaz.

## Değişen yollar

1. [JSON](../../stdlib/json.kem) her tam 16 bayt için bir sınıf saklar.
   Tırnak, ters bölü, denetim ve UTF-8 baytları ikinci evrede incelenir.
   Ayraç sınıfı kısa tamsayılar için kullanılabilir, dizgi içindeki ayraç
   yapıya dönüşmez. Eksik son blok skalerdir. Kaçışsız dizgi, kapanışa
   kadar başlangıç ve uzunlukla taşınır. İlk kaçışta tampon açılır.
   Üssüz en çok 15 rakam için pay ve payda kesindir, yalnız bölme
   yuvarlanır. Tamsayı sınırları ve zor ondalıklar eski denetimden geçer.
   Bileşik değer yazıcısı tek büyüyen tamponu korur. Sabit gösterimi
   15 rakam içinde kesinleşen kısa ondalıklar doğrudan tampona gider.
2. [Düz desen aramasında](../../stdlib/regex.kem) `alt_dizgi_ara` ilk
   bayt konumunu, `bayt_say` işaretli tam8 hedefinin sayısını verir.
   Boş alt dizgi sıfırda bulunur. Tabanın eşdeğerleri `metin.indeks`
   ve `metin.say` idi. O modüle ve mevcut çağıranlarına dokunulmadı.
   En az 1024 baytta 64 örneğin frekanslarıyla iki konum seçilir.
   Her 16 başlangıç için iki yükün aynı şeritleri sınanır. Doğrulamaya
   ayrılan toplam n bayt bitince kalan bölüm KMP ile taranır. En kötü
   süre O(n+m), önek tablosu O(m). Saymada dört blok birleştirilir,
   yatay toplam en çok 64 olur.
3. [Regex](../../stdlib/regex.kem) sabit uzunluklu, yakalamasız,
   yalnız ASCII sabit ve pozitif sınıflardan oluşan en çok 63 komutluk
   dizilerde Shift-And kullanır. Tablo 128 × 8 bayt. Diğer desenlerde
   zorunlu ilk ASCII kümesi varsa yalnız canlı kol yokken atlanır.
   Boş eşleşme, dallanma, Unicode ve yakalama için mevcut Pike motoru
   korunur. Program ve derinlik sınırları değişmedi.
4. [Sayı yazıcısında](../../stdlib/json.kem) `kesirli32_kisa` ve
   `kesirli64_kisa` en az anlamlı ondalık basamakla geri dönüşü sağlar.
   Orta noktalar çift anlamlıya aittir. İkinin kuvvetlerinde alt
   komşuya olan uzaklık ayrıca hesaplanır. Geniş üslerde
   beş gözede yüksek basamakları tutmak yeterliyse tam çarpım atlanır.
   Kırpma hatası 19. rakama taşınabilecekse tam sayı hesabına dönülür.
   Sıfırın işareti ve sonlu olmayan değerler yerleşiğe bırakılır.
   Tabanın %.15g ile %.17g arasındaki biçim tercihi her zaman en kısa
   sonucu vermez. JSON'un bayt eşliği için eski biçim korunur. Yeni
   en kısa yazıcılar deney koşucusundan doğrudan çağrılır.
   Okumada JSON dışındaki
   `metin_kesirli` yerleşiği çalışma zamanında kalır.

### Genel arayüz sınırı

Dört izinli modülün genel bildirimleri tabanla aynıdır. Arama ve
en kısa yazım yardımcıları, onları kullanan modüllerin içindedir.
`regex.ara` düz ASCII desenlerinde bayt çifti aramasına, `tum_bul` ve
`degistir` tek ASCII karakterinde sonuç kapasitesini hesaplamak için
bayt sayımına gider. `json.yaz` aynı aralık hesabının uyum kipini
kullanır. Alt normal sayılarda, gösterimi hassasiyete bağlı üslerde
ve en yakın ondalık aralık dışındaysa yerleşiğe döner.

`arama.kem` genel dizilerde arama, `kesir.kem` rasyonel sayılar içindir.
Bu iki dosyanın ilk denemedeki ekleri tüketici modüllere taşındı.
Genel işlev eklemek, kapsam dışındaki sözleşme ve modül testlerini de
değiştirmeyi gerektiriyordu. Doğrudan arama ve sayı satırları iç
yardımcıları ölçer. Mevcut `metin` ve çalışma zamanı çağrılarının
hızlandığı sonucuna varılamaz.

## Kanıtı yeniden üretme

```sh
make -j2 -f Makefile -f tests/drivers/mk/187-hiz.mk calistir_hiz187
python3 -B tests/hiz187/boz.py
python3 -B tests/hiz187/eslik.py
python3 -B tests/hiz187/sayi.py
python3 -B tests/hiz187/olc.py
```

[Kapı](../../tests/hiz187/kapi.py) geçici LLVM çıktısında dizi vektör
yüklerini, metin ve sayı dönüşümlerini, KMP, Pike ve aralık işlemlerini
sayar. Git geçmişi gerektirmez. [Bozma deneyi](../../tests/hiz187/boz.py)
kütüphanenin geçici kopyasında 15 değişiklik yapar. Her biri derlendi ve
reddedildi. [Eşlik](../../tests/hiz187/eslik.py) ile süre deneyi tabanı
yerel Git nesnesinden okur. 150280 JSON, 30002 arama ve 20000 regex
girdisinin tamamı eşleşti. Buna ham bozuk UTF-8, 128/129 kap, kaçış,
artık girdi, sayı taşması, grup yuvaları, tüm eşleşmeler ve değiştirme
dahildir. JSON'da 50000 geçerli ve 50000 sonuna artık eklenmiş örneğin
etiketleri ayrıca denetlendi.

[Sayı deneyi](../../tests/hiz187/sayi.py) iki işarette tüm sonlu üs
alanları için uç anlamlıları, komşularını ve 20 rastgele anlamlıyı
dener. Toplam 12750 ikili32 ve 102350 ikili64 girdisi. Bu, 2³² bit
düzeninin örneklemesidir. C kâhini %.17g, strtod ve strtof ile,
KEMGU da kendi okuyucusuyla geri dönüşü denetler. En kısa ondalık
değer ikili64'te Python repr, ikili32'de 1–9 basamaklı aday ve
komşularıyla karşılaştırılır. Ayrıca JSON uyum çıktısı doğrudan eski
yerleşikle karşılaştırılır. Aynı sınamanın her üste 200 rastgele
anlamlı alan geniş koşumu 104550 ikili32 ve 839270 ikili64 değerde geçti.

```sh
PYTHONPATH=tests/hiz187 python3 -B - <<'PYTHON'
from pathlib import Path
from tempfile import TemporaryDirectory
from sayi import sinama
with TemporaryDirectory(dir="build") as d:
    sinama(Path(d), 200)
PYTHON
```

## Sınırlar ve küçük örnekler

### C187-001 · Sahipli metin dilimi

```kemgu
işlev dilim(b: Dizi<tam8>) -> metin { ver metin_baytlardan(b, 1, 3); }
işlev main() -> tam32 {
    değişken b = metin_baytlari("xabc!");
    değişken s = dilim(b);
    b[1] = 90;
    yazdir(s);
    ver 0;
}
```

`build/kemgu --llvm build/187dilim.kem` çıktısında
`kdl_metin_baytlardan_r` çağrısı var. Bağlanan örnek `abc` yazdı.
Kaynak değişikliği sonucu etkilemiyor. NUL sonlandırmalı genel
`JsonDeger::Metin` sonucunda bir kopya kalır. Kopyasız olan kısım
ayrıştırma sırasında tutulan aralıktır.

### C187-002 · Şerit maskesi

```kemgu
işlev maske(v: vektör<tam8, 16>) -> tam32 {
    ver vektor_maske(vektor_esit(v, v));
}
```

`build/kemgu --check build/187maske.kem` çıkış 1, T002, bu ad tanımlı
değil. Vektör karşılaştırma sonucunu tek tamsayı maskesine indiren
yerleşik bulunmadı. Mevcut indirgeme ve aday blokta skaler doğrulama
kullanıldı. İki kayıt da mevcut arayüzlerin sınırlarını gösteriyor.
