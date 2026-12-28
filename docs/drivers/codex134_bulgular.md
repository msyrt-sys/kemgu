# Dil tanımını okurken

## A1 · Taban metninde yazılı yanıtlar

[Okurun soruları](../../otomasyon/chatgpt/dalga134_sorular.md) için
[tanımı](../../belgeler/dil/KEMGU_Dil_Tanimi_1.0.md),
[yerleşikleri](../../belgeler/dil/yerlesik.md) ve [grameri](../../belgeler/dil/gramer.md)
birlikte taradım. Aşağıdaki alıntılar feb93dd5 sürümündendir. DT öneki kısaltıldı.
M1–M4 sondaki dört metin sorusunu giriş sırasıyla gösterir.

| Soru | Yazılı yanıt | Neden gözden kaçıyor? |
|---|---|---|
| S1 | TIP-008 «`vektor_sakla(d, i, v)` aynı yere yazar» | Bir önceki cümlede d bir Dizi. İmza dizini yalnız değişebilir başvuruyu gösteriyor. |
| S8 | TIP-013 «`metin`in ise içeriğini karşılaştırır.» | Kitap 09 adreslerden söz edip yalnız metin_esit öneriyor. |
| S17 | TIP-003 «64 bitlik tamsayıdan doğrudan 8 veya 16 bite ve `kesirli64`ten `kesirli32`ye kayıplı dönüşüm E004 verir.» | Tamsayı sözcüğü işaretsiz kaynağı da kapsıyor. |
| S17b | TIP-003 «64 bitlik tamsayıdan doğrudan 8 veya 16 bite» | İşaret değişse de kural hedef genişliğine bakıyor. |
| S19 | Gramer «deyim = … koşullu» ve «koşullu = "eğer" koşul blok …» | İfade zincirinin sonundaki atom seçeneklerinde koşullu yok. |
| S26 | TIP-010 «Bir tipte aynı adlı iki yöntem T024’tür.» | İki özellik ayrı ad alanı sanılabiliyor. |
| S30 | TIP-004 «Boş dizide bu tip bağlamdan gelmelidir.» | Burada bağlamı somut yapı alanı veriyor. |
| S36 | ES-001 «Gönderme yer, alma öğe bekler.» | Öğe gelmezse beklemenin bitişi yok. Deney yalnız ilk saniyeyi gözlüyor. |
| S37b | Gramer «literal … "doğru" … "yanlış"» ve desen «literal ile başlayan ifade» | TIP-007 yalnız kapalı tiplerdeki kapsama şartını açıklıyor. |
| S39 | TIP-007 «`eşleş` kolları sırayla dener.» ve «`_` kalanları kabul eder.» | İlk kolun kazanması ile sonraki kol için tanı zorunluluğu ayrı konular. |
| S45 | Yerleşikler «Şerit sayısı ve tipi hedeften gelir; yazılı hedef yoksa 4 şerit ve değerin kendi tipidir.» | Aynı bölümdeki vektor_yukle bağlam istiyor. |
| M4 | YER-003 «ikinci kez kapatmak … paniktir» ve «Açılamayan dosyanın tutamacında … kapatma etkisizdir.» | Hiç açılmamış tutamaç ile bir kez kapatılmış tutamaç karıştırılıyor. |

## A2 · Yeniden ölçüm

[Soru başına hüküm ve cümle numarası](../../test/dilkural129/sorular134.tsv)
içinde Y yazılı, E eklendi, K karar gerekir, C derleyici veya çalışma zamanı bulgusudur.
Bir soruda birden çok sonuç varsa tek satırda birlikte sınanır. Çıktıda `\n` satır
sonudur. Retlerde kod, satır, sütun ve varsa diğer tanılar sıralıdır.
Panik satırındaki dik çizgiden önce standart hata iletisi, sonra standart çıktı bulunur.
B49 ve B50'de `dosya=` sonrası dosya baytlarının onaltılık gösterimidir.

### C134-001 · S13

`işlev main() -> tam32 { değişken x = -2147483648; yazdir_tam(x); ver 0; }`
için kaynak dosyasındaki satır düzeniyle `build/codegen --checkdump ana.kem`
T001 (3,12), `--check` çıkışı 1. Aynı sayıyı S2b'deki gibi açıkça
`tam32` bağlamında yazınca kabul ediliyor. Beklenen bağlamsız çıkarım kararı
derleyici çalışmasına ait. Tanıma eklenmedi.

### C134-002 · S43

`işlev main() -> tam32 { yaz_tam(42); değişken s = 0; yazdir_tam(1 / s); ver 0; }`
biçiminin girdideki tam programında beklenen stdout `42`, gözlenen stdout boş.
`build/codegen --llvm ana.kem > ana.ll` ardından
`clang -O0 ana.ll build/kdl_runtime.o -lm -o ana` ile derlenip
`./ana >cikti 2>hata` ile çalıştırıldığında stderr `PANIK: sifira bolme`, çıkış
SIGABRT (doğrudan çocukta −6, kabukta 134). O2 ve sanitizer aynı.
Bu sürümde `kdl_panik` yalnız stderr tamponunu boşaltıyor. Bu gözlemi dil
garantisi yapmadım. Onarım gelince gözlemi ve B48'i yeniden değerlendirin.

## A3 · Karar gerekir

| No | Gözlem | Seçenekler | Öneri |
|---|---|---|---|
| K1 · S37 | Tamsayı hiçbir kola uymayınca yürütme 9 yazdırarak sürüyor. | Sessiz devam veya son bir kapsayıcı kol şartı | Atlanan işi görünür kılmak için açık bir `_` kolu isteyin. |
| K2 · S38 | Sabit adı A, 2 değerini de kabul ediyor, 10 yazıyor. | Yalın adı bağlamak veya sabitle çakışmayı reddetmek | Sessiz eşleşmeyi önlemek için çakışmayı bildirin. |
| K3 · S40 | Aynı hücreye iki tür başvuru geçiyor, yazma okumada 5 olarak görünüyor. | Ortak erişime izin veya değişebilir ödünçte tekillik | Örtüşme kuralını belirlemeden bağımsız adres varsaymayın. |
| K4 · S41 | Üç milyon tur sonunda 7. LLVM'de `tahliye: dongu kapali (y: desteksiz tip)` var. | Ham adres hayattayken taşımayı kapatmak veya adresin sabit kalmasını sağlamak | Taşıma gerçekleşmeden bu sonucu tahliye garantisi saymayın. |
| K5 · S44 | Alanın tüketilmesine rağmen yapı için L001 geliyor. | Bütün yapının tüketimini zorunlu tutmak veya tüketilmiş alanları izlemek | Mevcut bütün yapı kuralını koruyup tanıda hangi bağın kaldığını belirtin. |

Bu beş program gözlem olarak korunur. Dil tanımına yeni bir zorunluluk eklemezler.
