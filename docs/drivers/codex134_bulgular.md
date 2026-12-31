# Dil tanımını okurken

**121 soru · 36 yanıt yazılıydı · 76 yanıt eklendi · 7 karar gerekir · 2 bulgu.**
76 yanıt 42 yeni cümleye sığdı. Tanım 51.205 bayttan 54.287 bayta çıktı
(%6,02). Yalnız S ve M girdisi için dağılım 57 soruda 12 yazılı, 38 eklenen,
5 karar ve 2 bulgudur. Ek 64 soru için 24 yazılı, 38 eklenen ve 2 karar var.

| Program grubu | Olağan çıkış | Ret | Panik | Bekleme |
|---|---:|---:|---:|---:|
| Okur S | 33 | 16 | 3 | 1 |
| Metin M | 4 | 0 | 0 | 0 |
| Ek B | 50 | 7 | 7 | 0 |
| Toplam | 87 | 23 | 10 | 1 |

Her kabul için `-O0`, `-O2` ve ASan/UBSan ile gözlenen sonuçlar aynı.
Retlerde `--check`, `--checkdump` ve `--llvm` birlikte sınandı. Bir saniye
içinde tamamlanmayan S36 için ayrıca koşul değişkeninde beklemeye girildiği
doğrulandı. Sonsuz süre doğrudan ölçülemez. Ters örnek B45'te aynı kapasiteli
kanalda öğe varsa alıcı hemen sonuç üretiyor.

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

[D-1390] Karar D-1351 ile verildi: eksi ile literali tek değerdir, bağlamsız `-2147483648` tam32 olur
(DT-TIP-002.06). S13 artık bu cümlenin çalışan örneğidir.

### C134-002 · S43

`işlev main() -> tam32 { yaz_tam(42); değişken s = 0; yazdir_tam(1 / s); ver 0; }`
biçiminin girdideki tam programında beklenen stdout `42`, gözlenen stdout boş.
`build/codegen --llvm ana.kem > ana.ll` ardından
`clang -O0 ana.ll build/kdl_runtime.o -lm -o ana` ile derlenip
`./ana >cikti 2>hata` ile çalıştırıldığında stderr `PANIK: sifira bolme`, çıkış
SIGABRT (doğrudan çocukta −6, kabukta 134). O2 ve sanitizer aynı.
Bu sürümde `kdl_panik` yalnız stderr tamponunu boşaltıyor. Bu gözlemi dil
garantisi yapmadım. Onarım gelince gözlemi ve B48'i yeniden değerlendirin.

**Kapandı (D-1365):** panik artık stdout tamponunu da boşaltıyor. S43 `42`, B48 `önce` ve satır sonunu veriyor;
K6 bu yönde karara bağlandı. K7 (açık dosyalar) açık.

## A3 · Karar gerekir

| No | Gözlem | Seçenekler | Öneri |
|---|---|---|---|
| K1 · S37 | Tamsayı hiçbir kola uymayınca yürütme 9 yazdırarak sürüyor. | Sessiz devam veya son bir kapsayıcı kol şartı | Atlanan işi görünür kılmak için açık bir `_` kolu isteyin. |
| K2 · S38 | Sabit adı A, 2 değerini de kabul ediyor, 10 yazıyor. | Yalın adı bağlamak veya sabitle çakışmayı reddetmek | Sessiz eşleşmeyi önlemek için çakışmayı bildirin. |
| K3 · S40 | Aynı hücreye iki tür başvuru geçiyor, yazma okumada 5 olarak görünüyor. | Ortak erişime izin veya değişebilir ödünçte tekillik | Örtüşme kuralını belirlemeden bağımsız adres varsaymayın. |
| K4 · S41 | Üç milyon tur sonunda 7. LLVM'de `tahliye: dongu kapali (y: desteksiz tip)` var. | Ham adres hayattayken taşımayı kapatmak veya adresin sabit kalmasını sağlamak | Taşıma gerçekleşmeden bu sonucu tahliye garantisi saymayın. |
| K5 · S44 | Alanın tüketilmesine rağmen yapı için L001 geliyor. | Bütün yapının tüketimini zorunlu tutmak veya tüketilmiş alanları izlemek | Mevcut bütün yapı kuralını koruyup tanıda hangi bağın kaldığını belirtin. |

Bu beş program gözlem olarak korunur. Dil tanımına yeni bir zorunluluk eklemezler.

K3, D-1725 ile karara bağlandı. S40 artık T054 ile reddedilir.

## B4 · 64 ek soru

[Programlar](../../tools/belge/ek134.py) ile [tam çıktılar](../../test/dilkural129/sorular134.tsv)
aynı B numarasını kullanır. `izle` her çağrıda önce rakamı yazar, sonra aynı
sayıyı döndürür. Böylece doğru aritmetik sonuç, yanlış hesap sırasını gizleyemez.

| No | Soru | Ölçüm |
|---|---|---|
| B01 | Çarpım ve toplamada hangisi önce çağrılır? | 123 ardından 5 |
| B02 | Üç argüman değerlerine göre mi sıralanır? | Kaynak sırası 312, sonuç 0 |
| B03 | Ters yazılmış yapı alanları bildirim sırasını mı izler? | Yazım sırası 21, a alanı 1 |
| B04 | Açıklamasız dizide öğeler ne sırada hesaplanır? | 32, ilk öğe 3 |
| B05 | İndis mi, yazılacak değer mi önce? | İndis 1, değer 3, okuma 3 |
| B06 | Alıcı mı, argüman mı önce? | Alıcı 1, argüman 2, toplam 3 |
| B07 | İki kısa devre de yan etkiyi atlar mı? | Yalnız 3 |
| B08 | Sonuç soldan belli değilse sağ yan kaç kez çalışır? | Birer kez, 4567 |
| B09 | Döngüde dizi üreten çağrı tekrarlanır mı? | 9 bir kez, ardından 12 |
| B10 | Henüz gezilmeyen öğe değişirse görülür mü? | 18 |
| B11 | Kaynak ad yeni diziye bağlanırsa gezi değişir mi? | İlk diziden 12 |
| B12 | Eşleşmenin konusu her kolda yeniden mi hesaplanır? | Bir kez 2, sonra 3 |
| B13 | İki aynı literalden hangisi kazanır? | İlk kol 4 |
| B14 | Kaynak yapı değişince kopya değişir mi? | 1 kalır |
| B15 | Dizi atamasında öğe ve boy birlikte görünür mü? | 7 ve 3 |
| B16 | Yapı kopyasının dizi alanı paylaşılır mı? | 8 |
| B17 | Yeni metin ataması eski değeri etkiler mi? | a ve ab |
| B18 | Kaynak bayt dizisine yazma metni etkiler mi? | abc kalır |
| B19 | Kapanış dizi adını mı, diziyi mi saklar? | İlk dizideki 4 |
| B20 | Kapanış yapı alanının değişimini görür mü? | 1 kalır |
| B21 | Çeşitteki yapı ilk değeri korur mu? | İki açmada da 1 |
| B22 | Seçimlikteki yapı paylaşılır mı? | 1 ve 1 |
| B23 | Başarı yükündeki yapı paylaşılır mı? | 1 ve 1 |
| B24 | Hata yükündeki yapı paylaşılır mı? | 1 ve 1 |
| B25 | Çeşitten açılan diziye yazma görünür mü? | 6 |
| B26 | Seçimlikten açılan diziye yazma görünür mü? | 6 |
| B27 | Sonuçtan açılan diziye yazma görünür mü? | 6 |
| B28 | Öğenin adresi büyümeden sonra ne okur? | Eski değer 1 |
| B29 | İç blok yerelinin adresi dışarı çıkabilir mi? | G006 |
| B30 | Sayı yakalayan kapanış dönebilir mi? | 8 |
| B31 | Gölgeleyenin ilk değerinde hangi ad okunur? | İçte 4, dışta 3 |
| B32 | Aynı blokta ikinci bildirim geçer mi? | T024 |
| B33 | Yük adı dış adı kalıcı olarak değiştirir mi? | İçte 3, dışta 5 |
| B34 | Ölü dalda geçen sabit panik yaratır mı? | Yalnız 4 |
| B35 | Sabit dizinin kopyasına yazı sonraki okumaya geçer mi? | 3 kalır |
| B36 | İki küreselin ilk değerleri girişte hazır mı? | 74 |
| B37 | İkincisi ilk küreselden başlatılır mı? | E012 |
| B38 | tam16 üstüne bir eklenirse ne olur? | −32768 |
| B39 | dtam8 üstüne bir eklenirse ne olur? | 0 |
| B40 | Tamsayıda sıfırla kalan alınır mı? | Bölme paniği |
| B41 | 511 sekiz işaretli bite nasıl daralır? | −1 |
| B42 | Negatif kesir ve NaN tamsayıda ne verir? | −3 ve 0 |
| B43 | 32 bitte 32 kaydırılır mı? | Kaydırma paniği |
| B44 | Eksi kesrin kalanı hangi işarettedir? | −1,5 karşılaştırması 1 |
| B45 | S36 kanalına önce öğe koyarsak döner mi? | 9 |
| B46 | Ham alan ayırma blok dışında kabul edilir mi? | G001 |
| B47 | Sıfır baytlık kopya blok dışında kabul edilir mi? | G001 |
| B48 | Satır sonu, panikten önce borudaki çıktıyı kurtarır mı? | Evet, satır sonu gerekmeden (D-1365) |
| B49 | Panik açık dosya tamponunu boşaltır mı? | Dosya var, boy 0, K7 |
| B50 | Önce boş metin yazılması neyi değiştirir? | Aynı panik, dosyada abc |
| B51 | İki farklı taban ve alt çizgi birlikte geçer mi? | 19 |
| B52 | Yerel değişken üst düzey sabiti gölgeler mi? | 2 |
| B53 | Döngü adı dış adı değiştirir mi? | 34 ardından 1 |
| B54 | tam64 en küçük değerinin −1 ile bölümü ve kalanı? | −2⁶³ ve 0 |
| B55 | Aynı işlem tam16 için ne verir? | −32768 ve 0 |
| B56 | Okuma başvurusuyla indis yazılabilir mi? | T022 |
| B57 | Başvurudan değer alıcısına yazmak kaynağı değiştirir mi? | Yöntemde 8, kaynakta 1 |
| B58 | Vektör toplamı şeritleri karıştırır mı? | 3 ve 7 |
| B59 | Kapatılmış tutamacın kopyası kapatılabilir mi? | Tutamaç paniği |
| B60 | Küresel ilk değerde işlev çağrılabilir mi? | E012 |
| B61 | S43 normal sonlanınca boruya ne gider? | Satır sonu olmadan 42 |
| B62 | Yalın ad deseninde dış ad geri gelir mi? | İçte 2, dışta 1 |
| B63 | Boya eşit indis geçerli mi? | İndis 2, boy 2 ile panik |
| B64 | S37'ye son bir joker kol eklenirse ne olur? | 2 ardından 9 |

Küresel ilk değerler yalnız literal olabildiğinden yan etkilerle gözlenebilen
bir başlatma sırası yok. B36, B37 ve B60'tan dosyalar arası sıra çıkarılamaz.
B44'te değişkenli kalan için bağlayıcı `fmod` aradı. Depodaki konak
deneylerinde olduğu gibi `-lm` ekleyince üç kipte de aynı sonuç alındı.

### Ek kararlar

- **K6** · B48'de satır sonuna rağmen stdout boş. Panikte çıktı garantisi
  vermek veya tamponu kaybetmeyi kabul etmek mümkün. S43 onarımıyla birlikte
  boruya yazılmış çıktının korunmasını öneriyorum.
- **K7** · B49'da üç bayt yazma başarılı olduğu halde dosya boş.
  B50'de açıkça boşaltılan üç bayt korunuyor. Panikte tüm açık dosyaları
  boşaltmak veya yalnız önceden boşaltılmış veriye güvenmek mümkün.
  İkinci seçeneği öneriyorum. Deney fiziksel diske kalıcılığı ölçmüyor.

### B bölümünde zaten yazılı olan kurallar

| Sorular | Taban metnindeki dayanak | Ayrıntı neden gözden kaçabilir? |
|---|---|---|
| B07, B08 | SOZDIZIM-001 «`ve` ile `veya` sonucu sol yanı belirliyorsa sağ yanı hesaplamaz.» | Öncelik tablosu tek başına yan etkiyi anlatmıyor. |
| B28 | BEL-001 «dizi sonra değişir ya da büyürse başvuru eski değeri okur.» | Öğeye başvuruyla dizinin kendisine başvuru farklı. |
| B29 | G006 «yerelin adresi kapsamindan kacamaz» | İç blok örneği için tanı dizinine bakmak gerekiyor. |
| B31, B32, B52, B53 | MOD-001 «Önce en iç kapsam aranır. Aynı blokta iki yerel bildirim çakışır.» | Gölgeleyen adın hangi blokta tanımlandığı belirleyici. |
| B36, B37, B60 | BEL-004 «Başlangıcı kendi tipinde bir literaldir» | Bu şart ilk değerlerin birbirine bağlı olmasını dışlıyor. |
| B38, B39 | CAL-001 «Tamsayı toplama, çıkarma ve çarpma genişlikte sarar.» | Kural işaretli ve işaretsiz için ortak. |
| B40, B43 | CAL-001 «Tamsayı bölme ve kalanda sıfır bölen paniğe yol açar.» ve «bit genişliğine eşit ya da büyükse panik oluşur.» | Sınır değeri de kapsanıyor. |
| B41, B42 | TIP-003 «Tamsayı daraltması üst bitleri atar.» ve «sayı olmayan değer (NaN) 0 verir.» | İki farklı dönüşüm türü var. |
| B45 | Yerleşikler «Kuyruğun başından alır.» | Bekleme için kanal kurucusunun satırına da bakmak gerekiyor. |
| B50 | Yerleşikler «boş metin tamponu boşaltır» | Ayrı bir boşaltma işlevi arayan okur bunu kaçırabiliyor. |
| B51 | SOZ-002 «sırasıyla on altı, sekiz ve iki tabanını seçer» ve gramerde hex için `"_"` | Alt çizgi gramerde ayrıca geçiyor. |
| B59 | YER-003 «aynı kaynağın kopyaları da geçersizleşir.» | İki ad tek tutamaca karşılık geliyor. |
| B61 | Yerleşikler «İşaretli sayıyı satır sonu eklemeden yazar.» | yaz_tam ile yazdir_tam kolay karışıyor. |
| B63 | CAL-002 «Denetimli erişimde sınır aşılırsa yürütme durur.» | Geçerli son indis boydan bir eksik. |
| B64 | TIP-007 «`_` kalanları kabul eder.» | Eşleşmenin kapsayıcı olmasıyla ilk eşleşen kolun seçimi ayrı. |

## B5 · Kitap

17 ders ve çözümlerde 140 KEMGU bloğu bulunuyor. Her çalışan örnekte
çıktı ve çıkış kodu, her rette derleyicinin hata kodu örneğin beklentisiyle
uyuştu. Örneğin 10. dersteki son program −3 ve −2 yazarken 7 ile çıkıyor.
Kitapta kısmi KEMGU bloğu yok. Standart kitaplık örneklerinin çıktılarını
kendi belgelenmiş sözleşmeleriyle birlikte değerlendirdim.

| Bölüm | Çalıştı | Ret | Denetlenen anlam |
|---|---:|---:|---|
| 01 | 2 | 1 | Sarma ve açık genişletme |
| 02 | 3 | 1 | Döngü, yakalama, kapsama, öncelik |
| 03 | 4 | 0 | Yük, bayt, seçimlik ve özyineleme |
| 04 | 3 | 1 | Başvuru, tahsis ömrü, küresel görünürlük |
| 05 | 2 | 4 | Tüketim yolları ve lineer alan |
| 06 | 5 | 0 | Modül yolları ve özellik |
| 07 | 3 | 2 | Görev, kanal, kilit ve paylaşım |
| 08 | 2 | 3 | Etiket, yetki ve gerçek zaman |
| 09 | 3 | 0 | Bayt, Türkçe harf, ham metin |
| 10 | 3 | 0 | Hata yükü, işaretli bölüm, çıkış |
| 11 | 3 | 2 | Generic eşitlik ve sınır |
| 12 | 2 | 0 | Dinamik dizi ve şerit |
| 13 | 3 | 2 | Sayı, sabit, modül ve tanı |
| 14 | 1 | 1 | Gölgelenme ve özel ad |
| 15 | 15 | 15 | Her tanının çalışan karşı örneği |
| 16 | 1 | 0 | Bayt uzunluğu |
| 17 | 2 | 0 | En küçük öğe ve rakam sınırı |
| Çözümler | 51 | 0 | Her dersin üç alıştırması |

04'te tahliyenin koşulunu ve tahsisin ömrünü, 07'de erişim yasağının süresini,
09'da metin eşitliğini, 11'de yöntem sınırını, 12'de doğrudan dizi literalini
netleştirdim. Yerleşiklerde «normal» adın kayıt biçimidir. Üç ham bellek
işleminin açıklamasında gereken `güvensiz` blok ayrıca belirtilir.
