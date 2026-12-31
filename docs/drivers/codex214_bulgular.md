# Dalga 214 · Tanılar, derleme süresi ve durağan veri

- 8.000 tanı 394,429 ms'den 37,668 ms'ye indi. Tepe bellek 448 KiB arttı.
- 754 dosyada tanılar, iki çıplak hedefte 579'ar dosyanın sonuçları tabanla aynı.
- Derleyicinin kendi kaynağında %0,22 fark ölçüldü. %15 hedefine ulaşılamadı.
- G632'nin 768 öğeli örneği 19,3 kat, G652'nin 4096 baytlık örneği 1,53 kat hızlandı.
- G653'ün üç kapısı tabanda yeşil. G610 için C214-001 önerisi açık.

## Önce ve sonra

Beş tekrarda en kısa CPU süresi (ms) ve en yüksek yerleşik bellek (KiB).
Her satırda aynı girdi kullanıldı. Tanılar içinde değişen geçici dizin adı
özet alınırken iki tarafta aynı adla gösterildi.

| Girdi | Önce ms | Sonra ms | Önce KiB | Sonra KiB |
|---|---:|---:|---:|---:|
| codegen.kem | 454,804 | 453,821 | 92936 | 93172 |
| masaustu | 260,223 | 258,157 | 80908 | 81024 |
| dosyalar | 39,242 | 38,784 | 22912 | 22960 |
| sunucu | 129,253 | 128,688 | 70592 | 70644 |
| tablo | 34,634 | 34,601 | 20672 | 20724 |
| goster | 55,576 | 55,367 | 33152 | 33204 |
| 1000 T002 | 11,628 | 5,708 | 4224 | 4564 |
| 2000 T002 | 33,741 | 10,778 | 5340 | 5684 |
| 4000 T002 | 108,335 | 19,461 | 7424 | 7764 |
| 8000 T002 | 394,429 | 37,668 | 11732 | 12180 |

Son iki satırda tanı sayısı iki katına çıkınca süre katsayısı 3,64'ten
1,94'e indi. Derleyici ile beş programdaki farkların tamamı %3 sınırının
altında. %15 hedefi için 386,583 ms gerekiyordu. Kalan fark 67,238 ms.
Beş kullanıcı IR'ı aynı. Derleyici IR'ında [2, 4, 8, 16] tablosu durağan oldu.

## Ölçümü tekrarlama

ARM64 Linux, clang 18, kök yapımın eski tohumdan kurduğu -O2 LTO ikilileri.
Taban e19e1e199, görev e87894f07. Taban ikilisini değişiklikten önce
`build/d214/taban` adıyla, aynı kaynak girdisini `build/d214/taban.kem`
adıyla sakladım. CPU 19'a sabitledim. Süre, KEMGU işleminin kaynak okumadan
IR veya tanı üretiminin sonuna kadar kullanıcı ve sistem sürelerinin toplamı.
Küçük GNU time ara süreci de süreye dahil. Clang ve bağlama hariç.
GNU time ile yalnız derleyici için en büyük RSS alındı. Doğrudan Python
alt sürecinin yüksek su izi küçük derlemelerde üst sürecin belleğini taşıyordu.
Kullanıcı kaynakları `test/kullanici` altında doğrudan yer alan programlardan
bayt sayısına göre seçilir. Birleşik kaynak ve bayraklar `surec_elf.py`
tarifinden gelir. İki ikilinin sırası her tekrarda değişir.

```bash
/home/msyrt/sinirli.sh python3 -B tests/derleme214/olcum.py build/d214/taban build/kemgu --kaynak build/d214/taban.kem
/home/msyrt/sinirli.sh taskset -c 19 python3 -B tests/derleme214/profil.py build/d214/taban build/d214/taban.kem 50
/home/msyrt/sinirli.sh python3 -B tests/derleme214/deney.py build/d214/taban build/kemgu
/home/msyrt/sinirli.sh python3 -B tests/derleme214/eslik.py build/d214/taban build/kemgu
/home/msyrt/sinirli.sh make -j2 -f Makefile -f tests/drivers/mk/214-derleme.mk calistir_derleme214
```

## Tanı yolu

Önce her baskıda 0'dan satır başına gidiliyor, sonra önceki kayıtlar
tek tek karşılaştırılıyordu. Yeni satır dizini gerektikçe ileri gidiyor.
LF, CRLF, tek CR ve geçersiz baytta kesme eski işlevle aynı. Modül değişince
modül dizini sıfırlanıyor. İnsan çıktısı, döküm ve LSP ilk kaydı açık
adreslemeyle saklıyor. Eşitlikte satır, sütun ve kodun tamamı,
insan çıktısındaki T040 için ayrıca dosya karşılaştırılıyor.
Kayda alma ve baskı sırası değişmedi. Sıralama geçişi yoktu.

Karma maliyeti beklenen durumda doğrusal. Birçok anahtarın aynı yuvaya
düştüğü uç durumda bu garanti yok. Ek iletiler ikili arama kullanıyor.
Modül aralıkları ve kısa adların taramaları kaldı. Çok sayıda dosyalı
tanılarda aynı hızlanma ölçülmedi.

## Profil ve ek havuz

Donanım sayaçları kapalıydı. Linux glibc profil(3) ile ikilinin metin
bölümünde 50 derlemede 1864 örnek toplandı. Yüzdeler simgede geçirilen
örneklerin oranı. İçe alınmış kod çağıranın hanesinde, paylaşımlı
kitaplıklar ve çekirdekte geçen süre paydanın dışında.

| Simge | Örnek | % |
|---|---:|---:|
| kh_ara | 255 | 13,68 |
| lex_et | 73 | 3,92 |
| kdl_bolge_ayir_dene | 62 | 3,33 |
| kdl_tahliye_metin | 41 | 2,20 |
| kontrol_dugum_ic | 36 | 1,93 |
| kdl_dizi_olustur | 34 | 1,82 |
| satir_sonu_mu | 31 | 1,66 |
| cagri_adi_mi | 31 | 1,66 |
| yaz_str | 30 | 1,61 |
| ifade_uret_ic | 29 | 1,56 |

Çağrı sayılarını süre ölçümünden ayrı topladım. Taban ve adayın
`build/codegen.ll` kopyalarında her doğrudan `kh_ara` ve `kdl_dizi_olustur`
çağrısının önüne çağrı yerine özgü sayaç ekledim. İkisine de aynı taban
kaynağını verdim. Çıkışta sayaçları çağıran ve çağrılan simgeye göre topladım.

Tabanda 3.254.139 kh_ara çağrısının
1.351.094'ü adn_bul'dan geldi. 1.182.439 dizi kuruluşunun 61.505'i
ayrılmış ad aramasındaydı. Aynı 41 ad bayt uzunluğuna göre denetlenince
bu geçici listelerin tamamı kalktı. Aynı girdide `kdl_dizi_olustur` çağrısı
1.182.439'dan 1.121.964'e indi (%5,11). Bu sayı çağrı sayısındaki azalmayı
gösteriyor. Süre kazancı %3'ün altında kaldı. Harfler ve eşitlik koşulları aynı.

İlk turda buna eklenen son ad önbelleği ve tek baytlı satır sonu
denemesiyle 460,061 → 451,601 ms ölçüldü. %1,84 eşik altında, bu iki
deneme çıkarıldı. %15 için tek başına en büyük simgedeki bütün maliyeti
kaldırmak bile örnek dağılımına göre yetersiz kalır. Bölge ve tahliye
işlevleri izin dışında.

İkinci ve üçüncü turda her değişikliği ayrı bir geçici derleyiciye
uyguladım. Hızlı eleme için hepsini aynı kurucu ve clang -O0 ile kurdum.
CPU 19'da dört tekrarın en küçüğü, aynı güncel kaynak, her defasında aynı
IR. Bu turdaki 1316,779 ms denetim süresi LTO tablosuyla kıyaslanamaz.

| Alan | İkinci tur, ms | Üçüncü tur, ms |
|---|---|---|
| kh_ara | İlk kova için maske 1335,929 | Tek tablo okuması 1344,431 |
| lex_et | Satır sonu baytını bir kez oku 1341,410 | Boşlukta satır sonu sorgusunu geç 1344,254 |
| Metin ayırma | 10 ve üstünde tam_metin 1318,120 | 100 ve üstünde tam_metin 1342,670 |

Altı denemeden hiçbiri kalmadı. Maske yalnız iki kuvveti kapasitede
eşdeğer olabilir. Tek kaynakta aynı IR üretmesi genellenebilir bir kanıt sağlamaz.

## G632 ve G652

Yedi tekrarın en kısa CPU süresi (ms), aynı derleyici bayrakları
(`--llvm --tahliye`), clang -O2 ve aynı çalışma zamanı. Süre programı
başlatmayı da içerir. Her koşuda tam çıktıyı Python hesaplıyor.
Tablo sonuçlarında dizinin her öğesinden yararlanılıyor. Metin örneğinde
yeni metnin uzunluğu toplanıyor. Bunlar ilgili yolların küçük deneyleri.
JSON veya düzenli ifade kitaplığının tamamı için hız oranı vermiyorlar.

| Deney | Çağrı | Önce | Sonra |
|---|---:|---:|---:|
| 768 tamsayı | 15000 | 7,538 | 0,391 |
| 64 tamsayı | 150000 | 10,328 | 1,113 |
| 8 tamsayı | 600000 | 20,451 | 3,658 |
| 4096 bayt | 12000 | 1,940 | 1,271 |
| 65536 bayt | 800 | 1,834 | 1,298 |
| 256 bayt | 180000 | 3,996 | 3,045 |

### Durağan dizi

Yalnız konakta, bir yerel değişkeni başlatan boş olmayan dizide, her öğe
TK_TAM ise mevcut salt okuma kanıtı uygulanır. Öğeler bildirimin
çözülmüş genişliğiyle yazılır. Başlık ve veri iki özel LLVM sabitidir.
İkisi de program sonuna dek canlı kalır, bölge alanı boş kalır. Eski
dizi okuma işlemi ve sınır paniği aynen kullanılır.

| Kullanım | Karar ve gerekçe |
|---|---|
| Büyütme veya öğeye yazma | Yazma ve kapasite değişimi salt okuma kanıtını düşürür. Büyüyebilen başlık bölgesinde kalır. |
| Diziyle `ver` | Çağıran yazabilir. Her çağrı yeni dizi alır. Bir öğeyi döndürmek serbesttir. |
| Yapı alanı | Alan ileride değişebilir. Dizinin alana aktarımı salt okuma sayılmaz. |
| Görev | Yakalanan dizi başka bir yürütme bağlamına gidebilir. Eski yol kullanılır. |
| Kapanış | Kapanışın ömrü ve sonraki kullanımları bilinmez. Adayı yakalamak yeterli ret sebebidir. |
| Takma ad | Başka bağa yazma ve değişebilir başvuru reddedilir. Doğrudan okuma veya mevcut kanıtla yalnız okuyan parametre gerekir. |

Hesaplanan öğe, işaret değiştirme, açık dönüşüm, belirsiz çağrı ve
kanıtsız bağlar kapsam dışında. İlk öğede 2³³ bulunan 64 bit dizi ve
sınır dışı okuma ayrıca çalıştırıldı. Sekiz işaretli ve işaretsiz türde
8, 16, 32 ve 64 bitlik en büyük değerler de doğrulandı.

### Son metin dönüşü

Yalnız üst blokta açıkça Dizi&lt;tam8&gt; olarak tanımlanan taze
`dizi_olustur` sonucunu, son deyimde doğrudan sıfırdan tam boya döndüren
işlevler adaydır. Arada dizinin doğrudan ilkel erişimleri kabul edilir.
Başvuru, takma ad, başka işleve dizi aktarımı, kapanış, belirsiz denetim
akışı veya dönüşten sonra yaşayacak dizi durumunda dönüşüm yapılmaz.
Boş dizi literaliyle başlayanlar ve diziye yardımcı işlevden yazan
`json.yaz` gibi çağrılar bu dar kanıtın dışında kalıyor.

İlk pozitif kapasiteye taşma yoksa bir bayt eklenir. Başlıktaki mantıksal
kapasite eski değerine döner, büyüme eşiği değişmez. İlk tahsis başarısızsa
pay yoktur. Büyüme aynı adreste olabilir. Bu nedenle ilk NUL payı yalnız
kapasite hâlâ ilk değerdeyse kullanılabilir. Büyüyen tampon için boyun
kapasiteden küçük olması gerekir. Bayt genişliği, boş olmayan veri işaretçisi
ve hedefle aynı bölge ayrıca denetlenir. Diğer hallerde eski kopya çağrısı
çalışır. İç NUL kesmesi ve son NUL korunur.

14 ilk kapasite ve 0–69 uzunluk için 980 çiftin her birinde bütün çıktı
baytları, dönüş kodu ve hata akışı denetlendi. Taban ve son derleyiciyle,
olağan ve `--tahliye` kiplerinde, clang -O0 ve -O2 ile sonuçlar aynı.
Yeni kapı bu taramayı -O2 ile iki kipte de yineliyor.

## Kapıların ayırt ettiği durumlar

- Karışık CR, LF, CRLF ve aynı kovadaki iki T002 için beklenen iki akış
  doğrudan üretildi. Önceki satırı göstermek ve karma çakışmasını eşit
  saymak ayrı ayrı testi düşürdü. Yinelemeyi basmak 45 dosyada fark verdi.
- Ayrılmış adlardan birini değiştirmek 41 satırlık T024 denetimini düşürdü.
- Dizi kanıtını atlamak sabit veri başvurularını 4'ten 18'e çıkardı.
- Bölge denetimini etkisizleştirmek, takma adı kabul etmek, NUL yerine
  1 yazmak ve büyümüş dolu tamponu paylı saymak ayrı ayrı kırmızı oldu.
  Son deneyde yalnız hızlı dala geçici bir çıktı çağrısı eklenir. Üç
  yerine beş işaret görünmesi, olağan çıktının tek başına yakalayamadığı
  yanlış yol seçimini gösterdi.

## Önceki kırmızılar

G653'teki üç belirti e19e1e199 üzerinde tekrarlanmadı. Geçici öğe
adresini dönüşten sonra okuyan sınama 42d5931ba ile değişmiş.
İç içe eşleşme örneğine kapsayıcı kol 1213e80f4 ile gelmiş.
Üretecin kapanış kopyasına atamayı yalnız olumsuz durumda üretmesi
be0b94e55 ile sağlanmış. Bu dosyaların hiçbiri değiştirilmedi.

G610'da örtük x86 bayrakları mevcut. Tanınmayan bozulan adının
tanısız kabulü için [C214-001](codex214_yamalar/C214-001.md) örneği ve
önerisi bırakıldı. Kapı sonuçları [ilerleme kaydında](../../otomasyon/chatgpt/codex214_ilerleme.md).
