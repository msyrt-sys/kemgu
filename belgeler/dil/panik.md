# Panik ve çıkış

[DT-CAL-001](KEMGU_Dil_Tanimi_1.0.md#dt-cal-001) ve
[DT-CAL-002](KEMGU_Dil_Tanimi_1.0.md#dt-cal-002) için konak iletileri.

Konak çalışma zamanı standart hataya `PANIK: ` önekini, ileti ve satır
sonunu yazar. Önce standart çıktıda bekleyen yazılar boşaltılır, sonra
`abort()` çağrılır; açık dosyaların tamponu boşaltılmaz. Linux'ta SIGABRT doğrudan
çocuk süreçte −6, kabukta genellikle 134 olarak görülür. Yalın makinede
panik yolu UART'a yazıp durur. Panik bir `sonuç` değeri üretmez.

| Neden | Önekten sonraki ileti |
|---|---|
| Tamsayı bölme veya kalanda sıfır bölen | `sifira bolme` |
| Geçersiz kaydırma | `kaydirma miktari gecersiz` |
| Dinamik dizide geçersiz indis | `dizi sınır ihlali (i=1, boyut=1)` örneğindeki gibi indis ve boyut |
| Yığın dizisinin denetimli erişimi | `dizi sinir ihlali (stack)`. Açıklamasız [4] örneğinde C bu biçimi, KEMGU dinamik dizi iletisini verdi. |
| Vektörün dışında şerit | `vektor lane indeksi gecersiz` |
| Diziye sığmayan `vektor_yukle` / `vektor_sakla` | `vektor dizi siniri asildi` |
| Dizi büyümesi | `dizi kapasitesi tasti (buyume int32 sinirini asti)` veya `dizi buyutulemedi (tahsis basarisiz)` |
| Bellek bitti (metin, dizi, yapı, kapanış, kanal, kilit) | `bellek bitti` |
| Metin 2^31 bayta vardı | `metin cok uzun (2^31 bayt siniri)` |
| Eşzamanlılık nesnesi kurulamadı | `kilit kurulamadi`, `semafor kurulamadi`, `bariyer kurulamadi` veya `kanal kurulamadi` |
| Kapatılmış, geçersiz ya da başka türden [tutamaç](KEMGU_Dil_Tanimi_1.0.md#dt-yer-003) | `kapatilmis tutamac kullanildi`, `gecersiz tutamac` veya `tutamacin turu uymuyor` |
| Kullanımdaki tutamacın kapatılması | `tutulan kilit yok edildi`, `beklenen semafor yok edildi`, `beklenen bariyer yok edildi` veya `islem surerken tutamac kapatildi` |
| Alınmamış kilidin bırakılması | `alinmamis kilit birakildi` |
| Geçersiz görev | `gorev_birlestir: gecersiz (NULL) gorev tutamagi — gorev_baslat bellek yetersizliginden basarisiz olmus olabilir (D-296).` |
| Rastgelelik kaynağı | `os_rastgele: BCryptGenRandom basarisiz`, `os_rastgele: /dev/urandom acilamadi` veya `os_rastgele: /dev/urandom kisa okuma` |
| Bölge tahliyesi | `tahliye: ` ardından `metin kopyalanamadi`, `dizi basligi kopyalanamadi`, `dizi tamponu kopyalanamadi`, `is listesi buyutulemedi` veya `yukseltme baslatilamadi` |

Dosyaya `abc` yazdıktan hemen sonra panik olursa dosya boş kalabilir.
Önce `dosya_yaz(f, "")` ile tamponu başarıyla boşaltırsan panikten sonra
`abc` okunur. Bu güvence fiziksel diskte kalıcılığı kapsamaz.

## Standart kütüphane

Sonucu dönüş tipine sığmayan ya da girdisi geçersiz olan stdlib işlevi de panikler
([denetli.kem](../../stdlib/temel/denetli.kem)). Dilde ileti alan bir panik yerleşiği olmadığı için
standart hatada iki satır görünür: önce aşağıdaki ileti, sonra `PANIK: sifira bolme`. Neden ilk satırdadır.
Çıkış aynıdır. `seçimlik` dönen istatistik işlevleri sığmayan sonuçta `hiç`, kesir işlevleri geçersiz kesir verir.

| Neden | İlk satır |
|---|---|
| Sonuç dönüş tipine sığmıyor | `PANIK: sonuc donus tipine sigmiyor (<işlev>)` |
| `kuvvet`, `us` ve `us_mod`da eksi üs | `PANIK: eksi us (<işlev>)` |
| `mat_olustur`da eksi ya da `tam32`'ye sığmayan boyut | `PANIK: matris boyutu gecersiz (mat_olustur)` |
| `mat_birim`de eksi ya da `tam32`'ye sığmayan boyut | `PANIK: matris boyutu gecersiz (mat_birim)` |
| `mat_carp`, `mat_transpoze`, `mat_iz`e dizinin boyuna uymayan satır ve sütun | `PANIK: matris boyutu diziye uymuyor (<işlev>)` |
| `mat_al`, `mat_yaz`a dizinin boyunu bölmeyen sütun | `PANIK: matris boyutu diziye uymuyor (mat_al, mat_yaz)` |
| `mat_topla`da farklı boylar | `PANIK: matris boylari farkli (mat_topla)` |
| `dizi::kapasiteAyır`da eksi kapasite ([kütüphane/dizi.kem](../../kütüphane/dizi.kem)) | `PANIK: liste kapasitesi gecersiz (kapasiteAyır)` |
| `tablo_olustur`da 715827882'den büyük kapasite | `PANIK: tablo kapasitesi cok buyuk (tablo_olustur)` |

İleti kaynağı [LLVM üretimi](../../selfhost/codegen.kem), [dizi işlemleri](../../runtime/kdl_dizi.inc)
ve [konak çalışma zamanı](../../runtime/kdl_runtime.c). Kaynak tükenmesi
satırları uygulama bilgisidir. Bu durumlar normal program örneklerinde
zorlanmaz.
