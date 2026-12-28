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
