# LSP anlamsal belirteçleri için genişletme önerisi

## Mevcut ölçüm

`build/kemgu --lsp` sunucusu `initialize` yanıtında
`semanticTokensProvider.full = true` duyuruyor. `src/lsp.c` içindeki
`semantictokens_yanitla` lexer'dan besleniyor. Sözlük sırasıyla
`keyword`, `string`, `number`, `operator`, `variable`. Değiştirici yok.
`textDocument/semanticTokens/full` yanıtında her beşli bir önceki başlangıca
göre satır farkı, sütun farkı, uzunluk, tür indisi ve değiştirici maskesi
taşır. Yeni satırda sütun mutlak konumdur. Uzunluk ve sütun UTF-16 kod
birimiyle ölçülür.

`işlev ölç() -> tam32 { ver 1; }` örneğinde ilk iki beşli
`[0,0,5,0,0]` ve `[0,6,3,4,0]` çıktı. `ölç` ve `tam32` bugün aynı
`variable` türünde. Editörün TextMate grameri bunları ayrı boyayabilir.
Yerel uzantı yalnız tanıları tüketiyor.

## Önerilen geçiş

Mevcut beş indisi koruyup istemcinin desteklediği türleri sona ekleyin.
AST'de bildirimler ve sembol bağlarıyla çözülen kullanımlar için aşağıdaki
ayrımı yapın. Tür bilgisi edinilemeyen aralıkta TextMate rengi korunsun.

| Kaynak | Önerilen tür | Değiştirici |
|---|---|---|
| İşlev tanımı ve çağrı hedefi | function | Yalnız tanımda declaration |
| Yapı, çeşit ve varyant adı | struct, enum, enumMember | Tanımda declaration |
| Yerleşik veya bağlanan tür | type | Yerleşikte defaultLibrary |
| Parametre ve alan | parameter, property | Tanımda declaration |
| Sabit bağlama | variable | readonly |
| Modül yolu | namespace | Tanımda declaration |

1. Belge sürümüne bağlı tek bir AST ve sembol görünümü kullanın.
   Geç gelen yanıtı URI ve sürümle eleyin. Sözlük sırasını oturumda
   değiştirmeyin.
2. Bir belirtece tek bir sınıf verin. Çakışmada çözümlenmiş ad öncelikli
   olsun. Yarım kalmış belgede lexer geri dönüşünü koruyun. Yorumlar
   ve salt ayraçlar TextMate'e kalsın.
3. UTF-8 bayt ofsetlerini satır tablosuyla UTF-16'ya çevirin. Çok satırlı
   belirteç desteklenmiyorsa ham metni satırlara bölün, CRLF'i dışarıda
   bırakın. Sıralama ve çakışma denetiminden sonra delta kodlayın.
4. Önce tam yanıtı ölçün. Artımlı yanıtı yalnız ölçülen gecikme gerektirirse
   ve eski resultId ile tam yanıta dönüş sınandıktan sonra duyurun.

## Kabul önerisi

`tests/editor/anlam_test.py` mevcut sunucunun sözlüğü ve Türkçe konumları
için başlangıç ölçümüdür. Yeni sürümde testleri yeni sözlük ile birlikte
güncelleyin. Aynı adlı yerel değişken ve işlev, iki açık belge, bozuk
bildirim, yorumdaki sahte ad, BMP dışı karakter, çok satırlı ham dizgi,
artımlı düzenleme ve kapatma için beşlileri çözerek gerçek metne karşı
sınayın. Bozuk konum, yinelenen aralık ve sözlük dışı indis reddedilmeli.
Bu dalgada sunucu veya derleyici değişmedi.
