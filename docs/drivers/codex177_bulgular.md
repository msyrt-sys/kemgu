# Dalga 177 ölçümleri

## C177-001 · Çift başvuruda açık tip argümanı tanıyı değiştiriyor

D-1547 kapsamındaki yalın çağrı T007 veriyor. Karar 15'in açık tipli
örneğini de denedim. Alıcı aynı kaldığı ve tek tip argümanı yöntemin
imzasına uyduğu halde derleyici T044 veriyor.

```kemgu
yapı S { n: tam32; }
uygula S { işlev oku<T>(&kendin, x: T) -> tam32 { ver kendin.n; } }
işlev al(rr: &&S) -> tam32 { ver rr.oku::<tam32>(1); }
işlev main() -> tam32 {
    değişken s = S { n: 7 };
    değişken r = &s;
    yazdir_tam(al(&r));
    ver 0;
}
```

Kaynağı `build/alici177.kem` olarak kaydedip
`build/codegen --check build/alici177.kem` çalıştır. Aynı dosyada
yalnız çağrıyı değiştir. İki rette de çıkış 1.

| Çağrı | Denetim | Kabulden sonra programın yazdığı |
|---|---|---|
| `rr.oku::<tam32>(1)` | T044, çağrıdaki tip sayısı yanlış | — |
| `rr.oku(1)` | T007, bu alıcıda alana erişilemiyor | — |
| `(*rr).oku::<tam32>(1)` | kabul | 7 |
| `(*rr).oku(1)` | kabul | 7 |

Kabul edilenleri `build/codegen --llvm build/alici177.kem > build/alici177.ll`
ve `clang build/alici177.ll build/kdl_runtime.o -o build/alici177` ile
derleyip `build/alici177` çalıştır. Tanım ve kapı iki ayrı tanıyı korur.
Derleyici kaynağı değişmedi.

## Dokuz kararın sınırları

İlk ölçümde 50 programın 26'sı reddedildi. Kalan 24 program derlendi
ve 0 ile çıktı. Aşağıdaki sonuçlar aynı ağaçtaki `build/codegen` ile alındı.

| Karar | Ret | Kabul | Ek sınırlar |
|---|---|---|---|
| 4 | Sayıya atama T022 | Yeni değeri döndürmek 2 yazdı | Metne, yapı alanına ve dizinin kendisine atama T022. Hem `[1]` hem `Dizi<tam32>` için öğeye yazılınca dışarıda 5 okundu. |
| 5 | Yalnız 1 kolu M001 | Son kol `_` | Ad kolu 2 yazdı. `dtam8` için yalnız 0 ve 255 kolları M001. |
| 6 | Görünür sabitin adı T024 | Sabitin değeri | `değer(A)` da T024. Yerelin örttüğü ad 2 bağladı. |
| 7 | Aynı değişken T054 | Ayrı değişkenler | Aynı alan ve alanın bütünüyle birlikte verilmesi T054. Ayrı alanlar ve başvuru dizisinden iki okuma geçti. Doğrudan `&değişken d[0]` T022. |
| 9 | Yalnız alanı tüketmek L001 | Ardından yapıyı bırakmak | Hiç kullanılmayan `bilet` de başlıkta adıyla anıldı. Yalnız `imha(bilet)` geçti. |
| 11 | `işlev f<>()` P024 | `işlev f()` | `yapı K<>` P024, `f<T,>` ile 5 yazıldı. |
| 12 | Yan yana iki ad P353 | Virgülle ayrılmış iki ad | Yükten sonra satır sonu virgül yerine geçmedi. Son virgül kabul edildi. |
| 13 | `hiç::V` P212 | `C::V` | `değer`, `tamam` ve `hata` ile başlayan yollar da P212. |
| 15 | Doğrudan çağrı | Bir kat açılmış alıcı | Yukarıdaki dört çağrı ve tip parametresiz yöntemde T007. |

G550'de kopyadan 3 ve 5, dış yapıdan 1 okundu. G551'de dört eşleşme
de hiçbir kolu çalıştırmadan geçti. G552'de küresel değişkenle ve işlevle
adaş bağlar 2 ve 3 yazdı. G553'te ortak yerden sırasıyla 2, 3, 4 ve
çağrıların ardından 4 okundu. Bunlar mevcut davranışın ölçümleri.

## C177-002 · H2.2 kararının otomatik kaydı

H2 kabul metni, H2.2 eşiği ve kapatılan soru 46 sözcüğü esas alıyor.
`make calistir_anahtar_kelime_kapisi` 46 sözcüğün tamamını gramerde
buldu. 171 kapısı da bu sayıyı derleyicinin tablosuyla karşılaştırıyor.

Otomatik durum tablosunda `tools/kabul/olcut.tsv` hâlâ 41 istiyor.
`tools/kabul/durum.py` içindeki `olcutler` bu değeri ve kullanıcı kararı
durumunu zorunlu tutuyor. `tests/kabul155/kapi.py` içindeki
`test_yanlis_esik` da bunu sınar. Bu dosyalar görev kapsamı dışında.
Tabloyu elle değiştirmek `belge_denetle` denetimini bozar. Bu nedenle
otomatik kaydın üstünde geçerli eşiği ve eski kaydın nedenini belirttim.
