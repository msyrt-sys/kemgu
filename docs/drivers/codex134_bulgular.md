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
