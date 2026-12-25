# Program yazarken tutulan dil günlüğü

İlk on iki giriş ile modüllerinin A commit’indeki kaynaklarını saydım.
Ortak dosya bir kez sayıldı. Sıklık bir yazımın kullanıldığı yer sayısıdır.
Aynı yerde iki sorun görülebildiğinden sütun toplanmaz. Bunlar hatalı
derleme sayıları değildir. Son sütundaki değişiklikler belge, örnek veya
tanı metniyle sınırlı.

| Sıklık | Sınıf | İstenen ve yazılan | Küçük iyileştirme |
|---:|---|---|---|
| 85 | Tasarım | Son indisi ya da boşluğu sormak için tekrar tekrar `dizi_boyut(` çağırdım. | Dizi dersinde sabit boyu yerelde tutan döngü ile büyüyen kuyruğu yan yana göster. |
| 57 | Belge | Karakter sınırı ararken `metin_uzunluk(` ile bayt saydım. | 09’da UTF-8 dilimin başı ile sonunu aynı örnekte işaretle. |
| 40 | Tasarım | Boş koleksiyonla başlayıp tipini ilk eklemeden anlamak istedim. `değişken …: Dizi<…> = [];` yazdım. | Boş dizi tanısında bağlama tipiyle örnek göster. |
| 30 | Tasarım | Yerinde güncellemeyi `dizi_yaz(` ile yaptım. Özellikle öbekte üst ve alt indisi ayırmak gerekti. | Dizi bölümüne alan içindeki dizide iki elemanı değiştiren örnek ekle. |
| 28 | Belge | Yapı alanındaki dizi öğesini ayrı bir yerel bağlamadan okumak için `dizi_al(` kullandım. | Başvuruyla taşınan yapının dizi alanını da göster. |
| 25 | Tasarım | Dışarı açılan yapının kurucusunu başka dosyadan çağırmak için alanlara tek tek `genel` koydum. | T045’te yapı ve alan adını birlikte yaz. |
| 23 | Belge | Alt dizgi aralığının sonunu vermek istedim. `metin_kes(` başlangıç ve uzunluk aldığı için fark hesapladım. | İmza tablosuna yarı açık aralıktan dönüşümü ekle. |
| 22 | Tasarım | Bayt, indis ve sonuç genişliklerini birleştirmek için açık `olarak` dönüşümleri gerekti. | Örneklerde daraltmadan önce aralık kontrolünü göster. |
| 16 | Tasarım | Alt işlevin hatasını değiştirmeden döndürmek için `hata(m) => { ver hata(m); }` yazdım. | 10’da aynı hata tipini koruyan iki katmanlı çağrı göster. |
| 12 | Belge | Satır sonu, tırnak ve diğer tek karakterleri üretmek için `kod_metin(` kullandım. | Dizgi kaçışları anlatımına CRLF ve çift tırnak örneği ekle. |
| 8 | Belge | İşaretsiz bayt için genişlettikten sonra `& 255` uyguladım. | 09’da 0xC3 için imzalı ve maskelenmiş sayıyı yaz. |
| 1 | Tasarım | TCP kabul etmek istedim. `stdlib/ag` istemci sunduğu için dinlemeyi yerel Python sürecinde yaptım. | İstemci sınırını kitapta da belirt. |
| 1 | Tasarım | Depoda işlevi `uygula` diye adlandırdım. Ayrılmış olduğu için `komut_isle` kullandım. | P046’ya çakışan adı ekle. |

Sayımda alan satırlarında `genel [a-z]+: `, boş dizi satırlarında
`değişken .*: Dizi<.*> = \[\];`, hata kollarında satır arası boşluğu da
kapsayan `hata\(m\) => \{\s*ver hata\(m\);` desenlerini kullandım.
Öbür işlevler parantezli çağrı adıyla sayıldı.

## Tanılar

- `işlev uygula() {}` ve `işlev main() -> tam32 { ver 0; }` ile
  `build/kemgu --check` ilk satır 8. sütunda
  `hata[P046]: ayrılmış sözcük ad olarak kullanılamaz` verdi.
  Beklediğim ileti “uygula bir anahtar sözcüktür, işlev için başka ad seçin”.
  Aynı adın çağrılarında da iki P046 aldım.
- Bir modülde `genel yapı Ortam { adlar: Dizi<metin>; }`, onu alan
  diğerinde `değişken d: Dizi<metin> = [];` ve
  `değişken o = Ortam { adlar: d };` ile
  `hata[T045]: alan disariya kapali (genel degil)` geldi.
  Beklediğim ileti “Ortam.adlar bu modüle kapalı, alan bildirimi genel olmalı”.
  İki alan ve bir okuma için üç kez görüldü. DT-MOD-002 ile uyumlu.

## Kusur (C94)

Bu iki ret doğru. Ölçülen örneklerden derleyici veya standart kitaplık
kusuru olarak doğrulanan bir durum çıkmadı.
