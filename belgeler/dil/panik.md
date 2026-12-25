# Panik ve çıkış

[DT-CAL-001](KEMGU_Dil_Tanimi_1.0.md#dt-cal-001) ve
[DT-CAL-002](KEMGU_Dil_Tanimi_1.0.md#dt-cal-002) için konak iletileri.

Konak çalışma zamanı standart hataya `PANIK: ` önekini, ileti ve satır
sonunu yazar. Ardından `abort()` çağırır. Linux'ta SIGABRT doğrudan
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
| Geçersiz görev | `gorev_birlestir: gecersiz (NULL) gorev tutamagi — gorev_baslat bellek yetersizliginden basarisiz olmus olabilir (D-296).` |
| Rastgelelik kaynağı | `os_rastgele: BCryptGenRandom basarisiz`, `os_rastgele: /dev/urandom acilamadi` veya `os_rastgele: /dev/urandom kisa okuma` |
| Bölge tahliyesi | `tahliye: ` ardından `metin kopyalanamadi`, `dizi basligi kopyalanamadi`, `dizi tamponu kopyalanamadi`, `is listesi buyutulemedi` veya `yukseltme baslatilamadi` |

İleti kaynağı [LLVM üretimi](../../selfhost/codegen.kem), [dizi işlemleri](../../runtime/kdl_dizi.inc)
ve [konak çalışma zamanı](../../runtime/kdl_runtime.c). Kaynak tükenmesi
satırları uygulama bilgisidir. Bu durumlar normal program örneklerinde
zorlanmaz.
