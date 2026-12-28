| İş | Önce | Sonra | C |
|---|---:|---:|---:|
| bol_metin | 47.544 / 62.628 | 36.751 / 53.020 | — |
| say | 58.108 / 1.824 | 23.756 / 1.828 | — |
| indeks | 81.122 / 28.868 | 40.666 / 28.860 | — |
| son_indeks | 81.734 / 64.868 | 20.052 / 28.868 | — |
| bul_tum | 80.362 / 64.804 | 57.319 / 64.860 | — |
| JSON kaçışı | 26.869 / 26.084 | 12.762 / 13.980 | — |
| Dizin | 141.322 / 10.148 | 59.665 / 12.216 | — |
| Yazma (NUL yok) | 376.337 / 13.984 | 134.728 / 26.628 | — |
| Yazma (0…255) | 376.632 / 13.984 | 142.787 / 26.468 | — |
| Akım deneyi | 1.318.461 / 1.496 | 45.366 / 1.656 | 730.850 / 1.496 |
| tam oku | 39.817 / 1.496 | 12.649 / 1.496 | — |
| kesirli oku | 70.602 / 1.496 | 11.326 / 1.488 | — |
| tam → metin | 68.848 / 29.976 | 34.035 / 29.976 | — |
| kesirli → metin | 288.039 / 43.896 | 33.312 / 43.896 | — |
| ifade | 5.056.123 / 2.122.564 | 5.232.286 / 2.122.628 | 1.247.132 / 1.260 |
| bicim | 3.601.762 / 3.823.260 | 2.844.346 / 3.330.304 | 1.370.081 / 1.260 |
| depo | 4.070.217 / 6.873.348 | 3.624.888 / 6.218.304 | 1.126.858 / 1.580 |
| zamanlayici | 3.886.097 / 8.212 | 3.976.033 / 7.268 | 1.448.776 / 1.580 |
| sikistir | 8.857.206 / 1.209.012 | 7.438.677 / 1.331.268 | 1.258.874 / 553.100 |
| renk | 2.187.838 / 341.336 | 2.217.513 / 341.348 | 1.296.110 / 1.260 |

## A · H0 ve H4

Hücreler kullanıcı ve sistem CPU toplamı (µs) / tepe RSS (KiB). Nokta binlik ayırıcıdır.
Çizgi ayrı C karşılığı ölçülmediğini gösterir. H0'ın derleyici süreleri için bir kabul sonucu çıkarılamaz.
`python3 -Bu tools/derleme/olcum113.py` Linux wait4, izinli ilk çekirdek, clang -O2,
dönüşümlü beş koşunun ortancası. Derleme hariç, süreç açılışı ve girdi hazırlığı dahil.
İki yazma işinde 4 MiB okuma ve aynı veriyi üç defa yazma var. Metin kopyalarının bölge
ömrü boyunca kalması belleği artırıyor. 64 KiB sınırı tek dönüşümün tamponunadır.
Dizin için de tek bayt dizisi ek yer tutuyor, her adın sonunda tekrar strlen çağrılmıyor.

42 KEMGU dosyasında dosya ve metin çağrılarını taradım. Bayt yazma döngüsü yalnız
ikili_yaz ve kopyala'nın ortak yardımcısında. satir_yaz zaten metni bir defada yazıp LF ekliyor.
oku_satirlar tüm dosyayı bir kere alıyor. kirp ve yer_degistir doğrudan yerleşik.
bol, degistir_ilk ve kes_arasi değişen yolları kullanıyor. Çok baytlı arama KMP'de kaldı.
JSON kaçışı her adımda önek taramasını ve küçük ara metinleri kaldırıyor.
Regex motorunun durum geçişleri ve UTF-8 doğrulama anlamı değişmedi.

### C113-001 · Dosya yerleşikleri

`dosya_oku` NUL sonlu metin döndürüyor. C'deki dosya_oku_byte ve dosya_yaz_byte
derleyicide çağrılabilir yerleşikler değil. Satır sonunu aşan okumayı paylaşılan
tutamaçta geri veremeyiz. ikili_oku ve satir_oku bu nedenle olduğu gibi kaldı.

- Öneri `dosya_parca_oku(h: DosyaTutamacı, hedef: Dizi<dtam8>, en: tam32, satır: mantıksal) -> tam32`.
  En çok en bayt ekler. en pozitif olmalı. NUL sıradan bayt. Satır kipinde ilk LF dahil,
  sonrasını tüketmez. Pozitif sayı ilerleme, -1 veri almadan EOF, -2 hata (dizin dahil).
  Kısmi okumada hatayı kaybetme. Satırdaki NUL, son CR, kapanış ve eksik son LF kararları
  mevcut sarmalayıcıda kalır. Yalnız özel açılmış dosyada toplu yol kullanılmalı.
  Paylaşılan tutamaçta eski tek bayt çağrıları ve kilit aralıkları korunmalı.
- C113-002 için `dosya_parca_yaz(h: DosyaTutamacı, veri: Dizi<dtam8>, baş: tam32, boy: tam32) -> tam32`.
  Aralığı taşmasız denetle, NUL dahil tam bayt sayısını kullan, yazılan sayıyı veya hatada -1 döndür.
  Kısa yazma ve son boşaltma hatasını çağıran denetler. Bugün NUL içermeyen her 64 KiB'ye
  kadar aralık tek çağrı, NUL'lar tek tek yazılıyor. Tüm ikili içeriği tek çağrıda göndermek bu nedenle açık.
- Akım satırında 67.108.867 bayt, üç tur. Önce çalışma zamanı bayt çağrısı, sonra
  ayrı özel FILE üzerinde 64 KiB fread, C sütunu aynı FILE deneyi tek bayt fread.
  Bayt sayısı, toplam ve LF sayısı aynı. Bu kaba üst sınır, diziye ekleme ve satır
  ayırma maliyetlerini içermez. Çalışma zamanı değiştirilmedi.

## B · H0, döngülerin LLVM çıktısı

[72 biçimin sonuçları](codex113_dongu.tsv) üç ölçümün ortanca CPU sürelerini µs olarak verir.
`python3 -Bu tools/derleme/dongu113.py --ir` her biçimin IR çiftini, optimize edilmiş hallerini ve
clang 18 raporlarını build altında benzersiz dizine yazar. 65.536 eleman ve 512 dış tur,
her tur bir elemanı değiştirir. İç içe biçim iki kez toplar. Kesirli elemanlar tam değerli,
her eleman tam64'e çevrilerek toplanır. Kapanış diziyi yakalar. C karşılığı aynı veriyi ve
işlemleri kullanır, tek bir düz döngü temelidir. Dizinin kurulumu ve süreç maliyeti dahildir.
Raporlar -Rpass-missed ve -Rpass-analysis son grubundan, vektör kararı optimize IR'deki
vector.reduce.add çağrısından gelir. İki test grubunun ölçülen süreçleri aynı çekirdeğe bağlandı.

Ev dizinindeki örneğin ayırt edici özelliği tam64. Dalga 112'de tam32 kullanılıyor.
tam64'te ayrı işlev ve main'de erişim doğrudan yükleme. tam32'de sınır denetimi elense bile
eleman genişliği dalı ve noinline genel çağrı kalıyor. Dalga 112'nin 10 milyon × 900 işi
beş turda 5.273.719 → 1.443.909 µs, C 1.389.164 µs. İki KEMGU tepe değeri de 40.856 KiB.
Bu deneyi `python3 -Bu tools/derleme/tekrar113.py` çalıştırır.

- Genişlik ailesinde 24 örnek, ortanca 4,37 kat. Deneyde aynı tip ve genişlikte üretildiği bilinen
  diziler için `br i1 %k, label %hiz, label %genel` yerine `br label %hiz`.
  Sınır için `icmp ult i32 %i, %n` ve panik dalı korunuyor. Genel derleyicide üretici
  genişliği kanıtlanamıyorsa özgün yol gerekli. Parametre tipine tek başına güvenilemez.
- Sabit üst sınır veya iki dizi için tur sayısı kanıtlanamıyor. Tek başına umin 4 örnek,
  ortanca 2,51 kat. Genişlikle beraber 6 örnek, 3,90 kat. Önce `icmp slt i32 %i, 65536`
  ve içeride her erişime sınır dalı. Sonra negatif olamayan uzunluklarda
  `%son = call i32 @llvm.umin.i32(i32 %n, i32 65536)`, `icmp ult i32 %i, %son`.
  İki dizide sabit yerine ikinci boy. Eksikse ilk geçersiz elemanda eski erişimi yap.
  Min ve kuyruk kodu geçici KEMGU gövdesinden üretildi, iki karşılaştırma IR'de işaretsiz yapıldı.
- Maliyet modeli kalan yazma, işlev çağrısı ve kesirli32 örneklerinde vektörü seçmeyebiliyor.
  Geri kenardaki `br label %bbN` komutuna `!llvm.loop` üzerinden `llvm.loop.vectorize.width = 4`
  ekledim. Tek başına 4, genişlikle 16, genişlik ve umin ile 2 örnekte ortanca kazanç sırasıyla
  1,10, 1,03 ve 1,04 kat. En düşüğü 0,81. Bu ipucu genel kural olmamalı.
- Başta 16, deneyde 72 vektörleşme. Her iki IR'de toplama erişimini i+1'e kaydıran ayrı ikili
  i=65536, boyut=65536 ile aynı paniği verdi. Hız ölçümünde bu değişiklik yok.
- Altı programın kendi işlevlerinde geri dalların kapladığı IR satırlarında üç aday var.
  Depo 7 dar okuma ve 1 yazma, zamanlayıcı 16 dar okuma, sıkıştırma 8 dar okuma.
  Depoda ayrıca 5 geniş okuma ve 1 geniş yazma. Diğer üçünde bu sayım sıfır.
  kapi113.py içe alınacak yardımcıları ve kitaplık kodunu saymıyor. Gerçek bir hızlanma
  sağlayacak umin veya VF4 örneği bu sayımla belirlenemez. Altı programın hiçbirine
  doğrulanmamış genişlik varsayımı uygulanmadı.

## C · H0, sayı okuma ve yazma

`python3 -B tools/derleme/sayi113.py --olc` her işte 900.000 değer kullanır.
Tablodaki iki sütun da C çalışma zamanı üzerinden ölçüldü. KEMGU'da görevin
tam_oku ve kesirli_oku dediği işlemler metin_tam_gecerli + metin_tam ve
metin_kesirli_gecerli + metin_kesirli çiftleriyle yapılıyor. Dokuz ASCII basamağa
kadar tamsayı büyüklüğü hem tam64'e hem kesirli64'e kayıpsız sığıyor. Kesirli okumada
artı kabul edilmiyor, eksi sıfır korunuyor. Noktalı veya üslü girdiler, uzun sayılar ve
hatalar eski yoldan geçiyor. Yazmada kesirli değerler yalnız sıfırdan farklı, en çok
dokuz basamaklı tam değer olduğunda hızlandırıldı. Ondalıklı sayılar için hız iddiası yok.

[Öneri](codex113_oneri.patch) `--yama` çıktısıdır. Yalnız build altındaki kopya derlendi.
10.100 girdide geçerlilik, tam değer, kesirli değerin onaltılık yazımı ve iki metin
çıktısı aynı. Tam64 sınırları, taşma, alt normal, ±0 ve bozuk yazımlar dahil.

## E · Altı dosya programı

Son altı satırın önce sütunu [Dalga 112 ortancaları](codex112_yayilim.tsv).
Sonra ve C yeni kütüphaneyle aynı dosyalar üzerinde ölçülen beşer turun ortancaları.
Ayrı oturumlarda çekirdek ve yük değiştiği için küçük oynamaları kütüphane kazancı
saymıyorum. [Ham ölçümlerde](codex113_program.tsv) CPU ve RSS var. Çıktılar ve
depo ile sıkıştırmanın dosyaları C ile bayt bayt karşılaştırıldı.

En büyük üç CPU farkı sırasıyla sıkıştırma, ifade ve zamanlayıcıda.
`python3 -Bu tools/derleme/ayir113.py` her birinde tek etkeni değiştiriyor.
Süreler saniye, bu kez her çift aynı derleme seçenekleriyle aynı koşumda ölçüldü.

- Sıkıştırmada özel dosyadan 64 KiB okuma ile 7,352 → 4,272. Sabit test dosyasını
  bir kez daha özel açan deney, ilk tutamacı kullanmıyor. Paylaşım veya dosyanın
  o sırada değişmesi için geçerli bir uygulama değil. Üretim koduna alınmadı.
- İfadede 1–9 basamağı tararken hesaplamak 5,064 → 4,284. Tam sayıya çevirme ve
  dilim maliyetlerini birlikte kaldırıyor. C bölümündeki farkla toplanamaz.
- Zamanlayıcıda puan dizisini aday döngüsünden önce seçmek 3,985 → 2,581.
  Kalan süre farkları bu üç deneyle bütünüyle açıklanamıyor.

[Günlük çözümleyicisi ve şablon motoru](../../test/programlar110/README.md)
H0 ve H4 için dosya, ayırma, arama ve metin oluşturma örnekleridir.
Günlükte ilk görülen hizmet sırası ile geçersiz tarihleri, şablonda ham ve
kaçışlı değerler ile gizli iç içe bölümleri karşılaştırıyoruz.

## 1.0 sonrası

Ölçüt dışı özellik eklenmedi. Masaüstü veya çekirdek değişikliği yok.
