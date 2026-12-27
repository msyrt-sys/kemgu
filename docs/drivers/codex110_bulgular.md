# Dalga 110 bulguları

| Kayıt | Sınıf | Kök | Program |
|---|---|---|---|
| C110-001 | DERLEME DÜŞÜYOR | Türkçe yapı adına alan atamasında LLVM tipinin tırnakları eksik | 1 (zamanlayıcı) |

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
| `Özet` alanına atama | C110-001 kapanana dek örnekte `Ozet` kullanıldı. |
| `işlev boş(...)` için P046 | Boşluk sınamasını `boşluk_mu` olarak adlandır. |
| Dosya satırlarını ayırırken tekrar tekrar `metin_kes` | C takibinde bir kez bayt dizisine çevrildi. |

## D · Gerçek programlar

Linux aarch64, Clang -O2, beş koşumun ortancası. CPU kullanıcı ve sistem toplamı (µs), RSS KiB.
Her iki program da aynı dosyaları okur. Ölçümde derleme ve Python eşinin maliyeti yoktur.

| İş | C CPU | K CPU | Oran | C RSS | K RSS | Oran |
|---|---:|---:|---:|---:|---:|---:|
| ifade |2138|6976|3,26|1260|2948|2,34|
| bicim |2340|6294|2,69|1260|8004|6,35|
| depo |2818|6842|2,43|1580|7428|4,70|
| zamanlayici |1570|7119|4,53|1260|1980|1,57|
| sikistir |4956|19608|3,96|3020|5980|1,98|
| renk |4572|4110|0,90|1260|2308|1,83|

Küçük örnekler `tools/derleme/dilsinama110_cekirdek.py` içinde. C ve KEMGU sırasıyla üçer koşum.
Süreler kısa, makine paylaşımlı. Bu deneyler tek bir nedeni kesin olarak ayıramaz.

| İşlem | CPU (C / K) | RSS (C / K) | Yorum |
|---|---:|---:|---|
| Satır okuma ve sayıya çevirme |3060 / 11279|1256 / 10460|Satırlar ayrı dizgiler olarak birlikte tutuluyor.|
| Beş sözcüğü ayırma |2991 / 15008|1256 / 24224|Dizi ve alt metin tahsisi biçim ve depo yollarında ortak.|
| Sıralı anahtar arama |12819 / 11288|1256 / 1812|Arama tek başına depo farkını açıklamıyor.|
| Diziye ekleme ve koşullu tarama |2330 / 6422|4904 / 9812|Hazır işlerin taranmasındaki büyüyen diziler.|
| İkili okuma ve toplama |592 / 3948|1256 / 3740|Tüm bayt dizisi ile C'nin 8 KiB tamponu karşılaştırıldı.|
| Dosyayı bayt bayt yazma |6115 / 3597|1256 / 2772|Bellek farkı dosyanın tümüyle tutulmasında tekrarlandı.|

### C110-001

```kemgu
yapı Özet { a: tam32; }
işlev main() -> tam32 {
    değişken x = Özet { a: 7 };
    x.a = 8;
    yazdir_tam(x.a);
    ver 0;
}
```

Beklenen çıktı 8. `--check` ve `--llvm` başarılı. Clang -O0 ve -O2 alan yazarken
`getelementptr %Özet` için `expected type` veriyor. Tanım ve okuma `%"Özet"` kullanıyor.
Tekrar komutu `build/kemgu --llvm test/dilsinama110/acik/C110-001.kem | clang -O0 -x ir -c -o /dev/null -`.

## 1.0 sonrası

## E · Kitap

[Dizin](../../belgeler/kitap/dizin/kurallar.md) tanımdaki 39 başlığı da bir derse bağlıyor.
Bağlantı denetimi her alt kuralın öğretildiğini göstermez. Doğrudan örneği eksik olan
üç noktayı tamamladık. 04'te modülün küresel durumu ve P051, 09'da ham metin ile
ters bölü, 10'da negatif kalan ve süreç çıkış kodunun ekrandaki çıktıdan farkı var.
`calistir_kitap110_uzun` alt dizinler dahil bütün KEMGU bloklarını sayar, her geçerli
örneği -O2 ile çalıştırıp çıktıyı ve çıkış kodunu karşılaştırır. Tanı dizini ve kural
dizini örnek içermiyor. Kabuk komutları KEMGU blok sayısına dahil değildir.

## A · Tip ve konum

`python3 -B tools/derleme/dilsinama110.py --uzun` tohum 110 ile 15 konum, 27 tip,
7 değer biçimi kullanır. Temel örnek ve 46 tek etmen, 564 uygun ikili,
170 örneklenmiş üçlü. 781 programda -O0 ile -O2 çıktıları Python'da
hesaplanan değerle aynı. Kısa kapı her eksenin bütün değerlerini kapsar.

DT-SOZDIZIM-002'de `eğer` deyimdir. Koşullu değer, biri seçilen iki dönüşle
kuruldu. Dizide lineer öğe, işlev bağlamasına yeniden atama, yerel başvuruyu
döndürme ve çağrılı sabit üretilmedi. Görev başlatma sonucu açılıp görev beklenir.
Küçültme geçerli şablonları koruyarak eksenleri temel değerlere döndürür.
Kök başına sayı yalnız ölçülen örnekler içindir. D'den gelen C110-001
matristeki 781 örnekten ayrıdır. Koruma ancak aynı Clang tanısını aynı
işlemde görürse geçer. Örnek düzelirse `KAPANDI, taşı` ile durur.

Atamayı kaldırma (15 → 2), 64 bit değerin üst bitini silme (17179869196 → 12)
ve kapanışın UTF-8 metnini değiştirme (4 → 3) ayrı ayrı çıktı farkı verdi.
Devam notu kapsamında A'da hatalı program, panik veya bellek taraması yapılmadı.
