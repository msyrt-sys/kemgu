# Dalga 136 bulguları

## C136-001 · Dizin ile çalışan üreticiler

638b0804 üzerindeki 233 kodun 218'inde ç, ğ, ı, İ, ö, ş veya ü yok.
Görevdeki 234 ve 219 sayıları bu tabanda bir fazladır. HTML çözüldükten
sonra dil dizinindeki kod ve kısa metin farkı sıfır. 452 neden, belge
üreticisinin tekilleştirdiği ve eksikse kısa metinle doldurduğu açıklamalardır.
Bunlar üretim noktası sayısı değildir. Örneğin P264 virgül için de üretilir
(3418, 3456), T050 iki ayrı denetimden gelir (34033, 34112).

`docs/drivers/codex136/envanter.tsv` içindeki satırlar tabanın
`selfhost/codegen.kem` satırlarıdır. Kodun doğrudan yazıldığı yerler
üretim, aktarım ve karşılaştırmayı birlikte gösterir. Değişken kod taşıyan
yardımcıların, ek metinlerin, bağımsız hata ve yardım çıktılarının dökümü
`ekler.tsv` içindedir. Her kod için insan çıktısında görüldüğü en küçük
dosya seçildi. 228 kod ağaçta görüldü. Ek deneyler şu komutla tekrarlanabilir.

```sh
python3 -c 'print("işlev f(){" + "{"*130 + "}"*131)' | build/codegen --checkdump -
printf 'r#x' | build/codegen --checkdump -
printf 'işlev f(){ değişken k = |x| x; }' | build/codegen --checkdump -
printf 'ver 1;' | build/codegen --checkdump -
```

Sırasıyla P072 1:139, P001 1:1 ile L013 1:2, P013 1:30 ve P001 1:1
çıktı. L011 için 988–997 zaten çift tırnağı doğrulamadan 1355–1356
üzerinden 1199'a girilemiyor. T015 ve T023 yalnızca tabloda bulunuyor.
P000 yedek yolu için 1974'teki bekle çağrılmıyor, 1914 ve 1920'deki
sayaç artışı zaten tanı bulunan yollarla sınırlı. Bu dört kod için gerçek
tetikleyici gösterilmedi. Kaynağa yeni hata eklenmedi.

Aynı kısa metinleri veren kümeler P016/P110, P022/P061/P070,
P023/P062/P071, P033/P038/P042/P082/P090/P100/P101, P041/P123 ve
P241/P262. Ayrı bağlamları özellikle şu noktalarda ayırmak gerekiyor.

- P018 alan veya işlev, P130–132 yapı veya tüketme, P150 dizi veya yetki,
  P200–201 özellik veya döngü, P210–212 uygulama veya desen.
- P260–269 satır içi komutta bölüm, ayraç, kısıt ve hedef, P350–355
  yetki veya vektör tipi ile çeşit tanımı. P265 bu tabanda yok.
- T028 kapasite, indis veya bit işlemi, T049 eksik, fazla veya farklı yöntem,
  T050 sonsuz boy veya sonsuz örnekleme. T022 için 25594 ayrıca stderr'e
  açıklama yazıyor. Dökümün yanında bu açıklama 25 kez görüldü.
- CP004 kaynak ve izinler, CP005 tüketim, başvuru, iptal ve kapalı tutamaç,
  L002 taşıma ve kilit durumu, DRF006 kanal kapasitesi ve öğe tipi,
  MM001–003 soket ve aygıt, V020 indis ve vektör girdileri.

Birden çok belgelenmiş nedeni olan kodların tamamı TSV'nin beşinci
sütunuyla süzülebilir. Birden çok konumda aynı kuralın çiğnenmesi tek
bir açıklamayı paylaşabilir.

## C136-002 · Kural ölçümünün eski kaynak kalıbı

Tabanda tools/kural/isaretle.py 13 çalışma zamanı noktası bekliyor,
12 bulup duruyor. KAYDIRMA için 2079968438 numaralı nokta eksik.
Denetim artık selfhost/codegen.kem satır 13368'de yalnız
`sabit_guvenli == yanlış` koşulunu kullanıyor. İşaretleyici eski birleşik
koşulu arıyor. Kopyadaki kural.patch bu eşleşmeyi güncelliyor ve üç yeni
ileti yardımcısına çağıranın ölçüm numarasını aktarıyor. Beklenen sayı
değişmedi. Aynı işaretleyiciyle taban ve öneri karşılaştırıldı.

## C136-003 · Altın tablonun taban farkı

İzlenen tablo 4.056 satır. Tabandaki build/codegen ve eksiksiz modül ağacı
ile yenilenince altı fark var. cg_yerlesik_literal için token ve ast,
tc210_01 ile tc210_02 için insan satırları eksik. tc173_03 ve tc191_02
insan özetleri eski. Bu dört yeni satır ve güncel özetler, temiz tabana
uygulanabilen altin.patch içinde. Yenilenen 4.060 satırı öneriyle
karşılaştırınca 979 insan özeti değişiyor. Dosya, kip, kaynak özeti,
çıkış kodu ve C görüşü aynı. İlk kopyada eksik olan içe aktarma
girdileri tamamlandıktan sonra ölçüm baştan tekrarlandı.

## C136-004 · Girdi98 beklentileri

Taban L013 için “NUL veya geçersiz UTF-8” diyor. tests/girdi98/kapi.py
“NUL bayti” arıyor. T047 beklentisi işlev adını iletinin sonunda
arıyor, öneride işlev adı başta. İki satırlı T002 önerisi eski tek satır
kalıbına sığmıyor. girdi98.patch bu üç beklentiyi kopyada güncelliyor.
Kurtarma ve konum beklentileri aynı kaldı.

## Öneriyi sınarken

İlk taslakta sessiz daraltma açıklaması sonraki T028'e taşındı
(test/inceleme/4/g4_d1248_neg.kem). E004 eki artık yalnız tanı
üreten dönüşümde kaydediliyor. Genel işlevdeki metin karşılaştırması
için RT004'ün sonuna başka bir açıklama ekleniyordu. Bu yola kendi
iki cümlesi verildi. DRF006 için öğe tipinin hiç verilmemesi,
taşınamayan bir tip verilmesi ve hatalı kapasite ayrı örneklerle sınandı.

## C136-005 · Yakın ad aramasında gereksiz kopyalar

Tabanda tani_sade (19835–19843), yalnız ASCII içeren bir adayda bile
12 metin değiştirme adımını çalıştırıyor. Tek başına denetlenen
test/ornekler/kem_os_x86_kabuk.kem dosyasında 4.146 T002 başlığı var.
T önerisi, adı bayt bayt tarayıp 128 ve üzeri bir bayt yoksa aynı adı
döndürüyor. Türkçe harf görüldüğünde mevcut dönüşüm yolu kullanılıyor.
Bu işlem yalnız öneri üretimi sırasında çalışıyor. İki hızlı derlemede
bu örneğin tepe RSS değeri değişiklik öncesi 1.692.448 KiB, sonrasında
59.104 KiB oldu. On küçük ad çiftinin tamamında çıktı aynıydı.
Ölçüm komutları ve optimize edilmiş sonuçlar ilerleme notunda.
