# stdlib/dosya — Dosya G/Ç (I/O)

İmzalar modül kaynağından gelir. Kısa örnekleri modül içinde bir işlevin
gövdesine yazabilirsin. Her kod bloğunu ayrı dene.

Bu modül, KEMGU runtime'ının düşük seviye dosya primitifleri (`runtime/kdl_runtime.c` — Madde G) üzerine kurulu bir stdlib sarmalayıcısıdır. Runtime'ın `dosya_ac`, `dosya_oku`, `dosya_yaz`, `dosya_kapat`, `dosya_var_mi`, `dosya_sil`, `dosya_yeniden_adlandir`, `dosya_boyut` gibi C-stili (`void*` / `int` dönen) fonksiyonlarını sarar ve bunları KEMGU'nun `sonuç<T, hata>` dönüş stiline çevirir; böylece her hata açıkça yüzeye çıkar, runtime patlatma (exception) olmaz.

Tasarım felsefesi: Java `FileInputStream` + checked exception tuzağına düşmemek — her hata bir `sonuç<T, metin>` ile temsil edilir (hata gövdesi açıklayıcı bir `metin`).

**Genel v1 sınırlamaları:**
- Açık dosya lineer `Dosya` tipidir: kapatmamak (L001) ve iki kez kapatmak (L002) derlenmez. Yerleşik `dosya_ac`ın ham tutamacı
  `DosyaTutamacı` tipindedir; `dosya_gecerli` açık olduğunu sınar, kapatılmış tutamacı kullanmak paniktir.
- Kipler metindir ve yalnız üçü geçerlidir (D-1116). Başka yazımda (`"w"`, `"r"`, `"yaz"`, `""`) yerleşik
  `dosya_ac` geçersiz tutamaç, `ac` hata döner:

  | Kip | Dosya yoksa | Dosya varsa |
  |---|---|---|
  | `"okuma"` | açılmaz | baştan okunur |
  | `"yazma"` | kurulur | içeriği silinir |
  | `"ekleme"` | kurulur | yazılanlar sona eklenir |
- `oku_satirlar` satırları LF veya CRLF sonlarında ayırır.

---

## Sentinel / Handle yardımcıları

### gecersiz_handle (yardımcı)

```imza
genel işlev gecersiz_handle() -> DosyaTutamacı
```

Geçersiz tutamacı döndürür; `dosya_ac` açılamayan dosyada aynı değeri verir.

**Örnek:**
```kemgu-govde
değişken h = gecersiz_handle();
dosya_bayt_oku(h);            // -2
```

**Kenar durum:** Geçersiz tutamacı kapatmak etkisizdir.

---

### handle_gecerli_mi (yardımcı)

```imza
genel işlev handle_gecerli_mi(h: DosyaTutamacı) -> mantıksal
```

Tutamacın açık bir dosyayı gösterip göstermediğini döndürür.

**Örnek:**
```kemgu-govde
değişken h = dosya_ac("not.txt", "okuma");
handle_gecerli_mi(h);         // doğru (not.txt açılabildiyse)
dosya_kapat(h);
handle_gecerli_mi(h);         // yanlış
```

**Kenar durum:** Kapatılmış tutamacın kopyaları da geçersizdir.

---

## Mod sabitleri

### mod_okuma (yardımcı)

```imza
genel işlev mod_okuma() -> metin
```

Okuma modu string sabitini (`"okuma"`) döndürür.

**Örnek:**
```kemgu-govde
eşleş ac("veri.txt", mod_okuma()) {
    tamam(d) => { kapat(d); }
    hata(e) => { yazdir_metin(e); }
}
```

---

### mod_yazma (yardımcı)

```imza
genel işlev mod_yazma() -> metin
```

Yazma modu string sabitini (`"yazma"`) döndürür. Yazma modu dosyayı üzerine yazar (truncate).

**Örnek:**
```kemgu-govde
eşleş ac("cikti.txt", mod_yazma()) {
    tamam(d) => { kapat(d); }
    hata(e) => { yazdir_metin(e); }
}
```

---

### mod_ekleme (yardımcı)

```imza
genel işlev mod_ekleme() -> metin
```

Ekleme (append) modu string sabitini (`"ekleme"`) döndürür.

**Örnek:**
```kemgu-govde
eşleş ac("log.txt", mod_ekleme()) {
    tamam(d) => { kapat(d); }
    hata(e) => { yazdir_metin(e); }
}
```

---

## Açma / Kapama

### ac

```imza
genel işlev ac(yol: metin, mod: metin) -> sonuç<Dosya, metin>
```

Verilen yol ve mod ile bir dosya açar; başarılıysa `tamam(dosya)`, aksi halde `hata(...)` döner. İçeride runtime `dosya_ac(yol, mod)` çağrılır ve dönen handle geçerlilik açısından kontrol edilir.

**Örnek:**
```kemgu-govde
eşleş ac("veri.txt", "okuma") {
    tamam(d) => { kapat(d); }
    hata(e)  => { /* e: hata mesajı */ }
}
```

**Kenar durumlar:**
- Boş yol → `hata("bos yol")`.
- Boş mod → `hata("bos mod")`.
- Geçersiz kip → `hata("gecersiz mod")`.
- Runtime geçersiz handle dönerse (açılamadı) → `hata("dosya acilamadi")`.

---

### kapat

```imza
genel işlev kapat(d: Dosya) -> sonuç<tam32, metin>
```

Dosyayı kapatır ve tüketir. Başarılıysa `tamam(0)` döner.

**Örnek:**
```kemgu
işlev bitir(d: Dosya) -> sonuç<tam32, metin> { ver kapat(d); }
```

**Kenar durum:** Tamponda kalan yazma diske verilemediyse (dolu disk) `hata("yazma ya da okuma hatasi")`.

---

## Açık dosyada okuma ve yazma

```imza
genel yapı tekkez SatirSonuc { genel d: Dosya; genel satir: seçimlik<metin>; }
genel işlev yaz(d: Dosya, s: metin) -> sonuç<Dosya, metin>
genel işlev satir_yaz(d: Dosya, s: metin) -> sonuç<Dosya, metin>
genel işlev bosalt(d: Dosya) -> sonuç<Dosya, metin>
genel işlev satir_oku(d: Dosya) -> sonuç<SatirSonuc, metin>
```

Lineer değerin başvurusu alınamadığı için (L004) her işlem dosyayı sahiplenir ve `tamam` ile geri verir. `hata` kolunda dosya
kapatılmıştır. `satir_oku` dosyayı belleğe almadan ilerler; satır kuralları `oku_satirlar` ile aynıdır, dosya bitince `satir` `hiç` olur.

```kemgu
işlev satir_say(yol: metin) -> sonuç<tam32, metin> {
    eşleş ac(yol, "okuma") {
        hata(e) => { ver hata(e); }
        tamam(ilk) => {
            değişken d: Dosya = ilk;
            değişken n: tam32 = 0;
            değişken sur: mantıksal = doğru;
            iken sur {
                eşleş satir_oku(d) {
                    tamam(s) => {
                        eşleş s.satir { değer(v) => { n = n + 1; } hiç => { sur = yanlış; } }
                        d = s.d;
                        imha(s);
                    }
                    hata(e) => { ver hata(e); }
                }
            }
            eşleş kapat(d) { tamam(k) => { ver tamam(n); } hata(e) => { ver hata(e); } }
        }
    }
}
```

**Kenar durumlar:**
- Yazma tamponludur: dolu disk `yaz`da görünmeyebilir, `bosalt` ya da `kapat` bildirir.
- Okuma kipindeki dosyaya yazmak → `hata("yazma hatasi")`; yazma kipindekinden okumak → `hata("okuma hatasi")`.
- Metin NUL baytı taşıyamaz: NUL içeren satır kırpılmaz, `hata("satirda NUL bayti var")` döner.

---

## Okuma

### oku_metin

```imza
genel işlev oku_metin(yol: metin) -> sonuç<metin, metin>
```

Dosyanın tüm içeriğini tek bir `metin` olarak okur. Başarılıysa `tamam(icerik)` döner.

**Örnek:**
```kemgu-govde
eşleş oku_metin("ayar.txt") {
    tamam(icerik) => { /* icerik: tüm dosya metni */ }
    hata(e)       => { /* hata */ }
}
```

**Kenar durumlar:**
- Boş yol → `hata("bos yol")`.
- Dosya yoksa → `hata("dosya yok")`; var ama okunamıyorsa (izin) → `hata("dosya okunamadi")`.

---

### oku_satirlar

```imza
genel işlev oku_satirlar(yol: metin) -> sonuç<Dizi<metin>, metin>
```

Her satırın sonundaki LF veya CRLF ayracını çıkarır. Aradaki boş
satırları korur. Sondaki LF yeni bir boş satır oluşturmaz.

**Örnek**

`liste.txt` içinde sırasıyla elma, boş satır ve armut varsa sonuç
`["elma", "", "armut"]` olur. Son satırın ayraçla bitmesi gerekmez.

```kemgu-govde
eşleş oku_satirlar("liste.txt") {
    tamam(satirlar) => { yazdir_tam(dizi_boyut(satirlar)); }
    hata(e) => { yazdir_metin(e); }
}
```

Boş dosya için `tamam([])`, boş yol için `hata("bos yol")`,
bulunamayan dosya için `hata("dosya yok")` döner.

---

## Yazma

### yaz_metin

```imza
genel işlev yaz_metin(yol: metin, icerik: metin) -> sonuç<tam32, metin>
```

Dosyayı **üzerine yazar** (truncate + write): yolu `"yazma"` modunda açar, içeriği yazar, dosyayı kapatır. Başarılıysa `tamam(n)` döner; burada `n`, runtime `dosya_yaz`'ın bildirdiği yazılan miktardır.

**Örnek:**
```kemgu-govde
yaz_metin("cikti.txt", "Merhaba");   // tamam(7) (yazılan bayt sayısı)
```

**Kenar durumlar:**
- Boş yol → `hata("bos yol")`.
- Dosya açılamazsa → `hata("dosya acilamadi")`.

---

### ekle

```imza
genel işlev ekle(yol: metin, icerik: metin) -> sonuç<tam32, metin>
```

Dosyaya içerik **ekler** (append): yolu `"ekleme"` modunda açar, içeriği yazar, kapatır. Başarılıysa `tamam(n)` döner (`n` = yazılan miktar).

**Örnek:**
```kemgu-govde
ekle("log.txt", "yeni kayıt");   // tamam(11) (ı harfi iki bayttır)
```

**Kenar durumlar:**
- Boş yol → `hata("bos yol")`.
- Dosya açılamazsa → `hata("dosya acilamadi")`.

---

### ekle_satir

```imza
genel işlev ekle_satir(yol: metin, satir: metin) -> sonuç<tam32, metin>
```

Dosyaya bir satır ekler: satırı `"ekleme"` modunda yazar, ardından bir satır sonu (`"\n"`) yazar. Başarılıysa `tamam(n + 1)` döner — `n`, satırın yazılan miktarı, `+1` ise eklenen newline içindir.

**Örnek:**
```kemgu-govde
ekle_satir("log.txt", "olay olustu");   // tamam(12) (11 bayt ve satır sonu)
```

**Kenar durumlar:**
- Boş yol → `hata("bos yol")`.
- Dosya açılamazsa → `hata("dosya acilamadi")`.

---

## Sorgu / Yönetim

### var_mi

```imza
genel işlev var_mi(yol: metin) -> mantıksal
```

Verilen yolda dosya olup olmadığını döndürür. Okuma izni olmayan dosyada da `doğru`dur (D-1117). Yerleşik `dosya_var_mi` farklıdır:
"var ve okunabilir" demektir, izni kapalı dosyada `yanlış` döner. Üst dizin listelenemiyorsa varlık bilinemez, `yanlış` döner.

**Örnek:**
```kemgu-govde
eğer var_mi("ayar.txt") { /* var */ }
```

**Kenar durum:** Boş yol → `yanlış` (runtime sorgusu yapılmadan).

---

### sil

```imza
genel işlev sil(yol: metin) -> sonuç<tam32, metin>
```

Dosyayı siler (runtime `dosya_sil`). Başarılıysa `tamam(0)` döner.

**Örnek:**
```kemgu-govde
sil("gecici.txt");   // tamam(0) (dosya yoksa hata("silinemedi"))
```

**Kenar durumlar:**
- Boş yol → `hata("bos yol")`.
- Runtime sıfırdan farklı (`r != 0`) dönerse → `hata("silinemedi")`.

---

### boyut

```imza
genel işlev boyut(yol: metin) -> sonuç<tam64, metin>
```

Dosyanın byte cinsinden boyutunu döndürür (runtime `dosya_boyut`). Başarılıysa `tamam(s)` döner.

**Örnek:**
```kemgu-govde
eşleş boyut("veri.bin") {
    tamam(s) => { /* s: byte sayısı (tam64) */ }
    hata(e)  => { /* hata */ }
}
```

**Kenar durumlar:**
- Boş yol → `hata("bos yol")`.
- Dosya yoksa → `hata("dosya yok")`; okunamıyorsa → `hata("dosya okunamadi")`.
- Runtime negatif boyut dönerse (`s < 0`) → `hata("boyut okunamadi")`.

---

### yeniden_adlandir

```imza
genel işlev yeniden_adlandir(eski: metin, yeni: metin) -> sonuç<tam32, metin>
```

Dosyayı yeniden adlandırır / taşır (runtime `dosya_yeniden_adlandir`). Başarılıysa `tamam(0)` döner. Hedef dosya varsa yerine geçer (Linux, macOS ve Windows'ta aynı); açık bir dosyanın üstüne taşımak Windows'ta hata verir.

**Örnek:**
```kemgu-govde
yeniden_adlandir("eski.txt", "yeni.txt");   // tamam(0)
```

**Kenar durumlar:**
- Boş eski yol → `hata("bos eski yol")`.
- Boş yeni yol → `hata("bos yeni yol")`.
- Runtime sıfırdan farklı (`r != 0`) dönerse → `hata("yeniden adlandirilamadi")`.

---

### kopyala

```imza
genel işlev kopyala(kaynak: metin, hedef: metin) -> sonuç<tam32, metin>
```

Bir dosyayı kopyalar: kaynağı `dosya_oku` ile okur, hedefi `"yazma"` modunda açıp içeriği yazar ve kapatır. Başarılıysa `tamam(n)` döner (`n` = yazılan miktar). Kopyalama tamamen bellek üzerinden yapılır (içerik tek seferde okunup yazılır).

**Örnek:**
```kemgu-govde
kopyala("kaynak.txt", "yedek.txt");   // tamam(4) (kaynak.txt içinde elma yazıyorsa)
```

**Kenar durumlar:**
- Boş kaynak → `hata("bos kaynak")`.
- Boş hedef → `hata("bos hedef")`.
- Kaynak dosya yoksa → `hata("kaynak yok")`; okunamıyorsa → `hata("kaynak okunamadi")`.
- Hedef açılamazsa → `hata("hedef acilamadi")`.
