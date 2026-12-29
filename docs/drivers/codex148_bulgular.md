# Dalga 148 · Kitapla program yazmak

## Alıştırmaları ilk okuyuşta çözerken

İlk 17 derste 51 soru var. Çözümleri açmadan önce soruları sırayla
okudum. Bilgi eksikse ilgili dersi düzelttim. Kitaba işlev eklerken
imzaları modüllerden denetledim. Sonra her soruyu ayrı programla
çözdüm. Aynı eksik bilgiyi bir kez saydım.

| No | İlk engel | Düzeltme ve yeniden deneme |
|---|---|---|
| C148-001 | 01.3 için `0x` ilk kez 13’te açıklanıyordu. | 01’e on altılık örnek ekledim. Dört kutuda 64 bilye çıktı. |
| C148-002 | 02.1 için kalanı 10’a kadar görmedim. | 02’de tam bölünmeyi gösterdim. Sıfır dahil üç çift sayı buldum. |
| C148-003 | 03.1 ve 03.2’de birleştirme ve bölme henüz anlatılmamıştı. | İki işlemi 03’te tanıttım. `ağ!` ve sıfır bölen için hata aldım. |
| C148-004 | 06.1 tek bir karışık çift gibi okunuyordu. | İki ayrı çağrı istedim. İkinci öğeler göl ve 8. |
| C148-005 | 06.3’te modül adı vardı, işlev adı yoktu. | `bit_say(10)` örneğini ekledim. Takma adla 13 için 3 buldum. |
| C148-006 | 07.3’te alıcı ucun parametre tipi gösterilmemişti. | `alan<tam32>` ile yalnız okuyan işlev 18 yazdı. |
| C148-007 | 10.3’te JSON dizi uzunluğunun nasıl sorulacağı eksikti. | Üç öğeli örnek ekledim. Soruda `json_uzunluk` 2 verdi. |
| C148-008 | 12.2 ve 16.1’de ay uzunluğu işlevinin yolu ve yıl kuralı eksikti. | 12’de 2023’ü gösterdim. 2024, 1900, 2000 için 29, 28, 29 buldum. |
| C148-009 | 16.2’de betik aritmetiğinin giriş adı ve işlem sırası eksikti. | Bölme örneği ekledim. `hesap("/",8,0)` hata dalında sıfır bölen yazdı. |
| C148-010 | 16.3’te satır içi biçimleme işlevi bulunamıyordu. | `bicim` çağrısı ekledim. Sonuç `<strong>a &amp; b</strong>` oldu. |

[Çözüm anahtarı](../../belgeler/kitap/cozumler.md) ile karşılaştırınca
35 çıktı bire bir aynıydı. 12 soruda farklı serbest veri, dört soruda
farklı ileti kullandım (03.2, 04.1, 08.2, 10.1). İki takım da 51/51
geçti. Eski ya da yanlış sonuç bulmadım. 10.2’de eşleşmeyle yedek
değer seçtim. 12.2’de örnek takvimi, 17.3’te sıralı dizinin ortasını
kullandım. Anahtardaki diğer yolları metinde açıkladım.

18. dersin yeni üç sorusunda da bağımsız çözüm ile anahtar aynı
sonucu verdi. Toplam 54 sorunun 38 çıktısı aynı.

## Düzeltilen kitapla üç uygulama

[Derleme ve örnek oturumlar](../../examples/okur/README.md) üç bağımsız
dosya kullanır. Ortak modül yok. Satır sayısı boş satır ve yorumlar dahil
fiziksel satırdır. Python karşılıkları sayıya girmez.

| Program | Satır | Kısa + ek | Denetim |
|---|---:|---:|---|
| [Mozaik](../../examples/okur/mozaik.kem) | 205 | 20 + 64 | KEMGU açık kenarları sayar. Python satır ve sütundaki dolu parçaların uçlarını sayar. |
| [Sandık](../../examples/okur/sandik.kem) | 204 | 15 + 64 | KEMGU etkin adayları bir dizide tutar. Python her turda kalan adlarla yeni sözlük kurar. |
| [Sudoku](../../examples/okur/sudoku.kem) | 200 | 13 + 64 | KEMGU bir kareyi seçip dener. Python geçerli satırları birleştirerek 288 tam tahta üretir ve ipuçlarına göre süzer. |

**C148-011 · ASCII değerleri.** Sandıkta A–Z, Sudoku’da nokta için
sayısal karşılıklar gerekiyordu. Kitapta yalnız rakam aralığı açıktı.
`python3 -c 'print([ord(x) for x in ".09AZ"])'` ile 46, 48, 57,
65 ve 90 değerlerini denetledim. [09. derse](../../belgeler/kitap/09-metin.md#tek-baytlı-işaretleri-tanı)
ekledim. Çok baytlı simgeleri kesmeden önce reddeden iki programı ve
Sudoku’yu yeniden çalıştırdım. 672 vakada çıkış kodları ve tüm çıktılar
geçti. Doğrulanmış derleyici kusuru bulmadım.

[Dalga 145](codex145_bulgular.md) sekiz programda 11 takılma bildirdi.
Dokuzu belge, biri ileti, biri harita aracıyla ilgiliydi. Bu denemede
alıştırmalardaki on noktayı program sayısına katmadım. Üç yeni program
için bir belge eksiği kaydettim. Önceki örnekler ortak kodla birlikte
602–628 satırdı. Bu üçü daha kısa. Sonuç tek okurun farklı işlerdeki
deneyimidir. Buradan genel bir iyileşme oranı çıkaramayız.
