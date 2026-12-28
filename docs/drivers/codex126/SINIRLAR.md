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
| 4650 yeniden_mangle, 4672 yeniden_si_coz, 35972 tip_yeri | 8 yeniden yayım adımı | ortak çözümleme | 9. bağlantı |
| 4693 kullan_adlari | glob derinliği 16 | ortak | glob_d=16 iken yeni yıldız |
| 5407 br_sarma | 6'da doğrudan aktarımı bırakır | yok | der=6 |
| 7126 mono_alan_bilgi | 8'de ek alan bilgisini bırakır | yok | ma_derin=8 |
| 9326,9329 alici_tn | 1024 doğrudan eşlemeli yuva | 23191,23194 ayrı tablo | n ve n+1024 çakışır, anahtar yeniden doğrulanır |
| 9847 tip_kesfi | ilk 4096 uzmanlaşma gezilir | yok | ✓ 4097 ayrı çağrı, son gövde bu döngüye girmez |
| 15550 rho_ihlal_tara | 16 üstü ihtiyatlı ret | yok | derinlik=17 |
| 15844 ea_param_tutmuyor | 32'de kaçmama kanıtı verilmez | yok | ea_derinlik=32 |
| 15920 kanal_takma_hapsedilmis | 8'de kanıt bırakılır | yok | k_derin=8 |
| 16332 ds_yerel_ekle | 64 yerel | yok | 65. yerel |
| 16640,16649 ds_islev_ic | 24 üstü derinlik, 32 etkin işlev | yok | der=25 veya ds_yn=32, ikincisi önceki korumaya takılabilir |
| 16673 ds_islev_ic | 194 yayılım turu | yok | 64×3 düzey, ayrı erişilebilir tanık saptanmadı |
| 17136 bk_islev_temiz | 64 üstü kanıt yok | yok | dr=65 |
| 17969 th_destekli | 64 üstü tahliye desteği yok | yok | derinlik=65 |
| 37472,37530 rt | 32 etkin gerçekzamanlı çağrı | RT005 | 33. giriş |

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
