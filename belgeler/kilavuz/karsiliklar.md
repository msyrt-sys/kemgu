# Bildiğin dilden KEMGU’ya

Tabloda aynı iş için kullanılan araçlar yan yana duruyor. KEMGU
sütunundaki adların çalışan örnekleri [on bölümde](README.md).

## C biliyorsan

| C | KEMGU | İlk denemede dikkat et |
|---|---|---|
| `int32_t` ve `int64_t` | `tam32` ve `tam64` | Büyük bir çarpımda işlenenleri çarpmadan önce genişlet. |
| `struct` | `yapı` | Alanı kurarken adını da yaz. |
| Etiket ve `union` | `çeşit` ve `eşleş` | Yükü yalnız ilgili kolda aç. |
| Hata kodu ve çıkış parametresi | `sonuç` | Başarı ile hata farklı tipler taşıyabilir. |
| Ayrılan bellek için `free` | Bölge ömrü | Açık dosyayı kapatma sorumluluğun sürer. |

## Rust biliyorsan

| Rust | KEMGU | İlk denemede dikkat et |
|---|---|---|
| `fn`, `return` | `işlev`, `ver` | Dönüşü açıkça yaz. |
| `Option`, `Some`, `None` | `seçimlik`, `değer`, `hiç` | Kuruculara modül yolu ekleme. |
| `Result`, `Ok`, `Err` | `sonuç`, `tamam`, `hata` | Hata yükünün tipini de seç. |
| `match` | `eşleş` | Bir deyimdir. Her kolda ayrı değer döndürebilirsin. |
| `Drop` ile bırakma | `tekkez` ile tüketim takibi | Sarıcıyı bir kez tüket. Dış kaynağın kapatma işini ayrıca yap. |

## Python biliyorsan

| Python | KEMGU | İlk denemede dikkat et |
|---|---|---|
| `def` | `işlev` | Parametre tiplerini imzada belirt. |
| `list` | `Dizi` | Öğeler aynı tiptedir. İlk indis sıfırdır. |
| `len(str)` | `metin_uzunluk` | Python kod noktalarını, KEMGU ilk sıfır baytına kadarki UTF-8 baytlarını sayar. |
| `//` | Tamsayılarda `/` | Eksi üçün ikiye bölümü Python’da −2, KEMGU’da −1 olur. |
| Sayının doğruluk değeri | `mantıksal` | Sayıyı koşulda açıkça sıfırla karşılaştır. |

Karşılıkları [uygulamalarda](uygulamalar.md) dene. C’den geliyorsan
kasadaki iade kolunu, Rust’tan geliyorsan fişin iki çıkışını, Python’dan
geliyorsan duyurunun bayt sayısını incele.
