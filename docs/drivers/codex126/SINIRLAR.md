# C · C126-004 ve sayısal eşikler

İlk ayrışma, R0 ile R25 dahil 26 tanım. 25 tanım geçiyor. Her adım
`çeşit R1 { A(R0), B }` biçiminde. Kök R0 yükü tam32. 26, 27, 28 ve
64 tanımda taban check 0, LLVM 1 ve "cesit sonsuz sayida ornek istiyor:
R0". Uzun ama sonlu bir zincirin her düğümü farklı bir tanıma gider.

C126_01.patch önerisinde köşeler tip tanımı ve parametre sırasıdır.
Parametre bir başka örneklemenin hangi argümanına taşınıyorsa o yuvaya
kenar konur. Dizi, adres ve işlev gibi IR'da iç tipi silen yollar durur.
Sıfır maliyetli sarmalların kenarı boyu korur. Seçimlik ve sonuç gibi
yapıcılar büyütür. Büyüten bir kenarın sonundan başına erişim varsa
büyüme sınırsızdır. Parametre değiş tokuşu ve sabit tipe dönüş yeterli
değildir. Ortak denetim T050 verir. Aynı somut imzaya dönüş üreticideki
mevcut yer tutucuyla kapanır. Öneri T050 açıklamasını da genişletiyor.

Gerçek büyüme tanığı aşağıda. Kutu tanımı yoksa T011 ölçülür.
T050 satır 2 sütun 35. Büyüten kenarı sıradan kenara çevirince
checkdump yanlış olarak OK verdi. T050 ile iki kipte ret geri geldi.

```kem
yapı Kutu<T> { d: Dizi<T>; }
çeşit A<T> { N(Kutu<A<seçimlik<T>>>), E }
işlev f(a: A<tam32>) -> tam32 { ver 0; }
işlev main() -> tam32 { ver 0; }
```

Sınama 18 örneği üç kipte karşılaştırır. Grafik denetiminde üretime
özgü alan_tnode okunmamalı. İlk kopya orada sınır hatası verdi.
Son kopya alan_tn üzerinden tanim_tipleri kullanır. Bu öneri bütün
olası generic ikameleri için sonlanma ispatı sunmuyor. Çok derin
sonlu türlerde makine yığını ve üretilen IR büyüklüğü ayrı sınırlardır.

## selfhost/codegen.kem, e52574b8

Üretimde giriş boyuna, arama uzunluğuna veya derinliğe göre verilen
kararlar tarandı. Düğüm tür numaraları, ASCII, işleç aritesi, ABI alan
numaraları ve dinamik olarak büyüyen tabloların başlangıç kapasitesi
dahil değil. Tanık sütununda ölçülenler ✓, diğerleri koşulu tetikleyen
en küçük sayaç değerleri. Her iç sayaca erişen en küçük kaynak program
bulunmadı. Koruyucu bir iyileştirme eşiği çoğu durumda ret üretmez.

| Satır ve işlev | Eşik ve sonuç | Denetim | Tanık veya ilk eşik |
|---|---|---|---|
| 3644,3700 parse_cesit | 8 bit ayraç, 256 varyant | T052 | ✓ 256 geçer, 257. ad 1:1439 ret |
| 3846 cesit_struct_ir | 24 etkin çeşit, üretim reddi | yok | ✓ 26 tanım |
| 4650 yeniden_mangle, 4672 yeniden_si_coz | 8 yeniden yayım adımı | ortak çözümleme | ✓ 9. bağlantıda yanlış çağrı |
| 35972 tip_yeri | 8 yerde tanım arar | ortak | ✓ iki adaş tipte 8. bağlantıda bir T002 daha |
| 4693 kullan_adlari | glob derinliği 16 | ortak | ✓ 16 ara dosya geçer, 17. dosyada T002 |
| 5370 br_duz | 8'de açma durur | yok | ✓ 9 iç içe birleştirme |
| 5407 br_sarma | 6'da doğrudan aktarımı bırakır | yok | ✓ 6 birleştirmenin içindeki çağrı |
| 7126 mono_alan_bilgi | 8'de ek alan bilgisini bırakır | yok | ✓ Dizi ile bağlı 9 generic yapı |
| 9326,9329 alici_tn | 1024 doğrudan eşlemeli yuva | 23191,23194 ayrı tablo | ✓ 257. a.x.x ile ilk çakışma |
| 9847 tip_kesfi | ilk 4096 uzmanlaşma gezilir | yok | ✓ 4097 ayrı çağrı, son gövde bu döngüye girmez |
| 15550 rho_ihlal_tara | 16 üstü ihtiyatlı ret | yok | ✓ görevden 17 işlev |
| 15844 ea_param_tutmuyor | 32'de kaçmama kanıtı verilmez | yok | ✓ Dizi aktaran 33 işlev |
| 15920 kanal_takma_hapsedilmis | 8'de kanıt bırakılır | yok | ✓ 9. uç bağlaması |
| 16332 ds_yerel_ekle | 64 yerel | yok | ✓ 65. yerel |
| 16640,16649 ds_islev_ic | 24 üstü derinlik, 32 etkin işlev | yok | ✓ 26 işlev, ikinci eşik erişilemez |
| 16673 ds_islev_ic | 194 yayılım turu | yok | 64×3 artış, 194. tur erişilemez |
| 17136 bk_islev_temiz | 64 üstü kanıt yok | yok | ✓ 66 işlev |
| 17969 th_destekli | 64 üstü tahliye desteği yok | yok | ✓ 65 seçimlik katmanı |
| 37472 rt_yuru | 32 etkin sabit | RT005 | ✓ 33. sabit |
| 37530 rt_yuru | 32 etkin çağrı | iç RT005 sessiz | ✓ 34 işlevli çevrim kabul |

4096 deneyi için aile.kaynak("somut", n, False) ve "genel_zincir"
önüne `yapı Kut<T> { v: T; }` eklendi. Bu tanım olmadan tip_kesfi
erken dönüyor. Döngü önündeki kes_fn boyu 4096 ve 4097 olarak ölçüldü.
Her ikisinde de LLVM 0. Son örneğin atlanması tek başına yanlış IR kanıtı
değildir.

### Yol seçimi ve gösterim

- 3115 uye_metot 17. çocukta, 8225 alan_dizin 17. alanda,
  14883 pa_reg_bul 33. yuvada dizine geçer. 16119 ky_govde aynı
  gövdenin 9. sorgusu ve en az 32 deyim ister. 13582 ifade_uret_ic
  alan sayısı 1–16 iken doğrudan kurar. Denetimden ret beklenmez.
- 6552, 9026, 11745 sayısal genişletme ve 7752 indeks uyarlamasında
  ilk geniş değer 2147483648. Denetim 22352 ve 31681'de genişletir.
  7678 tek duyarlığa yuvarlamada üs 128'den itibaren geri döner.
- 1877 ayrıştırıcı 100 tanıda kısar. 29239 ve 32241 maske sıra
  numarası 31'den itibaren, 30941 ve 30998 ise 31. parametreden
  itibaren ihtiyatlı davranır. Bunlar denetim tarafıdır.


## İki komşu boyda doğrulama

`tools/derleme/sinir126.py` 19 çift üretir. Değişmemiş tabanla checkdump
ve LLVM çalışır. Geçici derleyici, ilgili satıra geldiğinde koşulu ayrıca
hesaplayıp stderr'e işaret koyar. İşaretler çıkarıldığında LLVM dönüş
kodu ve iki çıktı tabanla aynı olmalıdır. ✓ işareti ilgili ailede bir
eksiği de koşulan eşiği gösterir. Bu araç tabanın davranışını kaydeder.
Bulgular onarıldığında beklentiler de değişmelidir.

- **C126-007** Gerçekzamanlı f0 → … → f32 → f0 çevriminde RT003.
  Bir işlev daha eklenince checkdump OK, check ve LLVM 0. İç yürüyüş
  37530'da RT005 ister. 37569'daki rt_tani sessiz kipte yalnız RT003
  bilgisini üst çağrıya taşıyor. 33 sabitli örnek ise RT005 verir.
- **C126-008** m0'dan m9'a dokuz genel yeniden yayımda tanım
  `@m9.f`. `kullan m0::{f}` ile çağrı `@f`, `m0::f()` ile `@m8.f`.
  Taban iki girdiyi kabul ediyor. İki IR da clang -c ile tanımsız simge
  hatası veriyor. Sekiz bağlantıda ikisi de nesneye çevrildi.
- **C126-009** Yıldızlı yeniden yayımda 16 ara dosya geçer, 17 dosyada
  ad bulunamaz. T002 ana dosyada 2. satır, 30. sütun. Çakışan iki A
  tipinin yeniden denetiminde 7 bağlantıda zaten bir T002 var. 8'de
  ikinci T002 ve tip_yeri sonundaki işaret birlikte görülüyor.

ds_islev'e ilk girişte der ve ds_yn sıfır. Her alt çağrıda iki sayaç
birlikte artıyor. 25'te dönüş 32 denetiminden önce gerçekleşiyor.
16332 ve 16430–16431 gereği 64 hücrenin her biri yalnız artarak en
çok 3'e çıkar. En çok 192 değişen ve bir değişmeyen tur gerekir.
Bu iki savunma sınırının bağımsız geçerli kaynak tanığı yok.

Kanal ucundan bir daha gönderen türetmeyi deneyen ilk örnek T002 aldı.
Geçerli tanıkta k0 kanalını ana gövdede kur. İlk blokta gönderen(k0)
sonucunu k1'e bağla. Sonraki kardeş bloklarda önceki uç adını yeni bir
kanal için kullan. Bu geçerli programda adla arama farklı kapsamları
birbirine bağlar. Dokuzuncu blokta k_derin=8 ölçüldü. Üretici ihtiyatlı
davranıp kanıttan vazgeçiyor.

Alıcı tanığında a.x.x ifadesini yeni yerellere bağlayan her deyim dört
düğüm ekler. 256 deyimden sonra gelen ilk erişim önceki bir düğümden
1024 sıra uzakta. Aynı yuvada farklı düğüm sayacı yalnız 257. deyimle
çalıştı. Düğüm numarası doğrulandığından eski sonuç kullanılmıyor.
