# Dalga 221 · Küçük örnekler ve yama seçimi

Durum (02.01.2027): G411, G414, G415, G418, G422, G423, G520, G523 ve G524 alındı (D-1938…D-1948). G420 ve G427 alınmadı
(D-1943, G481). G423-sonuc D-1949 ile yeniden yazılarak alındı. Kapı (`tests/yama221`) emekli edildi; örnekler `test/cg_korpus` ve
`test/check_korpus` altında (`cg_baglam_ornekleri`, `tc1949_02` ve karar numaralı dosyalar).

Her satırdaki anahtar örnek kaynağında bağımsız bir programa karşılık gelir.
`ORNEK` tanığı, `RED` yakın geçersiz komşuyu verir. Kapı her iki sürümü de gerçekten derler.
Başarılı programların dönüş kodu 42, yanlış değerin dönüşü 1’dir. Örneğin aşağıdaki komut C221-004 için iki tam kaynağı gösterir.

```sh
PYTHONPATH=tests/yama221 python3 -B -c 'from ornekler import ORNEK, RED; print(ORNEK["412"], RED["412"])'
```

| Bulgu | Tanık ve küçültülmüş ifade | Tabanda | Yama ve ölçüm | Yakın kontrol |
|---|---|---|---|---|
| C221-001 · G398 | `398` · `krg(&G { v: [-42, 8589934599] })` | T013 | G418 ile iki öğe de doğru | `398` ilk öğe metin, T013 |
| C221-002 · G400 | `400` · `(\|\| { ver kim((\|\| { ver kim(bir()); })()); })()` | 42 | Kapalı, panik yok | Açık tip olmadan da `400o` 42 |
| C221-003 · G411 | `411` · `(\|p: &G<tam64>\| p.v)(&G { v: -42 })` | T001 | G411 ile doğrudan kapanış, dizin ve alan 42 | `411`, `411f`, `411k` metin yükü T001 |
| C221-004 · G412 | `412` · `m: G<tam64> = (\|\| G { v: bir(), s: 9 })()` | Clang reddi | G412 (D-1746 ile derleyicide, yaması kaldırıldı) ile yapı, dizi, seçimlik ve parametreli gövde 42 | `412`, `412d`, `412s` T001 |
| C221-005 · G414 | `--karma --red --tohum 1667` | Ölü ihlal KABUL | G414 ile canlı ihlal T001 | İşaretli tek deyimi silince OK |
| C221-006 · G415 | `415` · önceki işlevin parametresiyle adaş `Y { b } => { ver b olarak tam64; }` | E003 | G415 ile 42, önceki adı değiştirmek de tabanda yeterli | `415` gerçek doğrusal değer E003 |
| C221-007 · G417 | `417d` · `kc(\|\| Li { d: [[]], a: 8589934599 })` | T014 | G418 ile `d: T` ve iki parametreli biçim 42 | `417d` iç metin T013 |
| C221-008 · G418 | `418` · `al(tamam([1, 8589934599]))` | T013 | G418 ile çağrı, dönüş, atama, alan, öğe ve kapanış 42 | `418` T013 |
| C221-009 · G419 | `419` · `iki(Ck::V([1, 8589934599]), c64)` | T013, boş yükte T014 | G418 ile çeşit ve yapıdaki seçenek yükü 42 | `419`, `419k` T013, `419b` T001 |
| C221-010 · G420 | `420` · `&[1, 8589934599]`, `420i` · `iki([1], [2147483648])` | T013 ve T043 | G418 başvuruya, G420 sayı dizileri arasındaki önceliğe etki eder, ikisi de 42 | `420i` açık tam32 T043, `420n` metin T013 |
| C221-011 · G421 | `421`, `421b` · `cag(\|\| [], d64)` | T013 veya T014 | G418 ile dolu ve boş gövde 42 | `421`, `421b` metin T013 |
| C221-012 · G422 | `422` · `p1(Cift { a: 1, b: hiç }, os)` | Clang reddi, boş dizide T014 | G422 ile dar ve geniş ilk alan, boş dizi 42 | `422` değer uyuşmazlığı T001, `422b` T013 |
| C221-013 · G423 | `423b` · `[[], [1], [2]]`, `423` · `[tamam(1), hata("e"), hata("f")]` | T014 | G423 iç dizide 42. G423-sonuc iki yükü tamamlar, 42, ayrı karar gerekir | `423b` ve `423` tamamlanmamış tip T014, `423h` uyuşmazlık T013 |
| C221-014 · G424 | `424` · `ver sec(\|\| d, \|\| (42 olarak tam64));` | G006 | Ömür denetimi korundu | `721276 --acik` G006 |
| C221-015 · G427 | `427t` · `eşleş C::B { C::A("a") => {} _ => {} }` | T001 | G427 ile ilk tanı T014. `427p` ifade konumunda P010 yerine P046 | `427v` açık tipli 42, `427` eksik tip artık T014 |
| C221-016 · G520 | `520` · `*(&bir())` | LLVM üretimi duruyor | G520 ile bir ve sıfır doğru, 42 | `520` fazla argüman T010, `520m` metin hedefi T001 |
| C221-017 · G523 | `523` · `ver tamam(42)` ve `ver hata(99)`, `523b` · `ver []` ve `ver [b]` | T014 | G523 ile iki kol ve boş dönüş 42 | `523u` belirsiz öğe T014, `523h` tutarsız üçüncü kol T020 |
| C221-018 · G524 | `524` · `f: işlev() -> tam32 = \|\| { iken doğru {} }` | T001 | G524 ile oluşturma 42, sonsuz gövde çağrılmaz | `524` ulaşılabilir son T001, `524v` boş dönüş T020 |
| C221-019 · G420 komşusu | `420m` · `[42, 8589934599].ikinci()` | T043 ve T001 | Alıcıyı da genişleten deneme 1 verdi, çıkarıldı | `test/inceleme/12/p05.kem` ret, `p28.kem` 42 |

## Neden bu sınırlar var?

- G398 için `398c` tanığında `R { x: &G { v: 42 } }.x.c()` tabanda 42. G411’in `411h` biçimi ve G417’nin `417` biçimi de kapalı. G417’de `d: Dizi<Dizi<T>>` yerine alanın kendisi `T` olunca eksik bağlam yeniden görülüyor.
- G412’de doğrudan kurucu gövdesi için imzayı üretimden önce bağlamak yeterli. Başvuru döndüren `412r` örneği artık G006 alıyor. Eski sessiz yanlış okumayı bu tabanda üretemedim. Yerel başvuruyu dışarı çıkaran bir yolu kabul ettirmedim.
- G414 için küçük karşılaştırma kaldırılan `tohum.py` içindedir. İlk üretimde işaretli dizi ataması bütün kolları dönen eşleşmenin sonrasındadır. Üretici o yolu kapatınca aynı tohum başka bir ihlal üretiyor. `işlev(tam64) -> tam32` için `|zx: kesirli64| 1` reddediliyor. İhlali silmek dışında hiçbir metin değişmiyor.
- G423’te iç dizi için dış tipin boş öğeye taşınması yeterli. Sonuç dizisinde ise hem T014 kararı hem üretimde iki kolun fiziksel genişliği değişiyor. `[hata("x"), tamam(5)]` iki korpus dosyasında özellikle reddedilmiş. Bu beklenti karara bağlanana dek yalnız iç dizi yamasını kullanın.
- G424’te `sec<A>` ikinci argümanı döndürüyor. İlk argümanın yakaladığı dizinin ömrü de sonuca yükleniyor. `om_topla` başvuru taşıyabilen çağrı sonucuna argümanları bağlıyor, `om_kapanis` skaler olmayan yakalamaya çerçeve sınırı koyuyor. İleride hangi argümanın dönüşe aktığını kanıtlayan bir özet değerlendirilebilir. Kanıt bulunmayan çağrılar için temkinli denetim korunmalı. `424a` yakalamayan kapanışı doğrudan döndürür ve 42 verir.
- G427’de `427a` için M001, `427` için yanlış kabul vardı. İki durumda da yüksüz ve bağlamsız çeşit yolunda ilk tanı T014. İfade konumunda P046 ardından P082 ve P010 geliyor. Açıkça tiplendirilmiş çeşitte yanlış desen `427z` yine T001.
- G523’te `523c` biçimi, ilk kolda 1 ve ikinci kolda tam64 değişkeni, T020 vermeye devam ediyor. Açık dönüş tipiyle `523ct` 42. Genişlik seçimi tanımda açık olmadığından T020 korunuyor.
- G524’te `524l` için `değer(tamam(t))` ve ardından `_` hâlâ L001. `lin_yakalayici` yalnız dış varyantın bütünüyle karşılanmasını sorguluyor. İç içe desenlerin kapsadığı ve hâlâ doğrusal yük taşıyabilen yolların kanıtı gerekir. Şimdilik dış ve iç seçimleri ayrı ayrı açıp her yükü kendi kolunda tüketmek `524a` örneğinde 42 verdi. L001 için yama yok.
- C221-019’da alıcının düzenini üreticideki yöntem örneklemesiyle birlikte belirlemeden ret kaldırılmamalı. Denemede `kdl.ekle.i32` ve `Dizi.ikinci$i32` görüldü. Geçerli kontrol olarak önce diziyi açık genişlikle bağlayan `420t2` tabanda ve yamalı sürümde 42 verdi.

## C221-020 · Seçili takımın taban hatası

`/home/msyrt/sinirli.sh python3 -B tests/hiz185/kapi.py sirala` tek başına yeterli.
`tests/hiz185/kapi.py` satır 128’deki denetim 81 vektör saklaması bekliyor.
Dalgadan önceki kaynaklarla kurulan `9328d6bb1` arşivinde de, çalışma ağacında da sonuç 83.
Sıralanmış 263.246 değer karşılaştırması geçiyor. Hata işlem sayısı denetiminde çıkıyor.

| Geçici deney | Değer sayısı | Vektör saklama |
|---|---:|---:|
| Dört öğeli üç değerli tüm atamalar | 324 | 81 |
| Yalnız 0, 1, 3, 5, 255, 256, 257, 262145 uzunlukları | 262.922 | 2 |
| İkisi birlikte | 263.246 | 83 |

İkinci ölçümde üretilmiş IR kopyalarında yalnız birer işlevin `say185_sakla` artışını bıraktım.
Aynı standart çıktıyla `sirala_tam` 81, `sirala_dallar` 0, `stdlib.sirali.hizli_sirala$i32` 2 verdi.
Kapının sahibi, dört öğeli ağın beklentisini ilk deneyde ayrı ölçebilir. Uzunluk deneyinde sıralı çıktı, yazma aralığı, görev ve katılma sayıları yine denetlenmeli.
Böylece başka bir işlevdeki saklama, sıralama ağındaki eksik bir saklamayı örtemez.
Bu dalganın izinli yolları dışında kalan kapı ve standart kütüphane değiştirilmedi.

## C221-021 ve C221-022 · Hedef 131 taban hataları

Konak şemsiyesini hata sonrasında da sürdürünce iki bağımsız hata daha görüldü. Her ikisi `9328d6bb1` arşivindeki kaynaklardan kurulan derleyiciyle de oluştu.

```sh
/home/msyrt/sinirli.sh make -j1 -k -f Makefile -f tests/drivers/mk/131-hedef.mk calistir_hedef131 hedef131-kanit
```

- **C221-021.** `tools/kapi/hedef131.py` satır 538 ELF-x86_64 konuk C köprüsü için `kdl_metin_kesirli` imzasını `i64(ptr)` bekliyor. Ölçülen `double(ptr)`. İki dönüş tipi aynı genişlikte olsa da çağrı sözleşmesi farklı. Konuk için seçilen bildirimle karşı gövde birlikte denetlenmeli. Yalnız beklenen metni değiştirerek denetimi geçirmemek gerekir.
- **C221-022.** `hedef131-kanit` bozma adımını geçiyor. Ardından `test/hedef131/eslik.py` tarafından ayrılan `deney.ll` satır 473, tanımı alınmayan `@kem_nul_ara` işlevine çağrı yapıyor. Yardımcı `runtime/kem_heap.kem` içinde tanımlı. Ayrılan gövdelerin çağırdığı yardımcıların da bulunup doğrulanması önerilir. Kapı, çalışma zamanı ve derleyici kaynaklarına müdahale edilmedi.
