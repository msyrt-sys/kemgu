# İşlev çağrıları ve panik koşulları

Modül adına, ardından işlev adına göre ara. **Örnek** sütunundaki çağrıya
tıklarsan değişkenlerin hazırlandığı sınamayı görürsün. Örneğin
`al` ağ modülünde veri bekler, dizi modülünde bir öğe arar.
[İmzalar ve önkoşullar](README.md) dönüş tipini ve hata değerlerini gösterir.

**Panik** programı durdurur. Çizgi, imzadaki türler ve belgelenen girdi
koşulları altında ayrıca tanımlanmış bir panik olmadığı anlamına gelir.
`hiç`, `yanlış` ve `hata` normal dönüşlerdir. Her satırda
[ortak panik kuralları](../dil/panik.md) geçerli. Ayrılan belleğin
tükenmesi ve çağıranın verdiği bir işlevdeki panik de programı durdurabilir.

**Süre** işlem sayısının üst sınırını gösterir. `O(1)` sabit, `O(n)`
doğrusal, `O(n²)` karesel büyür. `n` işlenen öğe veya bayt sayısı,
sayısal işlemlerde argümanın büyüklüğü, tabloda kapasitedir. `m` ikinci
boyut, `k` tekrar sayısıdır. Matris çarpımında boyutlar m × n ve n × p.
Sözcük genişliği sabit. Diziye ekleme maliyeti bir dizi eklemenin
ortalamasıdır. İşletim sistemini bekleme ve kullanıcı işlevinin süresi
hesaba katılmaz. Bir görevi birkaç işçiye dağıtmak toplam işi azaltmayabilir.

## [stdlib/ag.kem](../../stdlib/ag.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`baglan` | TCP bağlantısı açar. | O(n) | — | [`baglan(y, "127.0.0.1", PORT90)`](../../tests/stdlib/ek/ag.kem) · satır 31
`gonder` | Baytları yollar. | O(n) | Kapatılmış tutamaç | [`gonder(b, "X")`](../../tests/stdlib/ek/ag.kem) · satır 15
`zaman_asimi_ayarla` | Okuma süresini ms olarak ayarlar. | O(1) | Kapatılmış tutamaç | [`zaman_asimi_ayarla(b, 5000)`](../../tests/stdlib/ek/ag.kem) · satır 22
`al` | Belirtilen bayt sınırına kadar veri alır. | O(n) | Kapatılmış tutamaç | [`al(b, 1)`](../../tests/stdlib/ek/ag.kem) · satır 3
`kapat` | Bağlantıyı kapatır. | O(1) | Kapatılmış tutamaç | [`kapat(a.b)`](../../tests/stdlib/ek/ag.kem) · satır 7

## [stdlib/arama.kem](../../stdlib/arama.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`dogrusal_ara` | Hedefe eşit ilk konumu arar. | O(n) | — | [`dogrusal_ara(d, 20)`](../../test/stdlib/test_arama.kem) · satır 15
`ilk_uygun` | Koşula uyan ilk konumu arar. | O(n) | Çağrılan işlev paniklerse | [`ilk_uygun(d, arama_cift_mi)`](../../test/stdlib/test_arama.kem) · satır 116
`son_uygun` | Koşula uyan son indisi arar. | O(n) | Çağrılan işlev paniklerse | [`son_uygun(d, arama_cift_mi)`](../../test/stdlib/test_arama.kem) · satır 134
`ikili_ara` | Sıralı dizide hedefi ikili aramayla bulur. | O(log n) | — | [`ikili_ara(d, 5)`](../../test/stdlib/test_arama.kem) · satır 61
`alt_sinir` | Hedeften küçük olmayan ilk öğenin indisini bulur. | O(log n) | — | [`alt_sinir(d, 20)`](../../test/stdlib/test_arama.kem) · satır 153
`ust_sinir` | Hedeften büyük ilk öğenin indisini bulur. | O(log n) | — | [`ust_sinir(d, 20)`](../../test/stdlib/test_arama.kem) · satır 158

## [stdlib/bariyer.kem](../../stdlib/bariyer.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`olustur` | Katılımcı sayısını kurar. | O(1) | — | [`olustur(1)`](../../test/stdlib/test_bariyer.kem) · satır 22
`bekle` | Tüm katılımcıları bekler. | O(1) | Yok edilmiş tutamaç | [`bekle(tek)`](../../test/stdlib/test_bariyer.kem) · satır 23
`yok_et` | Bariyeri bırakır. | O(1) | Yok edilmiş tutamaç | [`yok_et(tek)`](../../test/stdlib/test_bariyer.kem) · satır 27

## [stdlib/bit.kem](../../stdlib/bit.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`bit_ikinin_ussu` | İkinin belirtilen kuvvetini hesaplar. | O(1) | — | [`bit_ikinin_ussu(9)`](../../tests/stdlib/ek/bit.kem) · satır 2
`bit_al` | Seçili bit bir mi? | O(1) | — | [`bit_al(5, 0)`](../../test/stdlib/test_bit.kem) · satır 9
`bit_kur` | Biti bir yapar. | O(1) | — | [`bit_kur(4, 0)`](../../test/stdlib/test_bit.kem) · satır 16
`bit_temizle` | Biti sıfırlar. | O(1) | — | [`bit_temizle(5, 0)`](../../test/stdlib/test_bit.kem) · satır 22
`bit_cevir` | Biti tersler. | O(1) | — | [`bit_cevir(5, 0)`](../../test/stdlib/test_bit.kem) · satır 27
`bit_say` | Değeri bir olan bitleri sayar. | O(1) | — | [`bit_say(0)`](../../test/stdlib/test_bit.kem) · satır 34
`onde_sifir` | Soldaki sıfırları sayar. | O(1) | — | [`onde_sifir(0)`](../../test/stdlib/test_bit.kem) · satır 41
`guc_iki_mi` | İkinin kuvveti mi? | O(1) | — | [`guc_iki_mi(1)`](../../test/stdlib/test_bit.kem) · satır 47
`sola_dondur` | Sola döndürür. | O(1) | — | [`sola_dondur(1, 1, 8)`](../../test/stdlib/test_bit.kem) · satır 55
`saga_dondur` | Sağa döndürür. | O(1) | — | [`saga_dondur(2, 1, 8)`](../../test/stdlib/test_bit.kem) · satır 63

## [stdlib/buyuk_sayi.kem](../../stdlib/buyuk_sayi.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`buyuk_oku` | İşaretli ondalığı 10⁹ tabanına çevirir, kriptografi için uygun değildir. | O(n) | — | [`buyuk_oku("-1000000001")`](../../test/stdlib/test_buyuk_sayi.kem) · satır 3
`buyuk_yaz` | Kanonik ondalık metni verir. | O(n) | — | [`buyuk_yaz(y)`](../../test/stdlib/test_buyuk_sayi.kem) · satır 11
`buyuk_topla` | İşaretli toplam. | O(m+n) | — | [`buyuk_topla(a,[1,2])`](../../test/stdlib/test_buyuk_sayi.kem) · satır 5
`buyuk_carp` | Dengeli büyük çarpanlarda Karatsuba. | O(mn) | — | [`buyuk_carp(a,[-1,2])`](../../test/stdlib/test_buyuk_sayi.kem) · satır 9
`buyuk_bol` | Bölümü sıfıra doğru keser. | O(m+n+mn) | — | [`buyuk_bol(a,[1,2])`](../../test/stdlib/test_buyuk_sayi.kem) · satır 18

## [stdlib/dizi.kem](../../stdlib/dizi.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`uzunluk` | Öğeleri sayar. | O(1) | — | [`uzunluk(b)`](../../tests/stdlib/ek/dizi.kem) · satır 10
`bos_mu` | Öğesiz mi? | O(1) | — | [`bos_mu(d)`](../../test/stdlib/test_dizi.kem) · satır 19
`dolu_mu` | Öğe var mı? | O(1) | — | [`dolu_mu(d)`](../../test/stdlib/test_dizi.kem) · satır 29
`ilk` | İlk öğeyi arar. | O(1) | — | [`ilk(d)`](../../test/stdlib/test_dizi.kem) · satır 35
`son` | Son öğeyi arar. | O(1) | — | [`son(d)`](../../test/stdlib/test_dizi.kem) · satır 55
`al` | İndisle okur. | O(1) | — | [`al(d, 1)`](../../test/stdlib/test_dizi.kem) · satır 65
`icerir` | Hedefin bulunup bulunmadığını sınar. | O(n) | — | [`icerir(d, 20)`](../../test/stdlib/test_dizi.kem) · satır 86
`bul` | Hedefe eşit ilk öğeyi arar. | O(n) | — | [`bul(d, 30)`](../../test/stdlib/test_dizi.kem) · satır 96
`indeks_bul` | Hedefin ilk indisini arar. | O(n) | — | [`indeks_bul(d, 30)`](../../test/stdlib/test_dizi.kem) · satır 106
`ters_cevir` | Yerinde ters çevirir. | O(n) | — | [`ters_cevir(d)`](../../test/stdlib/test_dizi.kem) · satır 117
`sirala` | Yerinde küçükten büyüğe dizer. | O(n log n) | — | [`sirala(d)`](../../test/stdlib/test_dizi.kem) · satır 136
`indirgeme_tam` | Soldan katlar. | O(n) | Çağrılan işlev paniklerse | [`indirgeme_tam(d, 0, op_topla)`](../../test/stdlib/test_dizi.kem) · satır 156
`toplam_tam` | Öğeleri toplar. | O(n) | Sonuç sığmıyorsa | [`toplam_tam(d)`](../../test/stdlib/test_dizi.kem) · satır 172
`carpim_tam` | İki değeri çarpar. | O(n) | Sonuç sığmıyorsa | [`carpim_tam(d)`](../../test/stdlib/test_dizi.kem) · satır 177
`min_tam` | En küçük değeri seçer. | O(n) | — | [`min_tam(d)`](../../test/stdlib/test_dizi.kem) · satır 183
`maks_tam` | En büyük değeri seçer. | O(n) | — | [`maks_tam(d)`](../../test/stdlib/test_dizi.kem) · satır 193
`say_tam` | Koşula uyan öğeleri sayar. | O(n) | Çağrılan işlev paniklerse | [`say_tam(d, cift_filtre)`](../../test/stdlib/test_dizi.kem) · satır 207
`tum_mu_tam` | Tümü uyuyor mu? | O(n) | Çağrılan işlev paniklerse | [`tum_mu_tam(d, pozitif_filtre)`](../../test/stdlib/test_dizi.kem) · satır 212
`bir_mu_tam` | Uyan var mı? | O(n) | Çağrılan işlev paniklerse | [`bir_mu_tam(d, cift_filtre)`](../../test/stdlib/test_dizi.kem) · satır 222
`harita_yerinde_tam` | Yerinde dönüştürür. | O(n) | Çağrılan işlev paniklerse | [`harita_yerinde_tam(d, iki_kat_lokal)`](../../test/stdlib/test_dizi.kem) · satır 235
`esit_mi` | İki dizinin aynı sırada aynı öğeleri içerdiğini sınar. | O(n) | — | [`esit_mi(a, b)`](../../test/stdlib/test_dizi.kem) · satır 243
`harita` | Her öğeyi dönüştürür. | O(n) | Çağrılan işlev paniklerse | [`harita(d, artir)`](../../tests/stdlib/ek/dizi.kem) · satır 7
`filtre` | Uyanları seçer. | O(n) | Çağrılan işlev paniklerse | [`filtre(a, tek)`](../../tests/stdlib/ek/dizi.kem) · satır 8
`indirgeme` | Soldan katlar. | O(n) | Çağrılan işlev paniklerse | [`indirgeme(b, 10, topla)`](../../tests/stdlib/ek/dizi.kem) · satır 10
`katla_sag` | Sağdan katlar. | O(n) | Çağrılan işlev paniklerse | [`katla_sag([1, 2, 3, 4], 0, op_topla)`](../../test/stdlib/test_dizi.kem) · satır 392
`kopyala` | Öğeleri yeni bir diziye yüzeysel olarak kopyalar. | O(n) | — | [`kopyala([10, 20, 12])`](../../test/stdlib/test_dizi.kem) · satır 281
`birlestir_iki` | Ardışık ekler. | O(n) | — | [`birlestir_iki([10, 20], [12])`](../../test/stdlib/test_dizi.kem) · satır 290
`benzersiz` | İlk oluşumları tutar. | O(n²) | — | [`benzersiz([1, 1, 2, 2, 3, 3])`](../../test/stdlib/test_dizi.kem) · satır 304
`dilimle` | Başlangıcı içerip bitişi dışarıda tutan kesiti alır. | O(n) | — | [`dilimle([10, 20, 30, 40], 1, 3)`](../../test/stdlib/test_dizi.kem) · satır 318
`al_ilk_n` | Önek alır. | O(n) | — | [`al_ilk_n([10, 20, 30], 2)`](../../test/stdlib/test_dizi.kem) · satır 335
`atla_n` | Önek atar. | O(n) | — | [`atla_n([10, 20, 30], 1)`](../../test/stdlib/test_dizi.kem) · satır 343
`tekrarla` | Art arda kopyalar. | O(n·k) | — | [`tekrarla([1, 2], 3)`](../../test/stdlib/test_dizi.kem) · satır 352
`aralik` | Birer artan sayı dizisi oluşturur. | O(n) | — | [`aralik(1, 5)`](../../test/stdlib/test_dizi.kem) · satır 365
`aralik_adim` | Verilen adımla sayı dizisi oluşturur. | O(n) | — | [`aralik_adim(0, 10, 2)`](../../test/stdlib/test_dizi.kem) · satır 377
`say` | Uyanları sayar. | O(n) | Çağrılan işlev paniklerse | [`say([1, 2, 3, 4, 5, 6], cift_filtre)`](../../test/stdlib/test_dizi.kem) · satır 402
`tum_mu` | Tümü uyuyor mu? | O(n) | Çağrılan işlev paniklerse | [`tum_mu([2, 4, 6], cift_filtre)`](../../test/stdlib/test_dizi.kem) · satır 406
`bir_mu` | Uyan var mı? | O(n) | Çağrılan işlev paniklerse | [`bir_mu([1, 3, 4], cift_filtre)`](../../test/stdlib/test_dizi.kem) · satır 414
`kesisim` | İki dizide de bulunan öğeleri seçer. | O(n²) | — | [`kesisim(a, b)`](../../test/stdlib/test_dizi.kem) · satır 431
`birlesim` | İki kümenin birleşimini alır. | O(n²) | — | [`birlesim(a, b)`](../../test/stdlib/test_dizi.kem) · satır 453
`fark` | Yalnız ilk dizide bulunan öğeleri seçer. | O(n²) | — | [`fark(a, b)`](../../test/stdlib/test_dizi.kem) · satır 470
`pozisyonlar` | Tüm eşit öğelerin indislerini toplar. | O(n) | — | [`pozisyonlar(d, 5)`](../../test/stdlib/test_dizi.kem) · satır 486
`son_n` | Sonek alır. | O(n) | — | [`son_n(d, 2)`](../../test/stdlib/test_dizi.kem) · satır 500
`say_esit` | Eşit öğeleri sayar. | O(n) | — | [`say_esit(d, 5)`](../../test/stdlib/test_dizi.kem) · satır 514
`tekrar_eden_mi` | Yinelenen var mı? | O(n²) | — | [`tekrar_eden_mi(d)`](../../test/stdlib/test_dizi.kem) · satır 524

## [stdlib/dosya.kem](../../stdlib/dosya.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`gecersiz_handle` | Geçersiz bir tutamaç üretir. | O(1) | — | [`gecersiz_handle()`](../../test/stdlib/test_dosya.kem) · satır 16
`handle_gecerli_mi` | Tutamaç geçerli mi diye bakar. | O(n) | — | [`handle_gecerli_mi(h)`](../../test/stdlib/test_dosya.kem) · satır 17
`mod_okuma` | Okuma kipinin adını verir. | O(1) | — | [`mod_okuma()`](../../test/stdlib/test_dosya.kem) · satır 32
`mod_yazma` | Yazma kipinin adını verir. | O(1) | — | [`mod_yazma()`](../../test/stdlib/test_dosya.kem) · satır 33
`mod_ekleme` | Ekleme kipinin adını verir. | O(1) | — | [`mod_ekleme()`](../../test/stdlib/test_dosya.kem) · satır 34
`ac` | Dosyayı açar. | O(n) | — | [`ac("dosya.txt", mod_okuma())`](../../test/stdlib/test_dosya.kem) · satır 41
`kapat` | Dosyayı kapatır. | O(n) | Kapatılmış tutamaç | [`kapat(d)`](../../test/stdlib/test_dosya.kem) · satır 42
`yaz` | Açık dosyaya metin yazar. | O(n) | Kapatılmış tutamaç | [`yaz(d, "bir")`](../../test/stdlib/test_dosya.kem) · satır 516
`satir_yaz` | Açık dosyaya satır yazar. | O(n) | Kapatılmış tutamaç | [`satir_yaz(d3, " çok")`](../../test/stdlib/test_dosya.kem) · satır 520
`bosalt` | Tamponu boşaltır. | O(n) | Kapatılmış tutamaç | [`bosalt(d4)`](../../test/stdlib/test_dosya.kem) · satır 522
`satir_oku` | Sıradaki satırı okur. | O(n) | Kapatılmış tutamaç | [`satir_oku(d)`](../../test/stdlib/test_dosya.kem) · satır 539
`oku_metin` | Tüm metni okur. | O(n) | — | [`oku_metin("data.txt")`](../../test/stdlib/test_dosya.kem) · satır 77
`oku_satirlar` | Satırlara ayırır. | O(n) | — | [`oku_satirlar("data.txt")`](../../test/stdlib/test_dosya.kem) · satır 85
`yaz_metin` | İçeriği değiştirir. | O(n) | — | [`yaz_metin("out.txt", "merhaba")`](../../test/stdlib/test_dosya.kem) · satır 90
`ekle` | Sona yazar. | O(n) | — | [`ekle("log.txt", "yeni satir")`](../../test/stdlib/test_dosya.kem) · satır 98
`ekle_satir` | Satır ekler. | O(n) | — | [`ekle_satir("log.txt", "yeni satir")`](../../test/stdlib/test_dosya.kem) · satır 102
`var_mi` | Dosya var mı? | O(n) | — | [`var_mi("")`](../../test/stdlib/test_dosya.kem) · satır 107
`sil` | Dosyayı kaldırır. | O(n) | — | [`sil("kopya.txt")`](../../test/stdlib/test_dosya.kem) · satır 115
`boyut` | Baytları sayar. | O(n) | — | [`boyut("a.txt")`](../../test/stdlib/test_dosya.kem) · satır 123
`yeniden_adlandir` | Dosyayı yeni yola taşır. | O(n) | — | [`yeniden_adlandir("eski.txt", "yeni.txt")`](../../test/stdlib/test_dosya.kem) · satır 128
`kopyala` | Dosya kopyalar. | O(n) | — | [`kopyala("kaynak.txt", "hedef.txt")`](../../test/stdlib/test_dosya.kem) · satır 136
`ikili_oku` | Ham baytları okur. | O(n) | — | [`ikili_oku(yol)`](../../test/stdlib/test_dosya.kem) · satır 330
`ikili_yaz` | Ham baytları yazar. | O(n) | — | [`ikili_yaz(yol, veri)`](../../test/stdlib/test_dosya.kem) · satır 322
`dizin_olustur` | Dizin açar. | O(n) | — | [`dizin_olustur(d)`](../../test/stdlib/test_dosya.kem) · satır 397
`dizin_sil` | Boş dizini siler. | O(n) | — | [`dizin_sil(dolu)`](../../test/stdlib/test_dosya.kem) · satır 438
`dizin_var_mi` | Dizin var mı? | O(n) | — | [`dizin_var_mi(d)`](../../test/stdlib/test_dosya.kem) · satır 399
`dizin_listele` | Girdileri listeler. | O(n) | — | [`dizin_listele(bos)`](../../test/stdlib/test_dosya.kem) · satır 390
`yol_birlestir` | Yol bileştirir. | O(n) | — | [`yol_birlestir(d, dizi_al(olusum, i))`](../../test/stdlib/test_dosya.kem) · satır 416
`uzanti` | Son uzantıyı alır. | O(n) | — | [`uzanti("a.txt")`](../../test/stdlib/test_dosya.kem) · satır 468

## [stdlib/eslem.kem](../../stdlib/eslem.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`eslem_boyut` | Öğeleri sayar. | O(1) | — | [`eslem_boyut(ks)`](../../test/stdlib/test_eslem.kem) · satır 123
`eslem_gecerli_mi` | Boylar eşit ve anahtarlar tekil mi? | O(n²) | — | [`eslem_gecerli_mi(ks, vs)`](../../test/stdlib/test_eslem.kem) · satır 138
`eslem_indeks` | Anahtarın konumunu arar. | O(n) | — | [`eslem_indeks(ks, 30)`](../../test/stdlib/test_eslem.kem) · satır 12
`eslem_var_mi` | Anahtar kayıtlı mı? | O(n) | — | [`eslem_var_mi(ks, 20)`](../../test/stdlib/test_eslem.kem) · satır 30
`eslem_bul` | Değeri arar. | O(n) | Erişilen değerin indisi sınır dışındaysa | [`eslem_bul(ks, vs, 20)`](../../test/stdlib/test_eslem.kem) · satır 42
`eslem_bul_ya_da` | Bulamazsa yedeği verir. | O(n) | Erişilen değerin indisi sınır dışındaysa | [`eslem_bul_ya_da(ks, vs, 2, 0 - 1)`](../../test/stdlib/test_eslem.kem) · satır 72
`eslem_koy` | Yerinde ekler veya günceller. | O(n) | Erişilen değerin indisi sınır dışındaysa | [`eslem_koy(ks, vs, 5, 50)`](../../test/stdlib/test_eslem.kem) · satır 96
`eslem_sil_anahtar` | Anahtarı çıkarır. | O(n) | — | [`eslem_sil_anahtar([1, 2, 3], 2)`](../../test/stdlib/test_eslem.kem) · satır 163
`eslem_sil_deger` | Karşılık gelen değeri çıkarır. | O(n) | Erişilen değerin indisi sınır dışındaysa | [`eslem_sil_deger(ks, vs, 2)`](../../test/stdlib/test_eslem.kem) · satır 173

## [stdlib/fft.kem](../../stdlib/fft.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`fft_karmasik` | Gerçek ve sanal çiftlerin ileri ya da 1/n ölçekli ters dönüşümü. | O(n log n) | — | [`fft_karmasik(f,doğru)`](../../test/stdlib/test_fft.kem) · satır 6
`fft_gercek` | Gerçek diziden n karmaşık çiftlik tam tayf. | O(n log n) | — | [`fft_gercek([1.0,3.0])`](../../test/stdlib/test_fft.kem) · satır 3

## [stdlib/geometri.kem](../../stdlib/geometri.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`geo_capraz` | İki vektörün determinantını hesaplar. | O(1) | Sonuç sığmıyorsa | [`geo_capraz(0, 0, 1, 0, 0, 1)`](../../test/stdlib/test_geometri.kem) · satır 10
`geo_nokta_carpim` | İki vektörün skaler çarpımını hesaplar. | O(1) | Sonuç sığmıyorsa | [`geo_nokta_carpim(1, 2, 3, 4)`](../../test/stdlib/test_geometri.kem) · satır 24
`geo_yon` | Üç noktanın dönüş yönünü belirler. | O(1) | — | [`geo_yon(0, 0, 1, 0, 1, 1)`](../../test/stdlib/test_geometri.kem) · satır 13
`geo_manhattan` | Yatay ve düşey uzaklıkları toplar. | O(1) | Sonuç sığmıyorsa | [`geo_manhattan(1, 2, 4, 6)`](../../test/stdlib/test_geometri.kem) · satır 32
`geo_uzaklik_kare` | Öklid uzaklığının karesini hesaplar. | O(1) | Sonuç sığmıyorsa | [`geo_uzaklik_kare(0, 0, 3, 4)`](../../test/stdlib/test_geometri.kem) · satır 38
`geo_dikdortgen_icinde_mi` | Dikdörtgen içinde mi? | O(1) | — | [`geo_dikdortgen_icinde_mi(2, 3, 0, 0, 5, 5)`](../../test/stdlib/test_geometri.kem) · satır 46
`geo_parca_uzerinde_mi` | Doğru parçasında mı? | O(1) | — | [`geo_parca_uzerinde_mi(1, 1, 0, 0, 2, 2)`](../../test/stdlib/test_geometri.kem) · satır 61
`geo_parcalar_kesisir_mi` | Parçalar kesişiyor mu? | O(1) | — | [`geo_parcalar_kesisir_mi(0, 0, 2, 2, 0, 2, 2, 0)`](../../test/stdlib/test_geometri.kem) · satır 77
`geo_alan_iki_kat_isaretli` | İşaretli alanın iki katını hesaplar. | O(n) | Sonuç sığmıyorsa | [`geo_alan_iki_kat_isaretli(xs, ys)`](../../test/stdlib/test_geometri.kem) · satır 110
`geo_alan_iki_kat` | Alanın iki katını hesaplar. | O(n) | Sonuç sığmıyorsa | [`geo_alan_iki_kat(xs, ys)`](../../test/stdlib/test_geometri.kem) · satır 100

## [stdlib/goruntu.kem](../../stdlib/goruntu.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`bulaniklastir` | Kenar tekrarlı 3×3 kutu ortalaması, en yakın tam sayı. | O(n) | — | [`bulaniklastir([9,0],2,1)`](../../test/stdlib/test_goruntu.kem) · satır 4
`sobel` | Kenar tekrarlı Sobel, mutlak gradyan toplamını 255 ile sınırlar. | O(n) | — | [`sobel([9,0],2,1)`](../../test/stdlib/test_goruntu.kem) · satır 5
`olcekle` | Sol üst köşeye göre en yakın komşu, kaynak indisinde taban. | O(n + çıktı) | — | [`olcekle([9,0],2,1,4,1)`](../../test/stdlib/test_goruntu.kem) · satır 6
`rgb_gri` | RGB8 üçlülerinden yuvarlanmış gri, 299/587/114 ağırlıkları. | O(n) | — | [`rgb_gri([255,0,0])`](../../test/stdlib/test_goruntu.kem) · satır 3

## [stdlib/gruplu.kem](../../stdlib/gruplu.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`grup_olustur` | 16 yuvalı gruplarla tablo açar. | O(n) | En az bir yuva, 715827882 üstü panik | [`grup_olustur(17)`](../../test/stdlib/test_gruplu.kem) · satır 3
`grup_koy` | Eklerse 1, güncellerse 0 verir. | O(n) | — | [`grup_koy(t, i*256, i)`](../../test/stdlib/test_gruplu.kem) · satır 6
`grup_bul` | Anahtarın değerini okur. | O(n) | — | [`grup_bul(t, 4096)`](../../test/stdlib/test_gruplu.kem) · satır 12
`grup_sil` | Anahtarı siler. | O(n) | — | [`grup_sil(t, -1)`](../../test/stdlib/test_gruplu.kem) · satır 9
`grup_var` | Küme üyeliğini sınar. | O(n) | — | [`grup_var(t, 0)`](../../test/stdlib/test_gruplu.kem) · satır 10
`grup_benzersiz` | İlk görülme sırasıyla tekilleştirir. | O(n²) | — | [`grup_benzersiz([-2, 1, -2, 0, 1])`](../../test/stdlib/test_gruplu.kem) · satır 17

## [stdlib/istatistik.kem](../../stdlib/istatistik.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`ist_kok_tam` | Karekökü aşağı yuvarlar. | O(√n) | — | [`ist_kok_tam(144)`](../../test/stdlib/test_istatistik.kem) · satır 188
`ist_toplam` | Öğeleri toplar. | O(n) | Sonuç sığmıyorsa | [`ist_toplam(d)`](../../test/stdlib/test_istatistik.kem) · satır 11
`ist_ortalama` | Ortalamayı tamsayı olarak hesaplar. | O(n) | — | [`ist_ortalama(d)`](../../test/stdlib/test_istatistik.kem) · satır 16
`ist_medyan` | Sıralı dizinin ortasındaki değeri bulur. | O(n) | — | [`ist_medyan(d)`](../../test/stdlib/test_istatistik.kem) · satır 44
`ist_en_sik` | En sık görülen değeri bulur. | O(n log n) | — | [`ist_en_sik(d)`](../../test/stdlib/test_istatistik.kem) · satır 162
`ist_aralik` | En küçük değeri en büyükten çıkarır. | O(n) | — | [`ist_aralik(d)`](../../test/stdlib/test_istatistik.kem) · satır 88
`ist_varyans` | Kitle varyansını hesaplar. | O(n) | — | [`ist_varyans(d)`](../../test/stdlib/test_istatistik.kem) · satır 116
`ist_std_sapma` | Kitle standart sapmasını hesaplar. | O(n) | — | [`ist_std_sapma(d)`](../../test/stdlib/test_istatistik.kem) · satır 125

## [stdlib/json.kem](../../stdlib/json.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`tirnak` | Çift tırnak üretir. | O(1) | — | [`tirnak()`](../../test/stdlib/test_json.kem) · satır 36
`ters_bolu` | Ters eğik çizgi üretir. | O(1) | — | [`ters_bolu()`](../../test/stdlib/test_json.kem) · satır 37
`yaz` | JSON metni üretir. | O(n²) | Eksik alana indisle erişilirse | [`yaz(JsonDeger::Bos)`](../../test/stdlib/test_json.kem) · satır 29
`satir_sonu` | Satır sonu baytını verir. | O(1) | — | [`satir_sonu()`](../../tests/stdlib/ek/json.kem) · satır 2
`json_ayristir` | Tek JSON değeri okur. | O(n²) | — | [`json_ayristir(og)`](../../test/stdlib/test_json.kem) · satır 125
`json_alan` | Adı verilen alanı arar. | O(n) | — | [`json_alan(v, "ad")`](../../test/stdlib/test_json.kem) · satır 129
`json_indeks` | İstenen dizi öğesini arar. | O(1) | — | [`json_indeks(xs, 9)`](../../test/stdlib/test_json.kem) · satır 147
`json_sayi_al` | Tamsayıyı açar. | O(1) | — | [`json_sayi_al(e)`](../../test/stdlib/test_json.kem) · satır 153
`json_metin_al` | Metni açar. | O(1) | — | [`json_metin_al(a)`](../../test/stdlib/test_json.kem) · satır 131
`json_uzunluk` | Öğeleri sayar. | O(1) | Eksik alana indisle erişilirse | [`json_uzunluk(xs)`](../../test/stdlib/test_json.kem) · satır 146
`json_ondalik_al` | Ondalığı açar. | O(1) | — | [`json_ondalik_al(JsonDeger::Ondalik(1.25))`](../../tests/stdlib/ek/json.kem) · satır 3

## [stdlib/karma.kem](../../stdlib/karma.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`karma_normalize` | Modül aralığına indirger. | O(1) | — | [`karma_normalize(42)`](../../test/stdlib/test_karma.kem) · satır 10
`karma_modcarp` | Çarpımı modül içinde hesaplar. | O(1) | — | [`karma_modcarp(3, 5)`](../../test/stdlib/test_karma.kem) · satır 21
`karma_tam` | Tamsayının karmasını hesaplar. | O(1) | — | [`karma_tam(0)`](../../test/stdlib/test_karma.kem) · satır 34
`karma_dizi_tam` | Dizinin polinom karmasını hesaplar. | O(n) | — | [`karma_dizi_tam(d)`](../../test/stdlib/test_karma.kem) · satır 50
`karma_birlestir` | Karmaları birleştirir. | O(1) | — | [`karma_birlestir(0, 0)`](../../test/stdlib/test_karma.kem) · satır 82
`karma_kova` | Kova sayısı pozitif değilse sıfır, yoksa kova indisini verir. | O(1) | — | [`karma_kova(2228, 10)`](../../test/stdlib/test_karma.kem) · satır 92

## [stdlib/kesir.kem](../../stdlib/kesir.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`kesir_gecersiz` | Geçersiz kesir üretir. | O(1) | — | [`kesir_gecersiz()`](../../tests/stdlib/ek/kesir.kem) · satır 2
`kesir_olustur` | Sadeleştirir ve işareti paya taşır. | O(1) | — | [`kesir_olustur(2, 4)`](../../test/stdlib/test_kesir.kem) · satır 13
`kesir_pay` | Kesrin payını okur. | O(1) | Dizi boşsa | [`kesir_pay(kesir_olustur(2, 4))`](../../test/stdlib/test_kesir.kem) · satır 13
`kesir_payda` | Kesrin paydasını okur. | O(1) | İki öğeden azsa | [`kesir_payda(kesir_olustur(2, 4))`](../../test/stdlib/test_kesir.kem) · satır 17
`kesir_gecerli_mi` | Kesir geçerli mi? | O(1) | — | [`kesir_gecerli_mi(kesir_gecersiz())`](../../tests/stdlib/ek/kesir.kem) · satır 2
`kesir_topla` | Toplar. | O(1) | — | [`kesir_topla(kesir_olustur(1, 2), kesir_olustur(1, 3))`](../../test/stdlib/test_kesir.kem) · satır 47
`kesir_cikar` | Çıkarır. | O(1) | — | [`kesir_cikar(kesir_olustur(1, 2), kesir_olustur(1, 3))`](../../test/stdlib/test_kesir.kem) · satır 59
`kesir_carp` | Çarpar. | O(1) | — | [`kesir_carp(kesir_olustur(2, 3), kesir_olustur(3, 4))`](../../test/stdlib/test_kesir.kem) · satır 71
`kesir_bol` | Böler. | O(1) | — | [`kesir_bol(kesir_olustur(1, 2), kesir_olustur(1, 4))`](../../test/stdlib/test_kesir.kem) · satır 77
`kesir_neg` | İşareti çevirir. | O(1) | — | [`kesir_neg(kesir_olustur(1, 2))`](../../test/stdlib/test_kesir.kem) · satır 88
`kesir_ters` | Çarpma tersini alır. | O(1) | — | [`kesir_ters(kesir_olustur(2, 3))`](../../test/stdlib/test_kesir.kem) · satır 97
`kesir_esit_mi` | Değerler eşit mi? | O(1) | — | [`kesir_esit_mi(kesir_topla(kesir_olustur(1, 2), kesir_olustur(1, 3)), kesir_olustur(5, 6))`](../../test/stdlib/test_kesir.kem) · satır 47
`kesir_kucuk_mu` | İlki küçük mü? | O(1) | — | [`kesir_kucuk_mu(kesir_olustur(1, 3), kesir_olustur(1, 2))`](../../test/stdlib/test_kesir.kem) · satır 125
`kesir_tam_kisim` | Sıfıra doğru kırpar. | O(1) | — | [`kesir_tam_kisim(kesir_olustur(7, 2))`](../../test/stdlib/test_kesir.kem) · satır 150

## [stdlib/kilit.kem](../../stdlib/kilit.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`olustur` | Yeni bir kilit oluşturur. | O(1) | — | [`olustur()`](../../test/stdlib/test_kilit.kem) · satır 23
`kilitle` | İşlevi kilit altında çağırır. | O(1) | Yok edilmiş tutamaç | [`kilitle(k, sabit_kirkiki)`](../../test/stdlib/test_kilit.kem) · satır 24
`yok_et` | Kilidi yok eder. | O(1) | Yok edilmiş tutamaç | [`yok_et(k)`](../../test/stdlib/test_kilit.kem) · satır 73

## [stdlib/kripto/blake3.kem](../../stdlib/kripto/blake3.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`blake3_bayt` | BLAKE3 özetini hesaplar. | O(n) | Blok veya indis dizi dışına çıkarsa | [`blake3_bayt(kt_desen(1025), 1025)`](../../test/stdlib/test_kripto_kosum.kem) · satır 217

## [stdlib/kripto/cekirdek/sifre_cekirdek.kem](../../stdlib/kripto/cekirdek/sifre_cekirdek.kem)

Ortak adlarda örnek, aynı işlemi sunan dış işlevin çağrısına gider.

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`_sifre_rotl_u32` | Bir sözcüğü 32 bit içinde döndürür. | O(1) | Kaydırma 1…31 dışında | [`_sifre_rotl_u32(sabitsüre_olustur(x), 16)`](../../test/stdlib/test_kripto.kem) · satır 186
`chacha20_qr` | Bir çeyrek tur uygular. | O(1) | Blok veya indis dizi dışına çıkarsa | [`chacha20_qr(s, 0, 1, 2, 3)`](../../test/stdlib/test_kripto.kem) · satır 197
`chacha20_cekirdek` | Blok turlarını yürütür. | O(1) | Blok veya indis dizi dışına çıkarsa | [`chacha20_cekirdek(state)`](../../test/stdlib/test_kripto.kem) · satır 209
`chacha20_blok` | Akışın bir bloğunu üretir. | O(1) | Blok veya indis dizi dışına çıkarsa | [`chacha20_blok(key, 0, nonce, ks)`](../../test/stdlib/test_kripto.kem) · satır 228
`chacha20_xor_blok` | Bloktaki sözcüklere bit düzeyinde özel veya uygular. | O(1) | Blok veya indis dizi dışına çıkarsa | [`chacha20_xor_blok(ks, metin, cikti, 4)`](../../test/stdlib/test_kripto.kem) · satır 243
`poly1305_r_clamp` | r değerine maske uygular. | O(1) | Blok veya indis dizi dışına çıkarsa | [`poly1305_r_clamp(r)`](../../test/stdlib/test_kripto.kem) · satır 255
`sifre_sifir32` | Sıfırlarla dolu sözcük dizisi kurar. | O(n) | Blok veya indis dizi dışına çıkarsa | [`sifre_sifir32(8)`](../../tests/stdlib/ek/kripto.kem) · satır 26
`sifre_le32` | Baytları küçük uçlu bir sözcükte toplar. | O(1) | Blok veya indis dizi dışına çıkarsa | [`sifre_le32(b, 0)`](../../tests/stdlib/ek/kripto.kem) · satır 34
`poly1305_blok_birikim` | Blok biriktirir. | O(1) | Blok veya indis dizi dışına çıkarsa | [`poly1305_blok_birikim(h, r, m)`](../../test/stdlib/test_kripto.kem) · satır 263
`poly1305_etiket` | İleti etiketini hesaplar. | O(n) | — | [`poly1305_etiket(k, bos)`](../../tests/stdlib/ek/kripto.kem) · satır 28
`poly1305_esitlik` | İki etiketi eşitlik açısından karşılaştırır. | O(1) | Blok veya indis dizi dışına çıkarsa | [`poly1305_esitlik(t, t)`](../../tests/stdlib/ek/kripto.kem) · satır 36
`chacha20_akis` | Bayt akışını uygular. | O(n) | — | [`chacha20_akis(k, n, 0, bos, bos)`](../../tests/stdlib/ek/kripto.kem) · satır 30
`aead_chacha20_poly1305_bayt_sifrele` | Baytları mühürler. | O(n) | — | [`aead_chacha20_poly1305_bayt_sifrele(k, n, bos, bos, bos, t)`](../../tests/stdlib/ek/kripto.kem) · satır 31
`aead_chacha20_poly1305_bayt_ac` | Etiketi denetleyip açar. | O(n) | — | [`aead_chacha20_poly1305_bayt_ac(k, n, bos, bos, t, bos)`](../../tests/stdlib/ek/kripto.kem) · satır 38
`sifre_sozcuk_sinir` | Sözcük sınırını denetler. | O(1) | Blok veya indis dizi dışına çıkarsa | [`sifre_sozcuk_sinir(t, 5)`](../../tests/stdlib/ek/kripto.kem) · satır 37
`sifre_baytlara` | Sözcükleri baytlara ayırır. | O(n) | Blok veya indis dizi dışına çıkarsa | [`sifre_baytlara(t, 4)`](../../tests/stdlib/ek/kripto.kem) · satır 33
`aead_chacha20_poly1305_sifrele` | Sözcükleri mühürler. | O(n) | — | [`aead_chacha20_poly1305_sifrele(key, nonce, aad, 2, pt, 2, ct, tag)`](../../test/stdlib/test_kripto.kem) · satır 471

## [stdlib/kripto/drbg_chacha20.kem](../../stdlib/kripto/drbg_chacha20.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`rastgele_aygit_ac` | Tohumdan üretici kurar. | O(n) | Çağrılan işlev paniklerse | [`rastgele_aygit_ac(prk, sha256_bayt, chacha20_blok)`](../../tests/stdlib/ek/kripto.kem) · satır 20
`rastgele_aygit_oku` | Bayt üretip durumu ilerletir. | O(n) | — | [`rastgele_aygit_oku(&değişken d, 0)`](../../tests/stdlib/ek/kripto.kem) · satır 23

## [stdlib/kripto/egri25519.kem](../../stdlib/kripto/egri25519.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`x25519` | Ortak değeri hesaplar. | O(n) | — | [`x25519(bos, bos)`](../../tests/stdlib/ek/kripto.kem) · satır 12
`ed25519_acik_anahtar` | Açık anahtarı üretir. | O(n) | Çağrılan işlev paniklerse | [`ed25519_acik_anahtar(sha512_ozet, bos)`](../../tests/stdlib/ek/kripto.kem) · satır 13
`ed25519_imzala` | İmzalar. | O(n) | Çağrılan işlev paniklerse | [`ed25519_imzala(sha512_ozet, bos, bos)`](../../tests/stdlib/ek/kripto.kem) · satır 14
`ed25519_dogrula` | İmzayı doğrular. | O(n) | Çağrılan işlev paniklerse | [`ed25519_dogrula(sha512_ozet, bos, bos, bos)`](../../tests/stdlib/ek/kripto.kem) · satır 15

## [stdlib/kripto/hkdf_sha256.kem](../../stdlib/kripto/hkdf_sha256.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`hkdf_sha256_cikar` | Ara anahtar üretir. | O(n) | Çağrılan işlev paniklerse | [`hkdf_sha256_cikar(bos, bos)`](../../tests/stdlib/ek/kripto.kem) · satır 16
`hkdf_sha256_genislet` | Çıktı anahtarı üretir. | O(n) | Çağrılan işlev paniklerse | [`hkdf_sha256_genislet(prk, bos, 8161)`](../../tests/stdlib/ek/kripto.kem) · satır 17

## [stdlib/kripto/karma.kem](../../stdlib/kripto/karma.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`sha256_yeni` | Boş özet durumu kurar. | O(1) | — | [`sha256_yeni()`](../../tests/stdlib/ek/kripto.kem) · satır 42
`sha256_ekle` | Gizli bayt aralığını özete katar. | O(n) | Aralık dizi dışına çıkarsa | [`sha256_ekle(&değişken c, ab, 0, 2)`](../../tests/stdlib/ek/kripto.kem) · satır 43
`sha256_ekle_acik` | Açık bayt aralığını özete katar. | O(n) | Aralık dizi dışına çıkarsa | [`sha256_ekle_acik(&değişken c, abc, 2, 1)`](../../tests/stdlib/ek/kripto.kem) · satır 44
`sha256_bitir` | Dolguyu yazar ve özeti verir. | O(1) | — | [`sha256_bitir(&değişken c)`](../../tests/stdlib/ek/kripto.kem) · satır 45
`sha256_bayt` | SHA-256 özetini hesaplar. | O(n) | Blok veya indis dizi dışına çıkarsa | [`sha256_bayt(m, 56)`](../../test/stdlib/test_kripto_kosum.kem) · satır 177
`hmac_sha256_bos` | Kurulmamış HMAC durumu verir. | O(1) | — | [`hmac_sha256_bos()`](../../tests/stdlib/ek/kripto.kem) · satır 47
`hmac_sha256_kur` | Anahtarı HMAC durumuna işler. | O(n) | Aralık dizi dışına çıkarsa | [`hmac_sha256_kur(ab, 2)`](../../tests/stdlib/ek/kripto.kem) · satır 48
`hmac_sha256_sil` | HMAC durumunu sıfırlar. | O(1) | — | [`hmac_sha256_sil(&h)`](../../tests/stdlib/ek/kripto.kem) · satır 57
`hmac_sha256_basla` | İletinin özet durumunu başlatır. | O(1) | Durum kurulmamışsa | [`hmac_sha256_basla(&h, &değişken m)`](../../tests/stdlib/ek/kripto.kem) · satır 52
`hmac_sha256_bitir` | İletinin etiketini verir. | O(1) | Durum kurulmamışsa | [`hmac_sha256_bitir(&h, &değişken m)`](../../tests/stdlib/ek/kripto.kem) · satır 54
`hmac_sha256` | HMAC-SHA256 etiketini hesaplar. | O(n) | Blok veya indis dizi dışına çıkarsa | [`hmac_sha256(k1, 20, m1, 8)`](../../test/stdlib/test_kripto_kosum.kem) · satır 186

## [stdlib/kripto/sha384.kem](../../stdlib/kripto/sha384.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`sha384_ozet` | SHA-384 özetini hesaplar. | O(n) | — | [`sha384_ozet(bos)`](../../tests/stdlib/ek/kripto.kem) · satır 19

## [stdlib/kripto/sha512.kem](../../stdlib/kripto/sha512.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`sha512_ozet` | SHA-512 özetini hesaplar. | O(n) | — | [`sha512_ozet(bos)`](../../tests/stdlib/ek/kripto.kem) · satır 35
`hmac_sha512` | HMAC-SHA512 etiketini hesaplar. | O(n) | — | [`hmac_sha512(bos, bos)`](../../tests/stdlib/ek/kripto.kem) · satır 19

## [stdlib/kripto/sifre.kem](../../stdlib/kripto/sifre.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`chacha20_blok` | Akışın bir bloğunu üretir. | O(1) | Blok veya indis dizi dışına çıkarsa | [`chacha20_blok(key, 0, nonce, ks)`](../../test/stdlib/test_kripto.kem) · satır 228
`poly1305_r_clamp` | r değerine maske uygular. | O(1) | Blok veya indis dizi dışına çıkarsa | [`poly1305_r_clamp(r)`](../../test/stdlib/test_kripto.kem) · satır 255
`sifre_le32` | Baytları küçük uçlu bir sözcükte toplar. | O(1) | Blok veya indis dizi dışına çıkarsa | [`sifre_le32(b, 0)`](../../tests/stdlib/ek/kripto.kem) · satır 34
`poly1305_blok_birikim` | Blok biriktirir. | O(1) | Blok veya indis dizi dışına çıkarsa | [`poly1305_blok_birikim(h, r, m)`](../../test/stdlib/test_kripto.kem) · satır 263
`poly1305_etiket` | İleti etiketini hesaplar. | O(n) | — | [`poly1305_etiket(k, bos)`](../../tests/stdlib/ek/kripto.kem) · satır 28
`poly1305_esit` | İki etiketi eşitlik açısından karşılaştırır. | O(1) | Blok veya indis dizi dışına çıkarsa | [`poly1305_esit(t, k)`](../../tests/stdlib/ek/kripto.kem) · satır 29
`chacha20_akis` | Bayt akışını uygular. | O(n) | — | [`chacha20_akis(k, n, 0, bos, bos)`](../../tests/stdlib/ek/kripto.kem) · satır 30
`aead_chacha20_poly1305_bayt_sifrele` | Baytları mühürler. | O(n) | — | [`aead_chacha20_poly1305_bayt_sifrele(k, n, bos, bos, bos, t)`](../../tests/stdlib/ek/kripto.kem) · satır 31
`aead_chacha20_poly1305_bayt_dogrula` | Etiketi denetleyip açar. | O(n) | — | [`aead_chacha20_poly1305_bayt_dogrula(k, n, bos, bos, t, bos)`](../../tests/stdlib/ek/kripto.kem) · satır 32
`aead_chacha20_poly1305_sifrele` | Sözcükleri mühürler. | O(n) | — | [`aead_chacha20_poly1305_sifrele(key, nonce, aad, 2, pt, 2, ct, tag)`](../../test/stdlib/test_kripto.kem) · satır 471
`aead_chacha20_poly1305_dogrula` | Sözcükleri doğrulayıp açar. | O(n) | — | [`aead_chacha20_poly1305_dogrula(key, nonce, aad, 1, ct, 1, tag, pt)`](../../test/stdlib/test_kripto.kem) · satır 282

## [stdlib/kuyruk.kem](../../stdlib/kuyruk.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`kuyruk_olustur_tam` | Boş bir tamsayı kuyruğu kurar. | O(1) | — | [`kuyruk_olustur_tam()`](../../test/stdlib/test_kuyruk.kem) · satır 13
`kuyruk_olustur_metin` | Boş bir metin kuyruğu kurar. | O(1) | — | [`kuyruk_olustur_metin()`](../../test/stdlib/test_kuyruk.kem) · satır 17
`kuyruk_boyut` | Öğeleri sayar. | O(1) | — | [`kuyruk_boyut(kuyruk_olustur_metin())`](../../test/stdlib/test_kuyruk.kem) · satır 17
`kuyruk_bos_mu` | Kuyruk boş mu? | O(1) | — | [`kuyruk_bos_mu(kuyruk_olustur_tam())`](../../test/stdlib/test_kuyruk.kem) · satır 13
`kuyruk_on` | İlk öğeyi arar. | O(1) | — | [`kuyruk_on(kuyruk_ekle(kuyruk_ekle(k, 10), 20))`](../../test/stdlib/test_kuyruk.kem) · satır 28
`kuyruk_ekle` | Sona ekler. | O(1) | — | [`kuyruk_ekle(kuyruk_ekle(k, 10), 20)`](../../test/stdlib/test_kuyruk.kem) · satır 23
`kuyruk_cikar` | İlk öğeyi dışarıda bırakarak kopyalar. | O(n) | — | [`kuyruk_cikar([10, 20, 30])`](../../test/stdlib/test_kuyruk.kem) · satır 56

## [stdlib/matris.kem](../../stdlib/matris.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`mat_eleman_sayisi` | Öğeleri sayar. | O(1) | — | [`mat_eleman_sayisi(mat_olustur(2, 3, 7))`](../../test/stdlib/test_matris.kem) · satır 52
`mat_gecerli_mi` | Boyutların öğe sayısına uyup uymadığını sınar. | O(1) | — | [`mat_gecerli_mi(m, 2, 3)`](../../test/stdlib/test_matris.kem) · satır 15
`mat_al` | Hücre okur. | O(1) | Sütun dizinin boyunu bölmüyorsa ya da konum dışarıdaysa | [`mat_al(m, 3, 1, 2)`](../../test/stdlib/test_matris.kem) · satır 31
`mat_yaz` | Hücre yazar. | O(1) | Sütun dizinin boyunu bölmüyorsa ya da konum dışarıdaysa | [`mat_yaz(m, 2, 1, 0, 42)`](../../test/stdlib/test_matris.kem) · satır 41
`mat_olustur` | Matris kurar. | O(n) | Eksi ya da sığmayan boyut | [`mat_olustur(2, 3, 7)`](../../test/stdlib/test_matris.kem) · satır 52
`mat_birim` | Birim matris oluşturur. | O(n²) | Eksi ya da sığmayan boyut | [`mat_birim(3)`](../../test/stdlib/test_matris.kem) · satır 60
`mat_topla` | Elemanları toplar. | O(n) | Boylar farklıysa ya da eleman sığmıyorsa | [`mat_topla(a, b)`](../../test/stdlib/test_matris.kem) · satır 75
`mat_skaler_carp` | Skalerle çarpar. | O(n) | Eleman sığmıyorsa | [`mat_skaler_carp(m, 2)`](../../test/stdlib/test_matris.kem) · satır 87
`mat_carp` | İki matrisi çarpar. | O(m·n·p) | Boyutlar dizilere uymuyorsa ya da eleman sığmıyorsa | [`mat_carp(a, b, 2, 2, 2)`](../../test/stdlib/test_matris.kem) · satır 94
`mat_transpoze` | Satır ve sütunları değiştirir. | O(n) | Boyutlar diziye uymuyorsa | [`mat_transpoze(a, 2, 3)`](../../test/stdlib/test_matris.kem) · satır 123
`mat_iz` | Köşegendeki sayıları toplar. | O(n) | Dizi n x n değilse ya da sonuç sığmıyorsa | [`mat_iz(mat_birim(3), 3)`](../../test/stdlib/test_matris.kem) · satır 68

## [stdlib/metin.kem](../../stdlib/metin.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`esit_mi` | Metinlerin içeriklerini eşitlik açısından sınar. | O(n) | — | [`esit_mi("merhaba", "merhaba")`](../../test/stdlib/test_metin.kem) · satır 9
`farkli_mi` | Metinlerin içeriklerinin farklı olup olmadığını sınar. | O(n) | — | [`farkli_mi("a", "b")`](../../test/stdlib/test_metin.kem) · satır 17
`bos_mu` | Boş mu? | O(1) | — | [`bos_mu("")`](../../test/stdlib/test_metin.kem) · satır 26
`dolu_mu` | Dolu mu? | O(1) | — | [`dolu_mu("x")`](../../test/stdlib/test_metin.kem) · satır 34
`sarmala` | Seçimlik metne sarar. | O(1) | — | [`sarmala("dolu")`](../../test/stdlib/test_metin.kem) · satır 43
`uzunluk` | Uzunluğu bayt cinsinden verir. | O(n) | — | [`uzunluk("merhaba")`](../../test/stdlib/test_metin.kem) · satır 62
`birlestir` | Uç uca ekler. | O(n) | — | [`birlestir("merhaba", " dünya")`](../../test/stdlib/test_metin.kem) · satır 71
`birlestir_uc` | Üç parçayı ekler. | O(n) | — | [`birlestir_uc("a", "b", "c")`](../../test/stdlib/test_metin.kem) · satır 85
`kes` | İstenen bayt kesitini alır. | O(n) | — | [`kes("merhaba", 0, 4)`](../../test/stdlib/test_metin.kem) · satır 90
`bol` | Karakterden böler. | O(n²) | — | [`bol("ç,,a,", ',')`](../../tests/stdlib/ek/metin.kem) · satır 7
`kucukharf` | Küçük harfe çevirir. | O(n) | — | [`kucukharf("ÇĞIİÖŞÜ")`](../../tests/stdlib/ek/metin.kem) · satır 4
`buyukharf` | Büyük harfe çevirir. | O(n) | — | [`buyukharf("çğıiöşü")`](../../tests/stdlib/ek/metin.kem) · satır 3
`icerir` | Altdizgi içeriyor mu? | O(n·m) | — | [`icerir("merhaba", "merhaba")`](../../test/stdlib/test_metin.kem) · satır 136
`baslar_ile` | Önek sınar. | O(n) | — | [`baslar_ile("merhaba", "merhaba")`](../../test/stdlib/test_metin.kem) · satır 145
`biter_ile` | Sonek sınar. | O(n) | — | [`biter_ile("merhaba", "merhaba")`](../../test/stdlib/test_metin.kem) · satır 153
`kirp` | Kenar boşluklarını siler. | O(n) | — | [`kirp(" merhaba ")`](../../test/stdlib/test_metin.kem) · satır 162
`yer_degistir` | Eşleşmeleri değiştirir. | O(n·m) | — | [`yer_degistir("merhaba dünya", "dünya", "evren")`](../../test/stdlib/test_metin.kem) · satır 178
`tekrarla` | Art arda yazar. | O(n·k) | — | [`tekrarla("ş", 5)`](../../tests/stdlib/ek/metin.kem) · satır 8
`cp_bayt_sayisi` | Baş bayttan kodun kaç bayt tutacağını bulur. | O(1) | — | [`cp_bayt_sayisi(65)`](../../test/stdlib/test_metin.kem) · satır 237
`karakter_sayisi` | Kod noktalarını sayar. | O(n²) | — | [`karakter_sayisi("merhaba")`](../../test/stdlib/test_metin.kem) · satır 186
`yansit` | Karakterleri ters dizer. | O(n²) | — | [`yansit("merhaba")`](../../test/stdlib/test_metin.kem) · satır 174
`bol_metin` | Ayraçtan böler. | O(n²) | — | [`bol_metin("a,b,c", ",")`](../../test/stdlib/test_metin.kem) · satır 246
`birlestir_liste` | Ayraçla birleştirir. | O(parça sayısı + çıktı boyu) | — | [`birlestir_liste(bol("ç,,a,", ','), "\|")`](../../tests/stdlib/ek/metin.kem) · satır 7
`indeks` | İlk eşleşmenin bayt indisini arar. | O(n²) | — | [`indeks("merhaba", "hab")`](../../test/stdlib/test_metin.kem) · satır 272
`say` | Oluşumları sayar. | O(n²) | — | [`say("aXbXcX", "X")`](../../test/stdlib/test_metin.kem) · satır 297
`on_ek_kaldir` | Öneki çıkarır. | O(n) | — | [`on_ek_kaldir("merhaba", "mer")`](../../test/stdlib/test_metin.kem) · satır 310
`son_ek_kaldir` | Soneki çıkarır. | O(n) | — | [`son_ek_kaldir("merhaba", "aba")`](../../test/stdlib/test_metin.kem) · satır 318
`doldur_sol` | Soldan tamamlar. | O(n²) | — | [`doldur_sol("42", 5, "0")`](../../test/stdlib/test_metin.kem) · satır 327
`doldur_sag` | Sağdan tamamlar. | O(n²) | — | [`doldur_sag("ab", 5, ".")`](../../test/stdlib/test_metin.kem) · satır 335
`basharf_buyut` | İlk harfi büyütür. | O(n) | — | [`basharf_buyut("merhaba")`](../../test/stdlib/test_metin.kem) · satır 340
`bul_tum` | Konumları toplar. | O(n²) | — | [`bul_tum("aXbXcX", "X")`](../../test/stdlib/test_metin.kem) · satır 367
`degistir_ilk` | İlk oluşumu değiştirir. | O(n²) | — | [`degistir_ilk("aXbXc", "X", "-")`](../../test/stdlib/test_metin.kem) · satır 385
`kes_arasi` | İki sınırın arasını alır. | O(n²) | — | [`kes_arasi("[ad]Ali[/ad]", "[ad]", "[/ad]")`](../../test/stdlib/test_metin.kem) · satır 396
`sadece_rakam_mi` | Yalnız rakam mı? | O(n²) | — | [`sadece_rakam_mi("12345")`](../../test/stdlib/test_metin.kem) · satır 418
`sadece_harf_mi` | Yalnız harf mi? | O(n²) | — | [`sadece_harf_mi("merhaba")`](../../test/stdlib/test_metin.kem) · satır 423
`son_indeks` | Son eşleşmenin bayt indisini bulur. | O(n²) | — | [`son_indeks("abcabc", "bc")`](../../test/stdlib/test_metin.kem) · satır 466
`kirp_sol` | Sol boşluğu atar. | O(n²) | — | [`kirp_sol(s)`](../../test/stdlib/test_metin.kem) · satır 491
`kirp_sag` | Sağ boşluğu atar. | O(n²) | — | [`kirp_sag(s)`](../../test/stdlib/test_metin.kem) · satır 496
`sozluk_karsilastir` | Bayt sırasıyla karşılaştırır. | O(n²) | — | [`sozluk_karsilastir("abc", "abd")`](../../test/stdlib/test_metin.kem) · satır 500
`kod_noktalari` | Kod noktalarını açar. | O(n²) | — | [`kod_noktalari("aç€😀")`](../../test/stdlib/test_metin.kem) · satır 509

## [stdlib/obek.kem](../../stdlib/obek.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`obek_boyut` | Öğeleri sayar. | O(1) | — | [`obek_boyut(obek_ekle(obek_ekle(o, 10), 20))`](../../test/stdlib/test_obek.kem) · satır 62
`obek_bos_mu` | Boş mu? | O(1) | — | [`obek_bos_mu(o)`](../../test/stdlib/test_obek.kem) · satır 113
`obek_gecerli_mi` | Ebeveyn sırası geçerli mi? | O(n) | — | [`obek_gecerli_mi(obek_kur([5, 3, 8, 1, 9, 2]))`](../../test/stdlib/test_obek.kem) · satır 13
`obek_tepe` | En küçük değeri seçer. | O(1) | — | [`obek_tepe(obek_kur([5, 3, 8, 1, 9, 2]))`](../../test/stdlib/test_obek.kem) · satır 17
`obek_ekle` | Ekleyip yukarı eler. | O(log n) | — | [`obek_ekle(obek_ekle(obek_ekle(o, 5), 2), 8)`](../../test/stdlib/test_obek.kem) · satır 48
`obek_kur` | Alttan öbek kurar. | O(n) | — | [`obek_kur([5, 3, 8, 1, 9, 2])`](../../test/stdlib/test_obek.kem) · satır 13
`obek_cek` | Kökü çıkarıp aşağı eler. | O(n) | — | [`obek_cek(obek_kur([5, 3, 8, 1]))`](../../test/stdlib/test_obek.kem) · satır 77

## [stdlib/opsiyonel.kem](../../stdlib/opsiyonel.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`var_mi` | Değer var mı? | O(1) | — | [`var_mi(filtre(a, tek))`](../../tests/stdlib/ek/opsiyonel.kem) · satır 12
`yok_mu` | Değer yok mu? | O(1) | — | [`yok_mu(o)`](../../test/stdlib/test_opsiyonel.kem) · satır 19
`bos_mu` | Boş mu? | O(1) | — | [`bos_mu(o)`](../../test/stdlib/test_opsiyonel.kem) · satır 29
`ya_da_varsayilan` | Yedeğe düşer. | O(1) | — | [`ya_da_varsayilan(o, 0)`](../../test/stdlib/test_opsiyonel.kem) · satır 35
`ilk_var` | İlk dolu seçeneği döndürür. | O(1) | — | [`ilk_var(a, b)`](../../test/stdlib/test_opsiyonel.kem) · satır 52
`her_iki_var` | İkisi dolu mu? | O(1) | — | [`her_iki_var(a, b)`](../../test/stdlib/test_opsiyonel.kem) · satır 66
`esit_mi` | Etiketleri ve varsa içerikleri karşılaştırır. | O(1) | — | [`esit_mi(a, b)`](../../test/stdlib/test_opsiyonel.kem) · satır 74
`sarmala` | Değeri seçimliğe sarar. | O(1) | — | [`sarmala(42)`](../../test/stdlib/test_opsiyonel.kem) · satır 91
`bos_olustur` | Boş seçimlik kurar. | O(1) | — | [`bos_olustur(1)`](../../tests/stdlib/ek/opsiyonel.kem) · satır 11
`harita` | Varsa dönüştürür. | O(1) | Çağrılan işlev paniklerse | [`harita(a, artir)`](../../tests/stdlib/ek/opsiyonel.kem) · satır 8
`filtre` | Koşulla süzer. | O(1) | Çağrılan işlev paniklerse | [`filtre(b, tek)`](../../tests/stdlib/ek/opsiyonel.kem) · satır 9
`bagla` | Seçimlik işlemi zincirler. | O(1) | Çağrılan işlev paniklerse | [`bagla(filtre(b, tek), iki)`](../../tests/stdlib/ek/opsiyonel.kem) · satır 9
`ya_da_cagir` | Boşsa üretir. | O(1) | Çağrılan işlev paniklerse | [`ya_da_cagir(c, yedek)`](../../tests/stdlib/ek/opsiyonel.kem) · satır 10
`harita_ya_da` | Dönüştürür veya yedeği verir. | O(1) | Çağrılan işlev paniklerse | [`harita_ya_da(o, 0, iki_kat_opt)`](../../test/stdlib/test_opsiyonel.kem) · satır 178
`say` | Öğeleri sayar. | O(1) | — | [`say(o)`](../../test/stdlib/test_opsiyonel.kem) · satır 188
`harita_tam` | Sayıyı dönüştürür. | O(1) | Çağrılan işlev paniklerse | [`harita_tam(o, iki_kat_lokal)`](../../test/stdlib/test_opsiyonel.kem) · satır 100
`filtre_tam` | Sayıyı süzer. | O(1) | Çağrılan işlev paniklerse | [`filtre_tam(o, pozitif_filtre)`](../../test/stdlib/test_opsiyonel.kem) · satır 115
`bagla_tam` | Sayı işlemi zincirler. | O(1) | Çağrılan işlev paniklerse | [`bagla_tam(o, guvenli_ters)`](../../test/stdlib/test_opsiyonel.kem) · satır 133
`ya_da_cagir_tam` | Boşsa sayı üretir. | O(1) | Çağrılan işlev paniklerse | [`ya_da_cagir_tam(o, varsayilan_uretici)`](../../test/stdlib/test_opsiyonel.kem) · satır 148
`harita_metin` | Metni dönüştürür. | O(1) | Çağrılan işlev paniklerse | [`harita_metin(o, kimlik_metin)`](../../test/stdlib/test_opsiyonel.kem) · satır 161
`filtre_metin` | Metni süzer. | O(1) | Çağrılan işlev paniklerse | [`filtre_metin(o, bos_degil)`](../../test/stdlib/test_opsiyonel.kem) · satır 169

## [stdlib/paralel.kem](../../stdlib/paralel.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`mat_carp_paralel` | Satırlara bölerek matris çarpar. | O(mnp) | Uyumsuz boyut veya taşan öğe | [`mat_carp_paralel([1, 2], [3, 4], 1, 2, 1)`](../../test/stdlib/test_paralel.kem) · satır 58
`parcala` | Yarı açık aralığı bağımsız kopyalar. | O(n) | — | [`parcala(a, -1, 7)`](../../test/stdlib/test_paralel.kem) · satır 54
`sirala` | tam32 dizisini yerinde artan sıralar. | O(n) | — | [`sirala([], 2)`](../../test/stdlib/test_paralel.kem) · satır 52
`esle` | Öğeleri aynı sırayla dönüştürür. | O(n) | — | [`esle(a, katla, p)`](../../test/stdlib/test_paralel.kem) · satır 16
`indirge` | Soldan sağa birleştirir. | O(n) | — | [`indirge(a, 0, topla216, p)`](../../test/stdlib/test_paralel.kem) · satır 30
`tara` | Her öğe dahil önek değerlerini verir. | O(n) | — | [`tara(a, 0, topla216, p)`](../../test/stdlib/test_paralel.kem) · satır 17
`kesirli_topla` | 1024 öğelik parça toplamlarını sırayla toplar. | O(n) | — | [`kesirli_topla(k)`](../../test/stdlib/test_paralel.kem) · satır 65
`satir_esle` | Metin satırlarını sırayla tam32 sonuçlarına eşler. | O(n + işlem maliyeti) | — | [`satir_esle([], satir_boy, 0)`](../../test/stdlib/test_paralel.kem) · satır 37

## [stdlib/rastgele.kem](../../stdlib/rastgele.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`rastgele_tohumla` | Durumu aralığa taşır. | O(1) | — | [`rastgele_tohumla(0)`](../../test/stdlib/test_rastgele.kem) · satır 34
`rastgele_sonraki` | MINSTD üreticisini bir adım ilerletir. | O(1) | — | [`rastgele_sonraki(1)`](../../test/stdlib/test_rastgele.kem) · satır 42
`rastgele_aralikta` | Aralığa indirger. | O(1) | — | [`rastgele_aralikta(16807, 0, 10)`](../../test/stdlib/test_rastgele.kem) · satır 54
`rastgele_dizi` | Sayı dizisi üretir. | O(n) | — | [`rastgele_dizi(5, 0)`](../../test/stdlib/test_rastgele.kem) · satır 68
`rastgele_karistir` | Öğeleri Fisher–Yates yöntemiyle karıştırır. | O(n) | — | [`rastgele_karistir(d, 42)`](../../test/stdlib/test_rastgele.kem) · satır 91

## [stdlib/regex.kem](../../stdlib/regex.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`derle` | Deseni derler. | O(n·m) | — | [`derle(desen)`](../../tests/stdlib/ek/regex.kem) · satır 18
`ara` | İlk eşleşmeyi arar. | O(n·m) | — | [`ara(&değişken r, "baa")`](../../tests/stdlib/ek/regex.kem) · satır 3
`grup_sayisi` | Yakalama gruplarını sayar. | O(1) | — | [`grup_sayisi(&değişken r)`](../../tests/stdlib/ek/regex.kem) · satır 2
`ara_gruplar` | Yakalanan grupların aralıklarını verir. | O(n·m) | — | [`ara_gruplar(&değişken r, girdi)`](../../test/stdlib/test_regex.kem) · satır 62
`grup_metin` | Yakalanan metni döndürür. | O(n·m) | — | [`grup_metin(girdi, y, k)`](../../test/stdlib/test_regex.kem) · satır 65
`tam_eslesir` | Tüm metin uyuyor mu? | O(n·m) | — | [`tam_eslesir(&değişken r, girdi)`](../../test/stdlib/test_regex.kem) · satır 44
`eslesir` | Eşleşme var mı? | O(n·m) | — | [`eslesir(&değişken r, girdi)`](../../test/stdlib/test_regex.kem) · satır 19
`tum_bul` | Çakışmayan eşleşmeleri toplar. | O(n²·m) | — | [`tum_bul(&değişken r, bayt_metni(b))`](../../tests/stdlib/ek/regex.kem) · satır 20
`degistir` | Eşleşmeleri değiştirir. | O(n²·m) | — | [`degistir(&değişken r, "a12b345c", "#")`](../../test/stdlib/test_regex.kem) · satır 151

## [stdlib/semafor.kem](../../stdlib/semafor.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`olustur` | İzin sayısını kurar. | O(1) | — | [`olustur(1)`](../../test/stdlib/test_semafor.kem) · satır 22
`semaforda` | İzin alır, çalıştırır ve iade eder. | O(1) | Yok edilmiş tutamaç | [`semaforda(s, sabit_kirkiki)`](../../test/stdlib/test_semafor.kem) · satır 23
`yok_et` | Semaforu siler. | O(1) | Yok edilmiş tutamaç | [`yok_et(s)`](../../test/stdlib/test_semafor.kem) · satır 65

## [stdlib/ses.kem](../../stdlib/ses.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`ses_karistir` | PCM16 doygun toplama. | O(n) | — | [`ses_karistir([32767],[1])`](../../test/stdlib/test_ses.kem) · satır 3
`ses_suz` | Sıfır geçmişli Q15 FIR, sıfıra doğru keser ve doyurur. | O(nk + k) | — | [`ses_suz([2,4],[16384,16384])`](../../test/stdlib/test_ses.kem) · satır 4
`ses_ornekle` | Doğrusal ara değer, son örnek sabit, süzme çağıranda. | O(n + çıktı) | — | [`ses_ornekle([2,4],1,2)`](../../test/stdlib/test_ses.kem) · satır 5

## [stdlib/seyrek.kem](../../stdlib/seyrek.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`mat_blok_carp` | Önbellek bütçeli yoğun çarpım, paralel kip satırları böler. | O(mnp) | — | [`mat_blok_carp(a,[4.0,2.0,2.0,5.0],2,2,2,65536,yanlış)`](../../test/stdlib/test_seyrek.kem) · satır 4
`mat_lu` | Kısmi pivotlu LU, her bloğun sonunda n takas indisi. | O(kn³) | — | [`mat_lu(a,2,yanlış)`](../../test/stdlib/test_seyrek.kem) · satır 8
`mat_cholesky` | Alt üçgen Cholesky çarpanı. | O(kn³) | — | [`mat_cholesky(a,2,yanlış)`](../../test/stdlib/test_seyrek.kem) · satır 12
`mat_coz` | LU ile her sisteme bir sağ taraf çözer. | O(kn³) | — | [`mat_coz(a,[6.0,7.0],2,yanlış)`](../../test/stdlib/test_seyrek.kem) · satır 16
`csr_carp` | CSR ile yoğun matris veya vektör çarpımı, k kayıt ve p çıktı sütunu. | O((m+n+k)p) | — | [`csr_carp([0,1,1],[1],[3.0],2,[4.0,5.0],1)`](../../test/stdlib/test_seyrek.kem) · satır 21
`csr_iki_carp` | İki CSR matrisin yoğun çarpımını verir, k toplam kayıt ve t eşleşen çift. | O(mp+n+k+t) | — | [`csr_iki_carp([0,1],[1],[3.0],[0,0,1],[0],[5.0],1)`](../../test/stdlib/test_seyrek.kem) · satır 25

## [stdlib/siralama.kem](../../stdlib/siralama.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`olcutle_sirala` | Diziyi verilen ölçüt işleviyle yerinde ve kararlı sıralar. | O(n log n) | — | [`olcutle_sirala(d, kayit_once)`](../../test/stdlib/test_siralama.kem) · satır 18
`metin_sirala` | Metinleri bayt sırasına yerinde ve kararlı dizer. | O(n log n + toplam bayt) | — | [`metin_sirala(xs)`](../../test/stdlib/test_siralama.kem) · satır 77

## [stdlib/sirali.kem](../../stdlib/sirali.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`sirali_boyut` | Öğeleri sayar. | O(1) | — | [`sirali_boyut(sirali_ekle([10, 30], 20))`](../../test/stdlib/test_sirali.kem) · satır 41
`sirali_dogrula` | Öğelerin sıralı olup olmadığını sınar. | O(n) | — | [`sirali_dogrula(sirali_ekle([10, 30], 20))`](../../test/stdlib/test_sirali.kem) · satır 45
`sirali_konum` | Öğenin sıralamayı bozmadan ekleneceği indisi bulur. | O(log n) | — | [`sirali_konum(d, 20)`](../../test/stdlib/test_sirali.kem) · satır 16
`sirali_ekle` | Öğeyi sıralamayı koruyarak ekler. | O(n) | — | [`sirali_ekle([10, 30], 20)`](../../test/stdlib/test_sirali.kem) · satır 41
`birlestir_sirali` | Sıralı dizileri eşit öğelerin sırasını koruyarak birleştirir. | O(n) | — | [`birlestir_sirali([1, 3, 5], [2, 4])`](../../test/stdlib/test_sirali.kem) · satır 71
`hizli_sirala` | Diziyi hızlı sıralama yöntemiyle yerinde sıralar. | O(n log n) | — | [`hizli_sirala(d)`](../../test/stdlib/test_sirali.kem) · satır 100

## [stdlib/sonuc.kem](../../stdlib/sonuc.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`tamam_yap` | Başarılı bir sonuç oluşturur. | O(1) | — | [`tamam_yap(42)`](../../test/stdlib/test_sonuc.kem) · satır 9
`hata_yap` | Hata sonucu oluşturur. | O(1) | — | [`hata_yap("baz hata")`](../../test/stdlib/test_sonuc.kem) · satır 13
`basarili_mi` | Başarılı mı? | O(1) | — | [`basarili_mi(c)`](../../tests/stdlib/ek/sonuc.kem) · satır 8
`basarisiz_mi` | Hatalı mı? | O(1) | — | [`basarisiz_mi(r)`](../../test/stdlib/test_sonuc.kem) · satır 242
`ya_da` | Hata durumunda yedeği döndürür. | O(1) | — | [`ya_da(c, 0)`](../../tests/stdlib/ek/sonuc.kem) · satır 8
`harita` | Başarıyı dönüştürür. | O(1) | Çağrılan işlev paniklerse | [`harita(a, artir)`](../../tests/stdlib/ek/sonuc.kem) · satır 6
`harita_hata` | Hatayı dönüştürür. | O(1) | Çağrılan işlev paniklerse | [`harita_hata(d, artir)`](../../tests/stdlib/ek/sonuc.kem) · satır 10
`bagla` | Sonuç işlemi zincirler. | O(1) | Çağrılan işlev paniklerse | [`bagla(b, iki)`](../../tests/stdlib/ek/sonuc.kem) · satır 7
`sonuc_to_opsiyonel` | Başarıyı seçer. | O(1) | — | [`sonuc_to_opsiyonel(r)`](../../test/stdlib/test_sonuc.kem) · satır 195
`sonuc_hata_opsiyonel` | Hatayı seçer. | O(1) | — | [`sonuc_hata_opsiyonel(r)`](../../test/stdlib/test_sonuc.kem) · satır 213
`opsiyonel_to_sonuc` | Boşsa hata kurar. | O(1) | — | [`opsiyonel_to_sonuc(o, 0 - 1)`](../../test/stdlib/test_sonuc.kem) · satır 233
`k_tamam` | Başarılı bir sonuç oluşturur. | O(1) | — | [`k_tamam(42)`](../../test/stdlib/test_sonuc.kem) · satır 18
`k_hata` | Hata sonucu oluşturur. | O(1) | — | [`k_hata(8)`](../../tests/stdlib/ek/sonuc.kem) · satır 14
`k_basarili_mi` | Başarılı mı? | O(1) | — | [`k_basarili_mi(r)`](../../test/stdlib/test_sonuc.kem) · satır 28
`k_basarisiz_mi` | Hatalı mı? | O(1) | — | [`k_basarisiz_mi(r)`](../../test/stdlib/test_sonuc.kem) · satır 38
`k_ya_da` | Hata durumunda yedeği döndürür. | O(1) | — | [`k_ya_da(r, 0)`](../../test/stdlib/test_sonuc.kem) · satır 49
`k_hata_ya_da` | Başarı durumunda yedek hatayı döndürür. | O(1) | — | [`k_hata_ya_da(r, "varsayilan")`](../../test/stdlib/test_sonuc.kem) · satır 59
`k_secimlik` | Başarıyı seçer. | O(1) | — | [`k_secimlik(r)`](../../test/stdlib/test_sonuc.kem) · satır 70
`k_hata_secimlik` | Hatayı seçer. | O(1) | — | [`k_hata_secimlik(r)`](../../tests/stdlib/ek/sonuc.kem) · satır 15
`k_harita_tam` | Sayıyı dönüştürür. | O(1) | Çağrılan işlev paniklerse | [`k_harita_tam(r, iki_kat_lokal)`](../../test/stdlib/test_sonuc.kem) · satır 93
`k_harita_hata_tam` | Hatayı dönüştürür. | O(1) | Çağrılan işlev paniklerse | [`k_harita_hata_tam(r, hata_buyuk_yap)`](../../test/stdlib/test_sonuc.kem) · satır 108
`k_bagla_tam` | Sayı işlemi zincirler. | O(1) | Çağrılan işlev paniklerse | [`k_bagla_tam(r, guvenli_bol_lokal)`](../../test/stdlib/test_sonuc.kem) · satır 126
`k_alternatif` | İlk başarılı sonucu seçer. | O(1) | — | [`k_alternatif(a, b)`](../../test/stdlib/test_sonuc.kem) · satır 146
`k_dene_tam` | Alternatif dener. | O(1) | Çağrılan işlev paniklerse | [`k_dene_tam(r, guvenli_bol_lokal)`](../../test/stdlib/test_sonuc.kem) · satır 160
`k_esit_mi` | İki sonucu karşılaştırır. | O(1) | — | [`k_esit_mi(a, b)`](../../test/stdlib/test_sonuc.kem) · satır 168

## [stdlib/tablo.kem](../../stdlib/tablo.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`tablo_olustur` | Sabit kapasiteli tablo kurar. | O(n) | Kapasite > 715827882 | [`tablo_olustur(3)`](../../tests/stdlib/ek/tablo.kem) · satır 2
`tablo_kapasite` | Tablonun kapasitesini verir. | O(1) | — | [`tablo_kapasite(tablo_olustur(4))`](../../test/stdlib/test_tablo.kem) · satır 11
`tablo_boyut` | Dolu yuvaları sayar. | O(n) | — | [`tablo_boyut(tablo_olustur(4))`](../../test/stdlib/test_tablo.kem) · satır 23
`tablo_bos_mu` | Boş mu? | O(n) | — | [`tablo_bos_mu(tablo_olustur(4))`](../../test/stdlib/test_tablo.kem) · satır 19
`tablo_bul` | Değeri arar. | O(n) | — | [`tablo_bul(t, 10)`](../../test/stdlib/test_tablo.kem) · satır 35
`tablo_var_mi` | Hedefin bulunup bulunmadığını sınar. | O(n) | — | [`tablo_var_mi(tablo_olustur(3), 0)`](../../tests/stdlib/ek/tablo.kem) · satır 2
`tablo_koy` | Ekler veya günceller. | O(n) | — | [`tablo_koy(t, 10, 100)`](../../test/stdlib/test_tablo.kem) · satır 29
`tablo_sil` | Mezartaşıyla siler. | O(n) | — | [`tablo_sil(t, 10)`](../../test/stdlib/test_tablo.kem) · satır 126

## [stdlib/temel/denetli.kem](../../stdlib/temel/denetli.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`panikle` | İletiyi yazar ve durur. | O(1) | Her çağrıda | [`panikle("PANIK: elle istendi")`](../../test/stdlib/test_denetli.kem) · satır 6
`tam32_sigdir` | tam32'ye çevirir. | O(1) | Sonuç hedef tipe sığmıyorsa | [`tam32_sigdir(2147483647, n)`](../../test/stdlib/test_denetli.kem) · satır 7
`denetli_topla` | Toplamı taşma denetimiyle hesaplar. | O(1) | Sonuç hedef tipe sığmıyorsa | [`denetli_topla(2147483600, 47, n)`](../../test/stdlib/test_denetli.kem) · satır 9
`denetli_carp` | Çarpımı taşma denetimiyle hesaplar. | O(1) | Sonuç hedef tipe sığmıyorsa | [`denetli_carp(kucuk, bir8, n)`](../../test/stdlib/test_denetli.kem) · satır 14
`genis_deger` | Yüksek ve alçak 32 biti birleştirir. | O(1) | — | [`genis_deger(0, 5)`](../../test/stdlib/test_denetli.kem) · satır 25

## [stdlib/temel/karsilastir.kem](../../stdlib/temel/karsilastir.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`esit_mi` | İki değerin eşitliğini sınar. | O(1) | — | [`esit_mi(nan, 1.0)`](../../tests/stdlib/ek/karsilastir.kem) · satır 7
`farkli_mi` | İki değerin farklı olup olmadığını sınar. | O(1) | — | [`farkli_mi(3, 4)`](../../tests/stdlib/ek/karsilastir.kem) · satır 2
`karsilastir` | Küçük, eşit ve büyük durumlarını ayırır. | O(1) | — | [`karsilastir(nan, 1.0)`](../../tests/stdlib/ek/karsilastir.kem) · satır 7
`en_kucuk_uc` | Üç değerin küçüğünü seçer. | O(1) | — | [`en_kucuk_uc(5, 2, 8)`](../../test/stdlib/test_karsilastir.kem) · satır 26
`en_buyuk_uc` | Üç değerin büyüğünü seçer. | O(1) | — | [`en_buyuk_uc(7, 9, 8)`](../../tests/stdlib/ek/karsilastir.kem) · satır 2
`karsilastir_ters` | Değerleri ters sırayla karşılaştırır. | O(1) | — | [`karsilastir_ters(3, 5)`](../../test/stdlib/test_karsilastir.kem) · satır 31
`sirali_mi` | Artan sırada mı? | O(n) | — | [`sirali_mi([nan])`](../../tests/stdlib/ek/karsilastir.kem) · satır 5
`ters_sirali_mi` | Azalan sırada mı? | O(n) | — | [`ters_sirali_mi([nan])`](../../tests/stdlib/ek/karsilastir.kem) · satır 5
`dizi_karsilastir` | Dizileri sözlük sırasıyla karşılaştırır. | O(n) | — | [`dizi_karsilastir([1, 2, 3], [1, 2, 4])`](../../test/stdlib/test_karsilastir.kem) · satır 67
`dizi_esit_mi` | Öğeleri tek tek eşitlik açısından karşılaştırır. | O(n) | — | [`dizi_esit_mi([1, 2, 3], [1, 2, 3])`](../../test/stdlib/test_karsilastir.kem) · satır 84
`en_kucuk_dizi` | En küçük öğeyi arar. | O(n) | — | [`en_kucuk_dizi([5, 2, 8, 1, 9])`](../../test/stdlib/test_karsilastir.kem) · satır 93
`en_buyuk_dizi` | En büyük öğeyi arar. | O(n) | — | [`en_buyuk_dizi([5, 2, 8, 1, 9])`](../../test/stdlib/test_karsilastir.kem) · satır 97

## [stdlib/temel/matematik.kem](../../stdlib/temel/matematik.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`mutlak` | Mutlak değeri hesaplar. | O(1) | Sonuç sığmıyorsa | [`mutlak(7)`](../../test/stdlib/test_matematik.kem) · satır 11
`en_kucuk` | İki değerin küçüğünü seçer. | O(1) | — | [`en_kucuk(3, 8)`](../../test/stdlib/test_matematik.kem) · satır 16
`en_buyuk` | İki değerin büyüğünü seçer. | O(1) | — | [`en_buyuk(3, 8)`](../../test/stdlib/test_matematik.kem) · satır 18
`kare` | Sayının karesini alır. | O(1) | — | [`kare(5)`](../../test/stdlib/test_matematik.kem) · satır 22
`kup` | Sayının küpünü alır. | O(1) | — | [`kup(3)`](../../test/stdlib/test_matematik.kem) · satır 23
`sinirla` | Aralığa kırpar. | O(1) | — | [`sinirla(0 - 5, 0, 10)`](../../test/stdlib/test_matematik.kem) · satır 26
`isaret` | Sayının işaretini belirler. | O(1) | — | [`isaret(42)`](../../test/stdlib/test_matematik.kem) · satır 31
`kuvvet` | Sayının tamsayı kuvvetini hesaplar. | O(n) | Eksi üs veya sığmayan sonuç | [`kuvvet(2, 10)`](../../test/stdlib/test_matematik.kem) · satır 36
`kok_tam` | Karekökün tam kısmını hesaplar. | O(log n) | — | [`kok_tam(144)`](../../test/stdlib/test_matematik.kem) · satır 46
`mod` | Bölümden kalanı bulur. | O(1) | Tamsayı böleni sıfırsa | [`mod(17, 5)`](../../test/stdlib/test_matematik.kem) · satır 51
`asal_mi` | Sayının asal olup olmadığını sınar. | O(√n) | — | [`asal_mi(2)`](../../test/stdlib/test_matematik.kem) · satır 55
`fibonacci` | İstenen Fibonacci sayısını hesaplar. | O(n) | n > 46 | [`fibonacci(0)`](../../test/stdlib/test_matematik.kem) · satır 63
`faktoriyel` | Faktöriyeli hesaplar. | O(n) | n > 12 | [`faktoriyel(0)`](../../test/stdlib/test_matematik.kem) · satır 68
`cift_mi` | Çift mi? | O(1) | — | [`cift_mi(4)`](../../test/stdlib/test_matematik.kem) · satır 73
`tek_mi` | Tek mi? | O(1) | — | [`tek_mi(5)`](../../test/stdlib/test_matematik.kem) · satır 75
`negatif_mi` | Negatif mi? | O(1) | — | [`negatif_mi(0 - 5)`](../../test/stdlib/test_matematik.kem) · satır 79
`pozitif_mi` | Pozitif mi? | O(1) | — | [`pozitif_mi(5)`](../../test/stdlib/test_matematik.kem) · satır 80
`sifir_mi` | Değerin sıfır olup olmadığını sınar. | O(1) | — | [`sifir_mi(0)`](../../test/stdlib/test_matematik.kem) · satır 81
`iki_kat` | İkiyle çarpar. | O(1) | — | [`iki_kat(21)`](../../test/stdlib/test_matematik.kem) · satır 84
`yarisi` | İkiye böler. | O(1) | — | [`yarisi(10)`](../../test/stdlib/test_matematik.kem) · satır 85
`ikili_obeb` | En büyük ortak böleni hesaplar. | O(1) | — | [`ikili_obeb(8, 12)`](../../tests/stdlib/ek/matematik.kem) · satır 2
`ikili_ekok` | En küçük ortak katı hesaplar. | O(1) | Sonuç sığmıyorsa | [`ikili_ekok(8, 12)`](../../tests/stdlib/ek/matematik.kem) · satır 2
`obeb_dizi` | Dizinin ortak bölenini hesaplar. | O(n) | — | [`obeb_dizi(d)`](../../test/stdlib/test_matematik.kem) · satır 110
`ekok_dizi` | Dizinin ortak katını hesaplar. | O(n) | Sonuç sığmıyorsa | [`ekok_dizi(d)`](../../test/stdlib/test_matematik.kem) · satır 126
`us_mod` | Üs alıp modüle indirger. | O(log n) | Üs negatifse veya modül sıfırsa | [`us_mod(2, 10, 1000)`](../../test/stdlib/test_matematik.kem) · satır 138
`kombinasyon` | Kombinasyon sayısını hesaplar. | O(n) | Sonuç sığmıyorsa | [`kombinasyon(10, 3)`](../../test/stdlib/test_matematik.kem) · satır 145
`permutasyon` | Permütasyon sayısını hesaplar. | O(n) | Sonuç sığmıyorsa | [`permutasyon(5, 2)`](../../test/stdlib/test_matematik.kem) · satır 150
`palindrom_mu` | Basamaklar simetrik mi? | O(1) | — | [`palindrom_mu(121)`](../../test/stdlib/test_matematik.kem) · satır 155

## [stdlib/temel/sayisal.kem](../../stdlib/temel/sayisal.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`ortalama` | İki sayının ortalamasını alır. | O(1) | — | [`ortalama(10, 20)`](../../test/stdlib/test_sayisal.kem) · satır 19
`us` | Sayının tamsayı kuvvetini hesaplar. | O(n) | Eksi üs veya sığmayan sonuç | [`us(0, 0)`](../../tests/stdlib/ek/sayisal.kem) · satır 2
`obe` | En büyük ortak böleni hesaplar. | O(1) | — | [`obe(48, 36)`](../../test/stdlib/test_sayisal.kem) · satır 23
`ekok` | En küçük ortak katı hesaplar. | O(1) | Sonuç sığmıyorsa | [`ekok(4, 6)`](../../test/stdlib/test_sayisal.kem) · satır 27
`dizi_toplam` | Öğeleri toplar. | O(n) | Sonuç sığmıyorsa | [`dizi_toplam(d)`](../../test/stdlib/test_sayisal.kem) · satır 33
`dizi_say` | Öğeleri sayar. | O(n) | — | [`dizi_say(d)`](../../test/stdlib/test_sayisal.kem) · satır 38
`dizi_ortalama` | Ortalamayı tamsayı olarak verir. | O(n) | — | [`dizi_ortalama(d)`](../../test/stdlib/test_sayisal.kem) · satır 43
`dizi_min` | En küçük değeri seçer. | O(n) | — | [`dizi_min(d)`](../../test/stdlib/test_sayisal.kem) · satır 54
`dizi_maks` | En büyük değeri seçer. | O(n) | — | [`dizi_maks(d)`](../../test/stdlib/test_sayisal.kem) · satır 59
`varyans` | Kitle varyansını hesaplar. | O(n) | Sonuç sığmıyorsa | [`varyans(d)`](../../test/stdlib/test_sayisal.kem) · satır 70
`karekok` | Karekökün tam kısmını hesaplar. | O(log n) | — | [`karekok(144)`](../../test/stdlib/test_sayisal.kem) · satır 79
`std_sapma` | Standart sapmayı hesaplar. | O(n) | — | [`std_sapma(d)`](../../test/stdlib/test_sayisal.kem) · satır 75
`medyan` | Ortancayı bulur. | O(n²) | — | [`medyan([3, 1, 2, 5, 4])`](../../test/stdlib/test_sayisal.kem) · satır 93
`en_sik` | En sık görülen değeri bulur. | O(n²) | — | [`en_sik([1, 2, 2, 3, 2, 1])`](../../test/stdlib/test_sayisal.kem) · satır 107
`dizi_aralik` | En küçük değeri en büyükten çıkarır. | O(n) | Sonuç sığmıyorsa | [`dizi_aralik(d)`](../../test/stdlib/test_sayisal.kem) · satır 88

## [stdlib/yigin.kem](../../stdlib/yigin.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`yigin_olustur_tam` | Boş bir tamsayı yığını kurar. | O(1) | — | [`yigin_olustur_tam()`](../../test/stdlib/test_yigin.kem) · satır 13
`yigin_olustur_metin` | Boş bir metin yığını kurar. | O(1) | — | [`yigin_olustur_metin()`](../../test/stdlib/test_yigin.kem) · satır 17
`yigin_boyut` | Öğeleri sayar. | O(1) | — | [`yigin_boyut(yigin_olustur_metin())`](../../test/stdlib/test_yigin.kem) · satır 17
`yigin_bos_mu` | Boş mu? | O(1) | — | [`yigin_bos_mu(yigin_olustur_tam())`](../../test/stdlib/test_yigin.kem) · satır 13
`yigin_tepe` | Son öğeyi arar. | O(1) | — | [`yigin_tepe(yigin_it(yigin_it(yigin_it(y, 10), 20), 30))`](../../test/stdlib/test_yigin.kem) · satır 28
`yigin_it` | Sona ekler. | O(1) | — | [`yigin_it(yigin_it(y, 10), 20)`](../../test/stdlib/test_yigin.kem) · satır 23
`yigin_cek` | Son öğeyi dışarıda bırakarak kopyalar. | O(n) | — | [`yigin_cek([10, 20, 30])`](../../test/stdlib/test_yigin.kem) · satır 56
`yigin_temizle` | Boş yığın verir. | O(1) | — | [`yigin_temizle([1, 2, 3])`](../../test/stdlib/test_yigin.kem) · satır 74

## [stdlib/zaman.kem](../../stdlib/zaman.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`artik_yil_mi` | Artık yıl mı? | O(1) | — | [`artik_yil_mi(2000)`](../../test/stdlib/test_zaman.kem) · satır 10
`yil_gun_sayisi` | Yıldaki günleri sayar. | O(1) | — | [`yil_gun_sayisi(2024)`](../../test/stdlib/test_zaman.kem) · satır 16
`ay_gun_sayisi` | Ayın gün sayısını verir. | O(1) | — | [`ay_gun_sayisi(2024, 2)`](../../test/stdlib/test_zaman.kem) · satır 20
`tarih_gecerli_mi` | Takvim tarihi mi? | O(1) | — | [`tarih_gecerli_mi(2024, 2, 29)`](../../test/stdlib/test_zaman.kem) · satır 27
`gun_numarasi` | 1970 başından bu yana geçen günleri sayar. | O(1) | Sonuç sığmıyorsa | [`gun_numarasi(1970, 1, 1)`](../../test/stdlib/test_zaman.kem) · satır 36
`gun_farki` | İkinci tarihten ilkini çıkarıp farkı gün olarak verir. | O(1) | Sonuç sığmıyorsa | [`gun_farki(2024, 1, 1, 2024, 12, 31)`](../../test/stdlib/test_zaman.kem) · satır 43
`haftanin_gunu` | Pazartesiden başlayarak günün indisini verir. | O(1) | — | [`haftanin_gunu(1970, 1, 1)`](../../test/stdlib/test_zaman.kem) · satır 56
`yilin_gunu` | Yılın başından itibaren gün sırasını bulur. | O(1) | Sonuç tam32’ye sığmazsa | [`yilin_gunu(2023, 1, 1)`](../../test/stdlib/test_zaman.kem) · satır 62

## Şablon modüllerini dene

Bu iki dosyayı aynı boş dizine **gruplu.kem** ve **paralel.kem** adlarıyla
kopyala. Giriş dosyasında her iki modülü de içe aktar. Depo kökünden derle.
Aşağıdaki örneklerde `a` dizisinin öğeleri 2, 1, 2, 3 ve tipi `Dizi<tam32>`.
Aynı tipteki `b` dizisine 1, 0, 0, 1 koy.
`t` değişkenini `grup_olustur(19)` ile oluştur. Sıralama dizinin kendisini
değiştirir. Her dizi çağrısından önce ilk değerleri geri koy.

Önce tabloya 7 anahtarıyla 9 ekle. Ekleme 1 döndürür, arama 9 bulur.
Silme başarılı olur. Ardından `grup_var` yanlış verir.
Benzersiz öğeler sırasıyla 2, 1, 3'tür. Birim matrisle çarpınca `a` değişmez.
İki sıralama da 1, 2, 2, 3 verir. Süzme 2, 2, 3, kesit ise 1, 2 verir.
Her sayının karesine 2 ekleyince 6, 3, 6, 11 elde edersin.
İndirgeme bunları toplar ve 26 verir.

[Görev örneği](../../tests/hiz185/ithal%2Ekem.in) modüllerin
birlikte nasıl kullanıldığını gösterir.

## [gruplu.kem.in](../../stdlib/gruplu%2Ekem.in)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`grup_olustur` | Sabit kapasiteli eşlem kurar. | O(n) | Kapasite 715827882’yi aşarsa | `grup_olustur(19)`
`grup_koy` | Anahtarın değerini ekler veya günceller. | O(n) | — | `grup_koy(t, 7, 9)`
`grup_bul` | Anahtarın değerini veya hiç döndürür. | O(n) | — | `grup_bul(t, 7)`
`grup_sil` | Anahtarı siler ve bulunup bulunmadığını bildirir. | O(n) | — | `grup_sil(t, 7)`
`grup_var` | Anahtarın bulunup bulunmadığını sınar. | O(n) | — | `grup_var(t, 7)`
`grup_benzersiz` | Her sayının yalnız ilk örneğini tutar. | O(n²) | İç tablonun kapasitesi sınırı aşarsa | `grup_benzersiz(a)`

## [paralel.kem.in](../../stdlib/paralel%2Ekem.in)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`mat_carp_paralel` | Satırları bölerek iki matrisi çarpar. | O(mnp + mp + np) | Uyumsuz boyut veya taşan öğe | `mat_carp_paralel(a, b, 2, 2, 2)`
`sirala_tam` | İşaretli tamsayıları yerinde artan sıraya dizer. | O(n) | — | `sirala_tam(a)`
`sirala_paralel` | Büyük dizinin parçalarını görevlerde sıralayıp birleştirir. | O(n) | — | `sirala_paralel(a)`
`suz_buyuk` | Eşiği aşan sayıları giriş sırasıyla seçer. | O(n) | — | `suz_buyuk(a, 1)`
`paralel_bol` | Başlangıcı içerip bitişi dışarıda tutan kesiti kopyalar. | O(n) | — | `paralel_bol(a, 1, 3)`
`paralel_esle` | Her sayıyı tur başına karesiyle sabitin toplamına dönüştürür. | O(n(k+1)) | — | `paralel_esle(a, 2, 1)`
`paralel_indirge` | Aynı dönüşümün sonuçlarını tam64 ile toplar. | O(n(k+1)) | — | `paralel_indirge(a, 2, 1)`
