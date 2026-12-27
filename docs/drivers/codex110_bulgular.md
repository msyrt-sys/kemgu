# Dalga 110 bulguları

| Kayıt | Sınıf | Kök | Program |
|---|---|---|---|

## C · Standart kitaplık

[Çağrı tablosu](codex110_stdlib.tsv) her `genel işlev` için gerçekten dönülen testleri gösterir.
Yollar `test/stdlib/` altındadır. LLVM giriş ve dönüşlerinde monotonik saat, alt çağrılar dahil.
Çağrı sayısı sekiz koşumun toplamı. Son dört sütun 1, 2, 4, 8 **test tekrarı** için birikimli ns.
`panikle` dönmediğinden elle istenen panik iletisi ve sinyal doğrulanır, o satırda süreç süresi ölçülür.
Sınır sütunu aday satırı (0, 1, uç sayı, boş ya da çok baytlı değer) veya ilgili girdi kümesini gösterir.
Çizgi doğrudan kanıt bulunmadığı anlamındadır. Her çağrının her sınırı aldığı sonucu çıkarılamaz.
Süre için tek çağrıya saat maliyeti dahildir. Bu sütunlar tek başına karmaşıklık kanıtı sağlamaz.

`python3 -B tools/derleme/dilsinama110_olcek.py` ile -O2, üç süreç süresinin ortancası, ms.
Her boyun çıktısı ayrıca sınandı. Bunlar gerçek girdi büyüklükleridir.

| İş | 12500 | 25000 | 50000 | 100000 |
|---|---:|---:|---:|---:|
| hizli_sirala |25.31|23.02|29.05|29.95|
| sirala |21.96|12.53|28.21|33.04|
| ist_medyan ve ist_en_sik |22.62|25.99|33.94|42.60|
| medyan ve en_sik |23.40|26.68|38.10|51.64|
| birlestir_liste ve yansit |19.66|19.87|21.29|25.05|
| JSON oku ve yaz |22.11|26.23|21.61|26.25|
| regex degistir |28.32|38.76|35.86|56.87|

İlk beş iş eski kodda 100 bin öğede 1 saniyeyi aştı (124). JSON ve regex aynı boyda
180 ms sınırını aştı. Bunlar yerel teşhis eşikleridir. Paylaşımlı konakta süre kabul ölçütü yapılmadı.
Sıralı ve ters girdide son pivot, kabarcık sıralaması ve modun iç içe sayımı yerine kararlı
birleştirme ve alt sınır araması kullanıldı. Eşit sıklıkta özgün sıra korunur.
Metin, JSON ve regex büyüyen öneki kopyalamadan çıktı baytlarını biriktiriyor.
JSON'da 100 bin bayt önce 608 ms, uzunluk önbelleğiyle 285 ms, bayt dizisinden okuma ile 26 ms.
D ölçümünde ortaya çıkan `oku_satirlar` da artık tek bayt dizisinden dilimliyor.
İlk ölçümde 500 bin bayt 1 saniyeyi aştı. Bir milyon bayt, 200 bin satırdaki
okuma ve sayıya çevirme işleminde CPU süresi 2.384.423 µs'den 11.279 µs'ye indi.
Çağrı tablosu bu ikinci iyileştirmeden önceki C ölçümüdür.
`eslem_gecerli_mi` ve `benzersiz` yalnız eşitlik kabul eder. Sıra veya karma işlevi varsaymadan
genel durumda çift karşılaştırması kaldı. Her işlev için ayrı artan veri boyu ölçülmedi.
Ek uyum kapısında Python `cryptography` paketi gerekir.

## Dil pürüzleri

| Örnek | Öneri |
|---|---|
| `k_hata::<tam32, tam32>(n)` çağrısında başarılı tip bağımsız | Kitapta açık tür parametreli biçimi de göster. |
| `al` tek TCP parçası döndürüyor | Uç örnekte okuma döngüsü veya tek baytlık yanıt kullan. |

## 1.0 sonrası
