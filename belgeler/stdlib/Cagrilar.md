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
`baglan` | TCP bağlantısı açar. | O(n) | — | [`baglan(y, "127.0.0.1", PORT90)`](../../tests/stdlib/ek/ag.kem#L31)
`gonder` | Baytları yollar. | O(n) | Kapatılmış tutamaç | [`gonder(b, "X")`](../../tests/stdlib/ek/ag.kem#L15)
`zaman_asimi_ayarla` | Okuma süresini ms olarak ayarlar. | O(1) | Kapatılmış tutamaç | [`zaman_asimi_ayarla(b, 5000)`](../../tests/stdlib/ek/ag.kem#L22)
`al` | Belirtilen bayt sınırına kadar veri alır. | O(n) | Kapatılmış tutamaç | [`al(b, 1)`](../../tests/stdlib/ek/ag.kem#L3)
`kapat` | Bağlantıyı kapatır. | O(1) | Kapatılmış tutamaç | [`kapat(a.b)`](../../tests/stdlib/ek/ag.kem#L7)

## [stdlib/arama.kem](../../stdlib/arama.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`dogrusal_ara` | Hedefe eşit ilk konumu arar. | O(n) | — | [`dogrusal_ara(d, 20)`](../../test/stdlib/test_arama.kem#L15)
`ilk_uygun` | Koşula uyan ilk konumu arar. | O(n) | Çağrılan işlev paniklerse | [`ilk_uygun(d, arama_cift_mi)`](../../test/stdlib/test_arama.kem#L116)
`son_uygun` | Koşula uyan son indisi arar. | O(n) | Çağrılan işlev paniklerse | [`son_uygun(d, arama_cift_mi)`](../../test/stdlib/test_arama.kem#L134)
`ikili_ara` | Sıralı dizide hedefi ikili aramayla bulur. | O(log n) | — | [`ikili_ara(d, 5)`](../../test/stdlib/test_arama.kem#L61)
`alt_sinir` | Hedeften küçük olmayan ilk öğenin indisini bulur. | O(log n) | — | [`alt_sinir(d, 20)`](../../test/stdlib/test_arama.kem#L153)
`ust_sinir` | Hedeften büyük ilk öğenin indisini bulur. | O(log n) | — | [`ust_sinir(d, 20)`](../../test/stdlib/test_arama.kem#L158)

## [stdlib/bariyer.kem](../../stdlib/bariyer.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`olustur` | Katılımcı sayısını kurar. | O(1) | — | [`olustur(1)`](../../test/stdlib/test_bariyer.kem#L22)
`bekle` | Tüm katılımcıları bekler. | O(1) | Yok edilmiş tutamaç | [`bekle(tek)`](../../test/stdlib/test_bariyer.kem#L23)
`yok_et` | Bariyeri bırakır. | O(1) | Yok edilmiş tutamaç | [`yok_et(tek)`](../../test/stdlib/test_bariyer.kem#L27)

## [stdlib/bit.kem](../../stdlib/bit.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`bit_ikinin_ussu` | İkinin belirtilen kuvvetini hesaplar. | O(1) | — | [`bit_ikinin_ussu(9)`](../../tests/stdlib/ek/bit.kem#L2)
`bit_al` | Seçili bit bir mi? | O(1) | — | [`bit_al(5, 0)`](../../test/stdlib/test_bit.kem#L9)
`bit_kur` | Biti bir yapar. | O(1) | — | [`bit_kur(4, 0)`](../../test/stdlib/test_bit.kem#L16)
`bit_temizle` | Biti sıfırlar. | O(1) | — | [`bit_temizle(5, 0)`](../../test/stdlib/test_bit.kem#L22)
`bit_cevir` | Biti tersler. | O(1) | — | [`bit_cevir(5, 0)`](../../test/stdlib/test_bit.kem#L27)
`bit_say` | Değeri bir olan bitleri sayar. | O(1) | — | [`bit_say(0)`](../../test/stdlib/test_bit.kem#L34)
`onde_sifir` | Soldaki sıfırları sayar. | O(1) | — | [`onde_sifir(0)`](../../test/stdlib/test_bit.kem#L41)
`guc_iki_mi` | İkinin kuvveti mi? | O(1) | — | [`guc_iki_mi(1)`](../../test/stdlib/test_bit.kem#L47)
`sola_dondur` | Sola döndürür. | O(1) | — | [`sola_dondur(1, 1, 8)`](../../test/stdlib/test_bit.kem#L55)
`saga_dondur` | Sağa döndürür. | O(1) | — | [`saga_dondur(2, 1, 8)`](../../test/stdlib/test_bit.kem#L63)

## [stdlib/dizi.kem](../../stdlib/dizi.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`uzunluk` | Öğeleri sayar. | O(1) | — | [`uzunluk(b)`](../../tests/stdlib/ek/dizi.kem#L10)
`bos_mu` | Öğesiz mi? | O(1) | — | [`bos_mu(d)`](../../test/stdlib/test_dizi.kem#L19)
`dolu_mu` | Öğe var mı? | O(1) | — | [`dolu_mu(d)`](../../test/stdlib/test_dizi.kem#L29)
`ilk` | İlk öğeyi arar. | O(1) | — | [`ilk(d)`](../../test/stdlib/test_dizi.kem#L35)
`son` | Son öğeyi arar. | O(1) | — | [`son(d)`](../../test/stdlib/test_dizi.kem#L55)
`al` | İndisle okur. | O(1) | — | [`al(d, 1)`](../../test/stdlib/test_dizi.kem#L65)
`icerir` | Hedefin bulunup bulunmadığını sınar. | O(n) | — | [`icerir(d, 20)`](../../test/stdlib/test_dizi.kem#L86)
`bul` | Hedefe eşit ilk öğeyi arar. | O(n) | — | [`bul(d, 30)`](../../test/stdlib/test_dizi.kem#L96)
`indeks_bul` | Hedefin ilk indisini arar. | O(n) | — | [`indeks_bul(d, 30)`](../../test/stdlib/test_dizi.kem#L106)
`ters_cevir` | Yerinde ters çevirir. | O(n) | — | [`ters_cevir(d)`](../../test/stdlib/test_dizi.kem#L117)
`sirala` | Yerinde küçükten büyüğe dizer. | O(n²) | — | [`sirala(d)`](../../test/stdlib/test_dizi.kem#L136)
`indirgeme_tam` | Soldan katlar. | O(n) | Çağrılan işlev paniklerse | [`indirgeme_tam(d, 0, op_topla)`](../../test/stdlib/test_dizi.kem#L156)
`toplam_tam` | Öğeleri toplar. | O(n) | Sonuç sığmıyorsa | [`toplam_tam(d)`](../../test/stdlib/test_dizi.kem#L172)
`carpim_tam` | İki değeri çarpar. | O(n) | Sonuç sığmıyorsa | [`carpim_tam(d)`](../../test/stdlib/test_dizi.kem#L177)
`min_tam` | En küçük değeri seçer. | O(n) | — | [`min_tam(d)`](../../test/stdlib/test_dizi.kem#L183)
`maks_tam` | En büyük değeri seçer. | O(n) | — | [`maks_tam(d)`](../../test/stdlib/test_dizi.kem#L193)
`say_tam` | Koşula uyan öğeleri sayar. | O(n) | Çağrılan işlev paniklerse | [`say_tam(d, cift_filtre)`](../../test/stdlib/test_dizi.kem#L207)
`tum_mu_tam` | Tümü uyuyor mu? | O(n) | Çağrılan işlev paniklerse | [`tum_mu_tam(d, pozitif_filtre)`](../../test/stdlib/test_dizi.kem#L212)
`bir_mu_tam` | Uyan var mı? | O(n) | Çağrılan işlev paniklerse | [`bir_mu_tam(d, cift_filtre)`](../../test/stdlib/test_dizi.kem#L222)
`harita_yerinde_tam` | Yerinde dönüştürür. | O(n) | Çağrılan işlev paniklerse | [`harita_yerinde_tam(d, iki_kat_lokal)`](../../test/stdlib/test_dizi.kem#L235)
`esit_mi` | İki dizinin aynı sırada aynı öğeleri içerdiğini sınar. | O(n) | — | [`esit_mi(a, b)`](../../test/stdlib/test_dizi.kem#L243)
`harita` | Her öğeyi dönüştürür. | O(n) | Çağrılan işlev paniklerse | [`harita(d, artir)`](../../tests/stdlib/ek/dizi.kem#L7)
`filtre` | Uyanları seçer. | O(n) | Çağrılan işlev paniklerse | [`filtre(a, tek)`](../../tests/stdlib/ek/dizi.kem#L8)
`indirgeme` | Soldan katlar. | O(n) | Çağrılan işlev paniklerse | [`indirgeme(b, 10, topla)`](../../tests/stdlib/ek/dizi.kem#L10)
`katla_sag` | Sağdan katlar. | O(n) | Çağrılan işlev paniklerse | [`katla_sag([1, 2, 3, 4], 0, op_topla)`](../../test/stdlib/test_dizi.kem#L392)
`kopyala` | Öğeleri yeni bir diziye yüzeysel olarak kopyalar. | O(n) | — | [`kopyala([10, 20, 12])`](../../test/stdlib/test_dizi.kem#L281)
`birlestir_iki` | Ardışık ekler. | O(n) | — | [`birlestir_iki([10, 20], [12])`](../../test/stdlib/test_dizi.kem#L290)
`benzersiz` | İlk oluşumları tutar. | O(n²) | — | [`benzersiz([1, 1, 2, 2, 3, 3])`](../../test/stdlib/test_dizi.kem#L304)
`dilimle` | Başlangıcı içerip bitişi dışarıda tutan kesiti alır. | O(n) | — | [`dilimle([10, 20, 30, 40], 1, 3)`](../../test/stdlib/test_dizi.kem#L318)
`al_ilk_n` | Önek alır. | O(n) | — | [`al_ilk_n([10, 20, 30], 2)`](../../test/stdlib/test_dizi.kem#L335)
`atla_n` | Önek atar. | O(n) | — | [`atla_n([10, 20, 30], 1)`](../../test/stdlib/test_dizi.kem#L343)
`tekrarla` | Art arda kopyalar. | O(n·k) | — | [`tekrarla([1, 2], 3)`](../../test/stdlib/test_dizi.kem#L352)
`aralik` | Birer artan sayı dizisi oluşturur. | O(n) | — | [`aralik(1, 5)`](../../test/stdlib/test_dizi.kem#L365)
`aralik_adim` | Verilen adımla sayı dizisi oluşturur. | O(n) | — | [`aralik_adim(0, 10, 2)`](../../test/stdlib/test_dizi.kem#L377)
`say` | Uyanları sayar. | O(n) | Çağrılan işlev paniklerse | [`say([1, 2, 3, 4, 5, 6], cift_filtre)`](../../test/stdlib/test_dizi.kem#L402)
`tum_mu` | Tümü uyuyor mu? | O(n) | Çağrılan işlev paniklerse | [`tum_mu([2, 4, 6], cift_filtre)`](../../test/stdlib/test_dizi.kem#L406)
`bir_mu` | Uyan var mı? | O(n) | Çağrılan işlev paniklerse | [`bir_mu([1, 3, 4], cift_filtre)`](../../test/stdlib/test_dizi.kem#L414)
`kesisim` | İki dizide de bulunan öğeleri seçer. | O(n²) | — | [`kesisim(a, b)`](../../test/stdlib/test_dizi.kem#L431)
`birlesim` | İki kümenin birleşimini alır. | O(n²) | — | [`birlesim(a, b)`](../../test/stdlib/test_dizi.kem#L453)
`fark` | Yalnız ilk dizide bulunan öğeleri seçer. | O(n²) | — | [`fark(a, b)`](../../test/stdlib/test_dizi.kem#L470)
`pozisyonlar` | Tüm eşit öğelerin indislerini toplar. | O(n) | — | [`pozisyonlar(d, 5)`](../../test/stdlib/test_dizi.kem#L486)
`son_n` | Sonek alır. | O(n) | — | [`son_n(d, 2)`](../../test/stdlib/test_dizi.kem#L500)
`say_esit` | Eşit öğeleri sayar. | O(n) | — | [`say_esit(d, 5)`](../../test/stdlib/test_dizi.kem#L514)
`tekrar_eden_mi` | Yinelenen var mı? | O(n²) | — | [`tekrar_eden_mi(d)`](../../test/stdlib/test_dizi.kem#L524)

## [stdlib/dosya.kem](../../stdlib/dosya.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`gecersiz_handle` | Geçersiz bir tutamaç üretir. | O(1) | — | [`gecersiz_handle()`](../../test/stdlib/test_dosya.kem#L16)
`handle_gecerli_mi` | Tutamaç geçerli mi diye bakar. | O(n) | — | [`handle_gecerli_mi(h)`](../../test/stdlib/test_dosya.kem#L17)
`mod_okuma` | Okuma kipinin adını verir. | O(1) | — | [`mod_okuma()`](../../test/stdlib/test_dosya.kem#L32)
`mod_yazma` | Yazma kipinin adını verir. | O(1) | — | [`mod_yazma()`](../../test/stdlib/test_dosya.kem#L33)
`mod_ekleme` | Ekleme kipinin adını verir. | O(1) | — | [`mod_ekleme()`](../../test/stdlib/test_dosya.kem#L34)
`ac` | Dosyayı açar. | O(n) | — | [`ac("dosya.txt", mod_okuma())`](../../test/stdlib/test_dosya.kem#L41)
`kapat` | Dosyayı kapatır. | O(n) | Kapatılmış tutamaç | [`kapat(d)`](../../test/stdlib/test_dosya.kem#L42)
`yaz` | Açık dosyaya metin yazar. | O(n) | Kapatılmış tutamaç | [`yaz(d, "bir")`](../../test/stdlib/test_dosya.kem#L516)
`satir_yaz` | Açık dosyaya satır yazar. | O(n) | Kapatılmış tutamaç | [`satir_yaz(d3, " çok")`](../../test/stdlib/test_dosya.kem#L520)
`bosalt` | Tamponu boşaltır. | O(n) | Kapatılmış tutamaç | [`bosalt(d4)`](../../test/stdlib/test_dosya.kem#L522)
`satir_oku` | Sıradaki satırı okur. | O(n) | Kapatılmış tutamaç | [`satir_oku(d)`](../../test/stdlib/test_dosya.kem#L539)
`oku_metin` | Tüm metni okur. | O(n) | — | [`oku_metin("data.txt")`](../../test/stdlib/test_dosya.kem#L77)
`oku_satirlar` | Satırlara ayırır. | O(n) | — | [`oku_satirlar("data.txt")`](../../test/stdlib/test_dosya.kem#L85)
`yaz_metin` | İçeriği değiştirir. | O(n) | — | [`yaz_metin("out.txt", "merhaba")`](../../test/stdlib/test_dosya.kem#L90)
`ekle` | Sona yazar. | O(n) | — | [`ekle("log.txt", "yeni satir")`](../../test/stdlib/test_dosya.kem#L98)
`ekle_satir` | Satır ekler. | O(n) | — | [`ekle_satir("log.txt", "yeni satir")`](../../test/stdlib/test_dosya.kem#L102)
`var_mi` | Dosya var mı? | O(n) | — | [`var_mi("")`](../../test/stdlib/test_dosya.kem#L107)
`sil` | Dosyayı kaldırır. | O(n) | — | [`sil("kopya.txt")`](../../test/stdlib/test_dosya.kem#L115)
`boyut` | Baytları sayar. | O(n) | — | [`boyut("a.txt")`](../../test/stdlib/test_dosya.kem#L123)
`yeniden_adlandir` | Dosyayı yeni yola taşır. | O(n) | — | [`yeniden_adlandir("eski.txt", "yeni.txt")`](../../test/stdlib/test_dosya.kem#L128)
`kopyala` | Dosya kopyalar. | O(n) | — | [`kopyala("kaynak.txt", "hedef.txt")`](../../test/stdlib/test_dosya.kem#L136)
`ikili_oku` | Ham baytları okur. | O(n) | — | [`ikili_oku(yol)`](../../test/stdlib/test_dosya.kem#L330)
`ikili_yaz` | Ham baytları yazar. | O(n) | — | [`ikili_yaz(yol, veri)`](../../test/stdlib/test_dosya.kem#L322)
`dizin_olustur` | Dizin açar. | O(n) | — | [`dizin_olustur(d)`](../../test/stdlib/test_dosya.kem#L397)
`dizin_sil` | Boş dizini siler. | O(n) | — | [`dizin_sil(dolu)`](../../test/stdlib/test_dosya.kem#L438)
`dizin_var_mi` | Dizin var mı? | O(n) | — | [`dizin_var_mi(d)`](../../test/stdlib/test_dosya.kem#L399)
`dizin_listele` | Girdileri listeler. | O(n) | — | [`dizin_listele(bos)`](../../test/stdlib/test_dosya.kem#L390)
`yol_birlestir` | Yol bileştirir. | O(n) | — | [`yol_birlestir(d, dizi_al(olusum, i))`](../../test/stdlib/test_dosya.kem#L416)
`uzanti` | Son uzantıyı alır. | O(n) | — | [`uzanti("a.txt")`](../../test/stdlib/test_dosya.kem#L468)

## [stdlib/eslem.kem](../../stdlib/eslem.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`eslem_boyut` | Öğeleri sayar. | O(1) | — | [`eslem_boyut(ks)`](../../test/stdlib/test_eslem.kem#L123)
`eslem_gecerli_mi` | Boylar eşit ve anahtarlar tekil mi? | O(n²) | — | [`eslem_gecerli_mi(ks, vs)`](../../test/stdlib/test_eslem.kem#L138)
`eslem_indeks` | Anahtarın konumunu arar. | O(n) | — | [`eslem_indeks(ks, 30)`](../../test/stdlib/test_eslem.kem#L12)
`eslem_var_mi` | Anahtar kayıtlı mı? | O(n) | — | [`eslem_var_mi(ks, 20)`](../../test/stdlib/test_eslem.kem#L30)
`eslem_bul` | Değeri arar. | O(n) | Erişilen değerin indisi sınır dışındaysa | [`eslem_bul(ks, vs, 20)`](../../test/stdlib/test_eslem.kem#L42)
`eslem_bul_ya_da` | Bulamazsa yedeği verir. | O(n) | Erişilen değerin indisi sınır dışındaysa | [`eslem_bul_ya_da(ks, vs, 2, 0 - 1)`](../../test/stdlib/test_eslem.kem#L72)
`eslem_koy` | Yerinde ekler veya günceller. | O(n) | Erişilen değerin indisi sınır dışındaysa | [`eslem_koy(ks, vs, 5, 50)`](../../test/stdlib/test_eslem.kem#L96)
`eslem_sil_anahtar` | Anahtarı çıkarır. | O(n) | — | [`eslem_sil_anahtar([1, 2, 3], 2)`](../../test/stdlib/test_eslem.kem#L163)
`eslem_sil_deger` | Karşılık gelen değeri çıkarır. | O(n) | Erişilen değerin indisi sınır dışındaysa | [`eslem_sil_deger(ks, vs, 2)`](../../test/stdlib/test_eslem.kem#L173)

## [stdlib/geometri.kem](../../stdlib/geometri.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`geo_capraz` | İki vektörün determinantını hesaplar. | O(1) | Sonuç sığmıyorsa | [`geo_capraz(0, 0, 1, 0, 0, 1)`](../../test/stdlib/test_geometri.kem#L10)
`geo_nokta_carpim` | İki vektörün skaler çarpımını hesaplar. | O(1) | Sonuç sığmıyorsa | [`geo_nokta_carpim(1, 2, 3, 4)`](../../test/stdlib/test_geometri.kem#L24)
`geo_yon` | Üç noktanın dönüş yönünü belirler. | O(1) | — | [`geo_yon(0, 0, 1, 0, 1, 1)`](../../test/stdlib/test_geometri.kem#L13)
`geo_manhattan` | Yatay ve düşey uzaklıkları toplar. | O(1) | Sonuç sığmıyorsa | [`geo_manhattan(1, 2, 4, 6)`](../../test/stdlib/test_geometri.kem#L32)
`geo_uzaklik_kare` | Öklid uzaklığının karesini hesaplar. | O(1) | Sonuç sığmıyorsa | [`geo_uzaklik_kare(0, 0, 3, 4)`](../../test/stdlib/test_geometri.kem#L38)
`geo_dikdortgen_icinde_mi` | Dikdörtgen içinde mi? | O(1) | — | [`geo_dikdortgen_icinde_mi(2, 3, 0, 0, 5, 5)`](../../test/stdlib/test_geometri.kem#L46)
`geo_parca_uzerinde_mi` | Doğru parçasında mı? | O(1) | — | [`geo_parca_uzerinde_mi(1, 1, 0, 0, 2, 2)`](../../test/stdlib/test_geometri.kem#L61)
`geo_parcalar_kesisir_mi` | Parçalar kesişiyor mu? | O(1) | — | [`geo_parcalar_kesisir_mi(0, 0, 2, 2, 0, 2, 2, 0)`](../../test/stdlib/test_geometri.kem#L77)
`geo_alan_iki_kat_isaretli` | İşaretli alanın iki katını hesaplar. | O(n) | Sonuç sığmıyorsa | [`geo_alan_iki_kat_isaretli(xs, ys)`](../../test/stdlib/test_geometri.kem#L110)
`geo_alan_iki_kat` | Alanın iki katını hesaplar. | O(n) | Sonuç sığmıyorsa | [`geo_alan_iki_kat(xs, ys)`](../../test/stdlib/test_geometri.kem#L100)

## [stdlib/istatistik.kem](../../stdlib/istatistik.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`ist_kok_tam` | Karekökü aşağı yuvarlar. | O(√n) | — | [`ist_kok_tam(144)`](../../test/stdlib/test_istatistik.kem#L188)
`ist_toplam` | Öğeleri toplar. | O(n) | Sonuç sığmıyorsa | [`ist_toplam(d)`](../../test/stdlib/test_istatistik.kem#L11)
`ist_ortalama` | Ortalamayı tamsayı olarak hesaplar. | O(n) | — | [`ist_ortalama(d)`](../../test/stdlib/test_istatistik.kem#L16)
`ist_medyan` | Sıralı dizinin ortasındaki değeri bulur. | O(n²) | — | [`ist_medyan(d)`](../../test/stdlib/test_istatistik.kem#L44)
`ist_en_sik` | En sık görülen değeri bulur. | O(n²) | — | [`ist_en_sik(d)`](../../test/stdlib/test_istatistik.kem#L162)
`ist_aralik` | En küçük değeri en büyükten çıkarır. | O(n) | — | [`ist_aralik(d)`](../../test/stdlib/test_istatistik.kem#L88)
`ist_varyans` | Kitle varyansını hesaplar. | O(n) | — | [`ist_varyans(d)`](../../test/stdlib/test_istatistik.kem#L116)
`ist_std_sapma` | Kitle standart sapmasını hesaplar. | O(n) | — | [`ist_std_sapma(d)`](../../test/stdlib/test_istatistik.kem#L125)

## [stdlib/json.kem](../../stdlib/json.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`tirnak` | Çift tırnak üretir. | O(1) | — | [`tirnak()`](../../test/stdlib/test_json.kem#L36)
`ters_bolu` | Ters eğik çizgi üretir. | O(1) | — | [`ters_bolu()`](../../test/stdlib/test_json.kem#L37)
`yaz` | JSON metni üretir. | O(n²) | Eksik alana indisle erişilirse | [`yaz(JsonDeger::Bos)`](../../test/stdlib/test_json.kem#L29)
`satir_sonu` | Satır sonu baytını verir. | O(1) | — | [`satir_sonu()`](../../tests/stdlib/ek/json.kem#L2)
`json_ayristir` | Tek JSON değeri okur. | O(n²) | — | [`json_ayristir(og)`](../../test/stdlib/test_json.kem#L125)
`json_alan` | Adı verilen alanı arar. | O(n) | — | [`json_alan(v, "ad")`](../../test/stdlib/test_json.kem#L129)
`json_indeks` | İstenen dizi öğesini arar. | O(1) | — | [`json_indeks(xs, 9)`](../../test/stdlib/test_json.kem#L147)
`json_sayi_al` | Tamsayıyı açar. | O(1) | — | [`json_sayi_al(e)`](../../test/stdlib/test_json.kem#L153)
`json_metin_al` | Metni açar. | O(1) | — | [`json_metin_al(a)`](../../test/stdlib/test_json.kem#L131)
`json_uzunluk` | Öğeleri sayar. | O(1) | Eksik alana indisle erişilirse | [`json_uzunluk(xs)`](../../test/stdlib/test_json.kem#L146)
`json_ondalik_al` | Ondalığı açar. | O(1) | — | [`json_ondalik_al(JsonDeger::Ondalik(1.25))`](../../tests/stdlib/ek/json.kem#L3)

## [stdlib/karma.kem](../../stdlib/karma.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`karma_normalize` | Modül aralığına indirger. | O(1) | — | [`karma_normalize(42)`](../../test/stdlib/test_karma.kem#L10)
`karma_modcarp` | Çarpımı modül içinde hesaplar. | O(1) | — | [`karma_modcarp(3, 5)`](../../test/stdlib/test_karma.kem#L21)
`karma_tam` | Tamsayının karmasını hesaplar. | O(1) | — | [`karma_tam(0)`](../../test/stdlib/test_karma.kem#L34)
`karma_dizi_tam` | Dizinin polinom karmasını hesaplar. | O(n) | — | [`karma_dizi_tam(d)`](../../test/stdlib/test_karma.kem#L50)
`karma_birlestir` | Karmaları birleştirir. | O(1) | — | [`karma_birlestir(0, 0)`](../../test/stdlib/test_karma.kem#L82)
`karma_kova` | Kova sayısı pozitif değilse sıfır, yoksa kova indisini verir. | O(1) | — | [`karma_kova(2228, 10)`](../../test/stdlib/test_karma.kem#L92)

## [stdlib/kesir.kem](../../stdlib/kesir.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`kesir_gecersiz` | Geçersiz kesir üretir. | O(1) | — | [`kesir_gecersiz()`](../../tests/stdlib/ek/kesir.kem#L2)
`kesir_olustur` | Sadeleştirir ve işareti paya taşır. | O(1) | — | [`kesir_olustur(2, 4)`](../../test/stdlib/test_kesir.kem#L13)
`kesir_pay` | Kesrin payını okur. | O(1) | Dizi boşsa | [`kesir_pay(kesir_olustur(2, 4))`](../../test/stdlib/test_kesir.kem#L13)
`kesir_payda` | Kesrin paydasını okur. | O(1) | İki öğeden azsa | [`kesir_payda(kesir_olustur(2, 4))`](../../test/stdlib/test_kesir.kem#L17)
`kesir_gecerli_mi` | Kesir geçerli mi? | O(1) | — | [`kesir_gecerli_mi(kesir_gecersiz())`](../../tests/stdlib/ek/kesir.kem#L2)
`kesir_topla` | Toplar. | O(1) | — | [`kesir_topla(kesir_olustur(1, 2), kesir_olustur(1, 3))`](../../test/stdlib/test_kesir.kem#L47)
`kesir_cikar` | Çıkarır. | O(1) | — | [`kesir_cikar(kesir_olustur(1, 2), kesir_olustur(1, 3))`](../../test/stdlib/test_kesir.kem#L59)
`kesir_carp` | Çarpar. | O(1) | — | [`kesir_carp(kesir_olustur(2, 3), kesir_olustur(3, 4))`](../../test/stdlib/test_kesir.kem#L71)
`kesir_bol` | Böler. | O(1) | — | [`kesir_bol(kesir_olustur(1, 2), kesir_olustur(1, 4))`](../../test/stdlib/test_kesir.kem#L77)
`kesir_neg` | İşareti çevirir. | O(1) | — | [`kesir_neg(kesir_olustur(1, 2))`](../../test/stdlib/test_kesir.kem#L88)
`kesir_ters` | Çarpma tersini alır. | O(1) | — | [`kesir_ters(kesir_olustur(2, 3))`](../../test/stdlib/test_kesir.kem#L97)
`kesir_esit_mi` | Değerler eşit mi? | O(1) | — | [`kesir_esit_mi(kesir_topla(kesir_olustur(1, 2), kesir_olustur(1, 3)), kesir_olustur(5, 6))`](../../test/stdlib/test_kesir.kem#L47)
`kesir_kucuk_mu` | İlki küçük mü? | O(1) | — | [`kesir_kucuk_mu(kesir_olustur(1, 3), kesir_olustur(1, 2))`](../../test/stdlib/test_kesir.kem#L125)
`kesir_tam_kisim` | Sıfıra doğru kırpar. | O(1) | — | [`kesir_tam_kisim(kesir_olustur(7, 2))`](../../test/stdlib/test_kesir.kem#L150)

## [stdlib/kilit.kem](../../stdlib/kilit.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`olustur` | Yeni bir kilit oluşturur. | O(1) | — | [`olustur()`](../../test/stdlib/test_kilit.kem#L23)
`kilitle` | İşlevi kilit altında çağırır. | O(1) | Yok edilmiş tutamaç | [`kilitle(k, sabit_kirkiki)`](../../test/stdlib/test_kilit.kem#L24)
`yok_et` | Kilidi yok eder. | O(1) | Yok edilmiş tutamaç | [`yok_et(k)`](../../test/stdlib/test_kilit.kem#L73)

## [stdlib/kripto/cekirdek/sifre_cekirdek.kem](../../stdlib/kripto/cekirdek/sifre_cekirdek.kem)

Ortak adlarda örnek, aynı işlemi sunan dış işlevin çağrısına gider.

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`_sifre_rotl_u32` | Bir sözcüğü 32 bit içinde döndürür. | O(1) | Kaydırma 1…31 dışında | [`_sifre_rotl_u32(sabitsüre_olustur(x), 16)`](../../test/stdlib/test_kripto.kem#L186)
`chacha20_qr` | Bir çeyrek tur uygular. | O(1) | Blok veya indis dizi dışına çıkarsa | [`chacha20_qr(s, 0, 1, 2, 3)`](../../test/stdlib/test_kripto.kem#L197)
`chacha20_cekirdek` | Blok turlarını yürütür. | O(1) | Blok veya indis dizi dışına çıkarsa | [`chacha20_cekirdek(state)`](../../test/stdlib/test_kripto.kem#L209)
`chacha20_blok` | Akışın bir bloğunu üretir. | O(1) | Blok veya indis dizi dışına çıkarsa | [`chacha20_blok(key, 0, nonce, ks)`](../../test/stdlib/test_kripto.kem#L228)
`chacha20_xor_blok` | Bloktaki sözcüklere bit düzeyinde özel veya uygular. | O(1) | Blok veya indis dizi dışına çıkarsa | [`chacha20_xor_blok(ks, metin, cikti, 4)`](../../test/stdlib/test_kripto.kem#L243)
`poly1305_r_clamp` | r değerine maske uygular. | O(1) | Blok veya indis dizi dışına çıkarsa | [`poly1305_r_clamp(r)`](../../test/stdlib/test_kripto.kem#L255)
`sifre_sifir32` | Sıfırlarla dolu sözcük dizisi kurar. | O(n) | Blok veya indis dizi dışına çıkarsa | [`sifre_sifir32(8)`](../../tests/stdlib/ek/kripto.kem#L26)
`sifre_le32` | Baytları küçük uçlu bir sözcükte toplar. | O(1) | Blok veya indis dizi dışına çıkarsa | [`sifre_le32(b, 0)`](../../tests/stdlib/ek/kripto.kem#L34)
`poly1305_blok_birikim` | Blok biriktirir. | O(1) | Blok veya indis dizi dışına çıkarsa | [`poly1305_blok_birikim(h, r, m)`](../../test/stdlib/test_kripto.kem#L263)
`poly1305_etiket` | İleti etiketini hesaplar. | O(n) | — | [`poly1305_etiket(k, bos)`](../../tests/stdlib/ek/kripto.kem#L28)
`poly1305_esitlik` | İki etiketi eşitlik açısından karşılaştırır. | O(1) | Blok veya indis dizi dışına çıkarsa | [`poly1305_esitlik(t, t)`](../../tests/stdlib/ek/kripto.kem#L36)
`chacha20_akis` | Bayt akışını uygular. | O(n) | — | [`chacha20_akis(k, n, 0, bos, bos)`](../../tests/stdlib/ek/kripto.kem#L30)
`aead_chacha20_poly1305_bayt_sifrele` | Baytları mühürler. | O(n) | — | [`aead_chacha20_poly1305_bayt_sifrele(k, n, bos, bos, bos, t)`](../../tests/stdlib/ek/kripto.kem#L31)
`aead_chacha20_poly1305_bayt_ac` | Etiketi denetleyip açar. | O(n) | — | [`aead_chacha20_poly1305_bayt_ac(k, n, bos, bos, t, bos)`](../../tests/stdlib/ek/kripto.kem#L38)
`sifre_sozcuk_sinir` | Sözcük sınırını denetler. | O(1) | Blok veya indis dizi dışına çıkarsa | [`sifre_sozcuk_sinir(t, 5)`](../../tests/stdlib/ek/kripto.kem#L37)
`sifre_baytlara` | Sözcükleri baytlara ayırır. | O(n) | Blok veya indis dizi dışına çıkarsa | [`sifre_baytlara(t, 4)`](../../tests/stdlib/ek/kripto.kem#L33)
`aead_chacha20_poly1305_sifrele` | Sözcükleri mühürler. | O(n) | — | [`aead_chacha20_poly1305_sifrele(key, nonce, aad, 2, pt, 2, ct, tag)`](../../test/stdlib/test_kripto.kem#L471)

## [stdlib/kripto/drbg_chacha20.kem](../../stdlib/kripto/drbg_chacha20.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`rastgele_aygit_ac` | Tohumdan üretici kurar. | O(n) | Çağrılan işlev paniklerse | [`rastgele_aygit_ac(prk, sha256_bayt, chacha20_blok)`](../../tests/stdlib/ek/kripto.kem#L20)
`rastgele_aygit_oku` | Bayt üretip durumu ilerletir. | O(n) | — | [`rastgele_aygit_oku(&değişken d, 0)`](../../tests/stdlib/ek/kripto.kem#L23)

## [stdlib/kripto/egri25519.kem](../../stdlib/kripto/egri25519.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`x25519` | Ortak değeri hesaplar. | O(n) | — | [`x25519(bos, bos)`](../../tests/stdlib/ek/kripto.kem#L12)
`ed25519_acik_anahtar` | Açık anahtarı üretir. | O(n) | Çağrılan işlev paniklerse | [`ed25519_acik_anahtar(sha512_ozet, bos)`](../../tests/stdlib/ek/kripto.kem#L13)
`ed25519_imzala` | İmzalar. | O(n) | Çağrılan işlev paniklerse | [`ed25519_imzala(sha512_ozet, bos, bos)`](../../tests/stdlib/ek/kripto.kem#L14)
`ed25519_dogrula` | İmzayı doğrular. | O(n) | Çağrılan işlev paniklerse | [`ed25519_dogrula(sha512_ozet, bos, bos, bos)`](../../tests/stdlib/ek/kripto.kem#L15)

## [stdlib/kripto/hkdf_sha256.kem](../../stdlib/kripto/hkdf_sha256.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`hkdf_sha256_cikar` | Ara anahtar üretir. | O(n) | Çağrılan işlev paniklerse | [`hkdf_sha256_cikar(hmac_sha256, bos, bos)`](../../tests/stdlib/ek/kripto.kem#L16)
`hkdf_sha256_genislet` | Çıktı anahtarı üretir. | O(n) | Çağrılan işlev paniklerse | [`hkdf_sha256_genislet(hmac_sha256, prk, bos, 8161)`](../../tests/stdlib/ek/kripto.kem#L17)

## [stdlib/kripto/karma.kem](../../stdlib/kripto/karma.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`sha256_bayt` | SHA-256 özetini hesaplar. | O(n) | Blok veya indis dizi dışına çıkarsa | [`sha256_bayt(m, 56)`](../../test/stdlib/test_kripto_kosum.kem#L177)
`hmac_sha256` | HMAC-SHA256 etiketini hesaplar. | O(n) | Blok veya indis dizi dışına çıkarsa | [`hmac_sha256(k1, 20, m1, 8)`](../../test/stdlib/test_kripto_kosum.kem#L186)

## [stdlib/kripto/sha384.kem](../../stdlib/kripto/sha384.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`sha384_ozet` | SHA-384 özetini hesaplar. | O(n) | — | [`sha384_ozet(bos)`](../../tests/stdlib/ek/kripto.kem#L19)

## [stdlib/kripto/sha512.kem](../../stdlib/kripto/sha512.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`sha512_ozet` | SHA-512 özetini hesaplar. | O(n) | — | [`sha512_ozet(bos)`](../../tests/stdlib/ek/kripto.kem#L35)
`hmac_sha512` | HMAC-SHA512 etiketini hesaplar. | O(n) | — | [`hmac_sha512(bos, bos)`](../../tests/stdlib/ek/kripto.kem#L19)

## [stdlib/kripto/sifre.kem](../../stdlib/kripto/sifre.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`chacha20_blok` | Akışın bir bloğunu üretir. | O(1) | Blok veya indis dizi dışına çıkarsa | [`chacha20_blok(key, 0, nonce, ks)`](../../test/stdlib/test_kripto.kem#L228)
`poly1305_r_clamp` | r değerine maske uygular. | O(1) | Blok veya indis dizi dışına çıkarsa | [`poly1305_r_clamp(r)`](../../test/stdlib/test_kripto.kem#L255)
`sifre_le32` | Baytları küçük uçlu bir sözcükte toplar. | O(1) | Blok veya indis dizi dışına çıkarsa | [`sifre_le32(b, 0)`](../../tests/stdlib/ek/kripto.kem#L34)
`poly1305_blok_birikim` | Blok biriktirir. | O(1) | Blok veya indis dizi dışına çıkarsa | [`poly1305_blok_birikim(h, r, m)`](../../test/stdlib/test_kripto.kem#L263)
`poly1305_etiket` | İleti etiketini hesaplar. | O(n) | — | [`poly1305_etiket(k, bos)`](../../tests/stdlib/ek/kripto.kem#L28)
`poly1305_esit` | İki etiketi eşitlik açısından karşılaştırır. | O(1) | Blok veya indis dizi dışına çıkarsa | [`poly1305_esit(t, k)`](../../tests/stdlib/ek/kripto.kem#L29)
`chacha20_akis` | Bayt akışını uygular. | O(n) | — | [`chacha20_akis(k, n, 0, bos, bos)`](../../tests/stdlib/ek/kripto.kem#L30)
`aead_chacha20_poly1305_bayt_sifrele` | Baytları mühürler. | O(n) | — | [`aead_chacha20_poly1305_bayt_sifrele(k, n, bos, bos, bos, t)`](../../tests/stdlib/ek/kripto.kem#L31)
`aead_chacha20_poly1305_bayt_dogrula` | Etiketi denetleyip açar. | O(n) | — | [`aead_chacha20_poly1305_bayt_dogrula(k, n, bos, bos, t, bos)`](../../tests/stdlib/ek/kripto.kem#L32)
`aead_chacha20_poly1305_sifrele` | Sözcükleri mühürler. | O(n) | — | [`aead_chacha20_poly1305_sifrele(key, nonce, aad, 2, pt, 2, ct, tag)`](../../test/stdlib/test_kripto.kem#L471)
`aead_chacha20_poly1305_dogrula` | Sözcükleri doğrulayıp açar. | O(n) | — | [`aead_chacha20_poly1305_dogrula(key, nonce, aad, 1, ct, 1, tag, pt)`](../../test/stdlib/test_kripto.kem#L282)

## [stdlib/kuyruk.kem](../../stdlib/kuyruk.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`kuyruk_olustur_tam` | Boş bir tamsayı kuyruğu kurar. | O(1) | — | [`kuyruk_olustur_tam()`](../../test/stdlib/test_kuyruk.kem#L13)
`kuyruk_olustur_metin` | Boş bir metin kuyruğu kurar. | O(1) | — | [`kuyruk_olustur_metin()`](../../test/stdlib/test_kuyruk.kem#L17)
`kuyruk_boyut` | Öğeleri sayar. | O(1) | — | [`kuyruk_boyut(kuyruk_olustur_metin())`](../../test/stdlib/test_kuyruk.kem#L17)
`kuyruk_bos_mu` | Kuyruk boş mu? | O(1) | — | [`kuyruk_bos_mu(kuyruk_olustur_tam())`](../../test/stdlib/test_kuyruk.kem#L13)
`kuyruk_on` | İlk öğeyi arar. | O(1) | — | [`kuyruk_on(kuyruk_ekle(kuyruk_ekle(k, 10), 20))`](../../test/stdlib/test_kuyruk.kem#L28)
`kuyruk_ekle` | Sona ekler. | O(1) | — | [`kuyruk_ekle(kuyruk_ekle(k, 10), 20)`](../../test/stdlib/test_kuyruk.kem#L23)
`kuyruk_cikar` | İlk öğeyi dışarıda bırakarak kopyalar. | O(n) | — | [`kuyruk_cikar([10, 20, 30])`](../../test/stdlib/test_kuyruk.kem#L56)

## [stdlib/matris.kem](../../stdlib/matris.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`mat_eleman_sayisi` | Öğeleri sayar. | O(1) | — | [`mat_eleman_sayisi(mat_olustur(2, 3, 7))`](../../test/stdlib/test_matris.kem#L52)
`mat_gecerli_mi` | Boyutların öğe sayısına uyup uymadığını sınar. | O(1) | — | [`mat_gecerli_mi(m, 2, 3)`](../../test/stdlib/test_matris.kem#L15)
`mat_al` | Hücre okur. | O(1) | Sütun dizinin boyunu bölmüyorsa ya da konum dışarıdaysa | [`mat_al(m, 3, 1, 2)`](../../test/stdlib/test_matris.kem#L31)
`mat_yaz` | Hücre yazar. | O(1) | Sütun dizinin boyunu bölmüyorsa ya da konum dışarıdaysa | [`mat_yaz(m, 2, 1, 0, 42)`](../../test/stdlib/test_matris.kem#L41)
`mat_olustur` | Matris kurar. | O(n) | Eksi ya da sığmayan boyut | [`mat_olustur(2, 3, 7)`](../../test/stdlib/test_matris.kem#L52)
`mat_birim` | Birim matris oluşturur. | O(n²) | Eksi ya da sığmayan boyut | [`mat_birim(3)`](../../test/stdlib/test_matris.kem#L60)
`mat_topla` | Elemanları toplar. | O(n) | Boylar farklıysa ya da eleman sığmıyorsa | [`mat_topla(a, b)`](../../test/stdlib/test_matris.kem#L75)
`mat_skaler_carp` | Skalerle çarpar. | O(n) | Eleman sığmıyorsa | [`mat_skaler_carp(m, 2)`](../../test/stdlib/test_matris.kem#L87)
`mat_carp` | İki matrisi çarpar. | O(m·n·p) | Boyutlar dizilere uymuyorsa ya da eleman sığmıyorsa | [`mat_carp(a, b, 2, 2, 2)`](../../test/stdlib/test_matris.kem#L94)
`mat_transpoze` | Satır ve sütunları değiştirir. | O(n) | Boyutlar diziye uymuyorsa | [`mat_transpoze(a, 2, 3)`](../../test/stdlib/test_matris.kem#L123)
`mat_iz` | Köşegendeki sayıları toplar. | O(n) | Dizi n x n değilse ya da sonuç sığmıyorsa | [`mat_iz(mat_birim(3), 3)`](../../test/stdlib/test_matris.kem#L68)

## [stdlib/metin.kem](../../stdlib/metin.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`esit_mi` | Metinlerin içeriklerini eşitlik açısından sınar. | O(n) | — | [`esit_mi("merhaba", "merhaba")`](../../test/stdlib/test_metin.kem#L9)
`farkli_mi` | Metinlerin içeriklerinin farklı olup olmadığını sınar. | O(n) | — | [`farkli_mi("a", "b")`](../../test/stdlib/test_metin.kem#L17)
`bos_mu` | Boş mu? | O(1) | — | [`bos_mu("")`](../../test/stdlib/test_metin.kem#L26)
`dolu_mu` | Dolu mu? | O(1) | — | [`dolu_mu("x")`](../../test/stdlib/test_metin.kem#L34)
`sarmala` | Seçimlik metne sarar. | O(1) | — | [`sarmala("dolu")`](../../test/stdlib/test_metin.kem#L43)
`uzunluk` | Uzunluğu bayt cinsinden verir. | O(n) | — | [`uzunluk("merhaba")`](../../test/stdlib/test_metin.kem#L62)
`birlestir` | Uç uca ekler. | O(n) | — | [`birlestir("merhaba", " dünya")`](../../test/stdlib/test_metin.kem#L71)
`birlestir_uc` | Üç parçayı ekler. | O(n) | — | [`birlestir_uc("a", "b", "c")`](../../test/stdlib/test_metin.kem#L85)
`kes` | İstenen bayt kesitini alır. | O(n) | — | [`kes("merhaba", 0, 4)`](../../test/stdlib/test_metin.kem#L90)
`bol` | Karakterden böler. | O(n²) | — | [`bol("ç,,a,", ',')`](../../tests/stdlib/ek/metin.kem#L7)
`kucukharf` | Küçük harfe çevirir. | O(n) | — | [`kucukharf("ÇĞIİÖŞÜ")`](../../tests/stdlib/ek/metin.kem#L4)
`buyukharf` | Büyük harfe çevirir. | O(n) | — | [`buyukharf("çğıiöşü")`](../../tests/stdlib/ek/metin.kem#L3)
`icerir` | Altdizgi içeriyor mu? | O(n·m) | — | [`icerir("merhaba", "merhaba")`](../../test/stdlib/test_metin.kem#L136)
`baslar_ile` | Önek sınar. | O(n) | — | [`baslar_ile("merhaba", "merhaba")`](../../test/stdlib/test_metin.kem#L145)
`biter_ile` | Sonek sınar. | O(n) | — | [`biter_ile("merhaba", "merhaba")`](../../test/stdlib/test_metin.kem#L153)
`kirp` | Kenar boşluklarını siler. | O(n) | — | [`kirp(" merhaba ")`](../../test/stdlib/test_metin.kem#L162)
`yer_degistir` | Eşleşmeleri değiştirir. | O(n·m) | — | [`yer_degistir("merhaba dünya", "dünya", "evren")`](../../test/stdlib/test_metin.kem#L178)
`tekrarla` | Art arda yazar. | O(n·k) | — | [`tekrarla("ş", 5)`](../../tests/stdlib/ek/metin.kem#L8)
`cp_bayt_sayisi` | Baş bayttan kodun kaç bayt tutacağını bulur. | O(1) | — | [`cp_bayt_sayisi(65)`](../../test/stdlib/test_metin.kem#L237)
`karakter_sayisi` | Kod noktalarını sayar. | O(n²) | — | [`karakter_sayisi("merhaba")`](../../test/stdlib/test_metin.kem#L186)
`yansit` | Karakterleri ters dizer. | O(n²) | — | [`yansit("merhaba")`](../../test/stdlib/test_metin.kem#L174)
`bol_metin` | Ayraçtan böler. | O(n²) | — | [`bol_metin("a,b,c", ",")`](../../test/stdlib/test_metin.kem#L246)
`birlestir_liste` | Ayraçla birleştirir. | O(n²) | — | [`birlestir_liste(bol("ç,,a,", ','), "\|")`](../../tests/stdlib/ek/metin.kem#L7)
`indeks` | İlk eşleşmenin bayt indisini arar. | O(n²) | — | [`indeks("merhaba", "hab")`](../../test/stdlib/test_metin.kem#L272)
`say` | Oluşumları sayar. | O(n²) | — | [`say("aXbXcX", "X")`](../../test/stdlib/test_metin.kem#L297)
`on_ek_kaldir` | Öneki çıkarır. | O(n) | — | [`on_ek_kaldir("merhaba", "mer")`](../../test/stdlib/test_metin.kem#L310)
`son_ek_kaldir` | Soneki çıkarır. | O(n) | — | [`son_ek_kaldir("merhaba", "aba")`](../../test/stdlib/test_metin.kem#L318)
`doldur_sol` | Soldan tamamlar. | O(n²) | — | [`doldur_sol("42", 5, "0")`](../../test/stdlib/test_metin.kem#L327)
`doldur_sag` | Sağdan tamamlar. | O(n²) | — | [`doldur_sag("ab", 5, ".")`](../../test/stdlib/test_metin.kem#L335)
`basharf_buyut` | İlk harfi büyütür. | O(n) | — | [`basharf_buyut("merhaba")`](../../test/stdlib/test_metin.kem#L340)
`bul_tum` | Konumları toplar. | O(n²) | — | [`bul_tum("aXbXcX", "X")`](../../test/stdlib/test_metin.kem#L367)
`degistir_ilk` | İlk oluşumu değiştirir. | O(n²) | — | [`degistir_ilk("aXbXc", "X", "-")`](../../test/stdlib/test_metin.kem#L385)
`kes_arasi` | İki sınırın arasını alır. | O(n²) | — | [`kes_arasi("[ad]Ali[/ad]", "[ad]", "[/ad]")`](../../test/stdlib/test_metin.kem#L396)
`sadece_rakam_mi` | Yalnız rakam mı? | O(n²) | — | [`sadece_rakam_mi("12345")`](../../test/stdlib/test_metin.kem#L418)
`sadece_harf_mi` | Yalnız harf mi? | O(n²) | — | [`sadece_harf_mi("merhaba")`](../../test/stdlib/test_metin.kem#L423)
`son_indeks` | Son eşleşmenin bayt indisini bulur. | O(n²) | — | [`son_indeks("abcabc", "bc")`](../../test/stdlib/test_metin.kem#L466)
`kirp_sol` | Sol boşluğu atar. | O(n²) | — | [`kirp_sol(s)`](../../test/stdlib/test_metin.kem#L491)
`kirp_sag` | Sağ boşluğu atar. | O(n²) | — | [`kirp_sag(s)`](../../test/stdlib/test_metin.kem#L496)
`sozluk_karsilastir` | Bayt sırasıyla karşılaştırır. | O(n²) | — | [`sozluk_karsilastir("abc", "abd")`](../../test/stdlib/test_metin.kem#L500)
`kod_noktalari` | Kod noktalarını açar. | O(n²) | — | [`kod_noktalari("aç€😀")`](../../test/stdlib/test_metin.kem#L509)

## [stdlib/obek.kem](../../stdlib/obek.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`obek_boyut` | Öğeleri sayar. | O(1) | — | [`obek_boyut(obek_ekle(obek_ekle(o, 10), 20))`](../../test/stdlib/test_obek.kem#L62)
`obek_bos_mu` | Boş mu? | O(1) | — | [`obek_bos_mu(o)`](../../test/stdlib/test_obek.kem#L113)
`obek_gecerli_mi` | Ebeveyn sırası geçerli mi? | O(n) | — | [`obek_gecerli_mi(obek_kur([5, 3, 8, 1, 9, 2]))`](../../test/stdlib/test_obek.kem#L13)
`obek_tepe` | En küçük değeri seçer. | O(1) | — | [`obek_tepe(obek_kur([5, 3, 8, 1, 9, 2]))`](../../test/stdlib/test_obek.kem#L17)
`obek_ekle` | Ekleyip yukarı eler. | O(log n) | — | [`obek_ekle(obek_ekle(obek_ekle(o, 5), 2), 8)`](../../test/stdlib/test_obek.kem#L48)
`obek_kur` | Alttan öbek kurar. | O(n) | — | [`obek_kur([5, 3, 8, 1, 9, 2])`](../../test/stdlib/test_obek.kem#L13)
`obek_cek` | Kökü çıkarıp aşağı eler. | O(n) | — | [`obek_cek(obek_kur([5, 3, 8, 1]))`](../../test/stdlib/test_obek.kem#L77)

## [stdlib/opsiyonel.kem](../../stdlib/opsiyonel.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`var_mi` | Değer var mı? | O(1) | — | [`var_mi(filtre(a, tek))`](../../tests/stdlib/ek/opsiyonel.kem#L12)
`yok_mu` | Değer yok mu? | O(1) | — | [`yok_mu(o)`](../../test/stdlib/test_opsiyonel.kem#L19)
`bos_mu` | Boş mu? | O(1) | — | [`bos_mu(o)`](../../test/stdlib/test_opsiyonel.kem#L29)
`ya_da_varsayilan` | Yedeğe düşer. | O(1) | — | [`ya_da_varsayilan(o, 0)`](../../test/stdlib/test_opsiyonel.kem#L35)
`ilk_var` | İlk dolu seçeneği döndürür. | O(1) | — | [`ilk_var(a, b)`](../../test/stdlib/test_opsiyonel.kem#L52)
`her_iki_var` | İkisi dolu mu? | O(1) | — | [`her_iki_var(a, b)`](../../test/stdlib/test_opsiyonel.kem#L66)
`esit_mi` | Etiketleri ve varsa içerikleri karşılaştırır. | O(1) | — | [`esit_mi(a, b)`](../../test/stdlib/test_opsiyonel.kem#L74)
`sarmala` | Değeri seçimliğe sarar. | O(1) | — | [`sarmala(42)`](../../test/stdlib/test_opsiyonel.kem#L91)
`bos_olustur` | Boş seçimlik kurar. | O(1) | — | [`bos_olustur(1)`](../../tests/stdlib/ek/opsiyonel.kem#L11)
`harita` | Varsa dönüştürür. | O(1) | Çağrılan işlev paniklerse | [`harita(a, artir)`](../../tests/stdlib/ek/opsiyonel.kem#L8)
`filtre` | Koşulla süzer. | O(1) | Çağrılan işlev paniklerse | [`filtre(b, tek)`](../../tests/stdlib/ek/opsiyonel.kem#L9)
`bagla` | Seçimlik işlemi zincirler. | O(1) | Çağrılan işlev paniklerse | [`bagla(filtre(b, tek), iki)`](../../tests/stdlib/ek/opsiyonel.kem#L9)
`ya_da_cagir` | Boşsa üretir. | O(1) | Çağrılan işlev paniklerse | [`ya_da_cagir(c, yedek)`](../../tests/stdlib/ek/opsiyonel.kem#L10)
`harita_ya_da` | Dönüştürür veya yedeği verir. | O(1) | Çağrılan işlev paniklerse | [`harita_ya_da(o, 0, iki_kat_opt)`](../../test/stdlib/test_opsiyonel.kem#L178)
`say` | Öğeleri sayar. | O(1) | — | [`say(o)`](../../test/stdlib/test_opsiyonel.kem#L188)
`harita_tam` | Sayıyı dönüştürür. | O(1) | Çağrılan işlev paniklerse | [`harita_tam(o, iki_kat_lokal)`](../../test/stdlib/test_opsiyonel.kem#L100)
`filtre_tam` | Sayıyı süzer. | O(1) | Çağrılan işlev paniklerse | [`filtre_tam(o, pozitif_filtre)`](../../test/stdlib/test_opsiyonel.kem#L115)
`bagla_tam` | Sayı işlemi zincirler. | O(1) | Çağrılan işlev paniklerse | [`bagla_tam(o, guvenli_ters)`](../../test/stdlib/test_opsiyonel.kem#L133)
`ya_da_cagir_tam` | Boşsa sayı üretir. | O(1) | Çağrılan işlev paniklerse | [`ya_da_cagir_tam(o, varsayilan_uretici)`](../../test/stdlib/test_opsiyonel.kem#L148)
`harita_metin` | Metni dönüştürür. | O(1) | Çağrılan işlev paniklerse | [`harita_metin(o, kimlik_metin)`](../../test/stdlib/test_opsiyonel.kem#L161)
`filtre_metin` | Metni süzer. | O(1) | Çağrılan işlev paniklerse | [`filtre_metin(o, bos_degil)`](../../test/stdlib/test_opsiyonel.kem#L169)

## [stdlib/rastgele.kem](../../stdlib/rastgele.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`rastgele_tohumla` | Durumu aralığa taşır. | O(1) | — | [`rastgele_tohumla(0)`](../../test/stdlib/test_rastgele.kem#L34)
`rastgele_sonraki` | MINSTD üreticisini bir adım ilerletir. | O(1) | — | [`rastgele_sonraki(1)`](../../test/stdlib/test_rastgele.kem#L42)
`rastgele_aralikta` | Aralığa indirger. | O(1) | — | [`rastgele_aralikta(16807, 0, 10)`](../../test/stdlib/test_rastgele.kem#L54)
`rastgele_dizi` | Sayı dizisi üretir. | O(n) | — | [`rastgele_dizi(5, 0)`](../../test/stdlib/test_rastgele.kem#L68)
`rastgele_karistir` | Öğeleri Fisher–Yates yöntemiyle karıştırır. | O(n) | — | [`rastgele_karistir(d, 42)`](../../test/stdlib/test_rastgele.kem#L91)

## [stdlib/regex.kem](../../stdlib/regex.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`derle` | Deseni derler. | O(n·m) | — | [`derle(desen)`](../../tests/stdlib/ek/regex.kem#L18)
`ara` | İlk eşleşmeyi arar. | O(n·m) | — | [`ara(&değişken r, "baa")`](../../tests/stdlib/ek/regex.kem#L3)
`grup_sayisi` | Yakalama gruplarını sayar. | O(1) | — | [`grup_sayisi(&değişken r)`](../../tests/stdlib/ek/regex.kem#L2)
`ara_gruplar` | Yakalanan grupların aralıklarını verir. | O(n·m) | — | [`ara_gruplar(&değişken r, girdi)`](../../test/stdlib/test_regex.kem#L62)
`grup_metin` | Yakalanan metni döndürür. | O(n·m) | — | [`grup_metin(girdi, y, k)`](../../test/stdlib/test_regex.kem#L65)
`tam_eslesir` | Tüm metin uyuyor mu? | O(n·m) | — | [`tam_eslesir(&değişken r, girdi)`](../../test/stdlib/test_regex.kem#L44)
`eslesir` | Eşleşme var mı? | O(n·m) | — | [`eslesir(&değişken r, girdi)`](../../test/stdlib/test_regex.kem#L19)
`tum_bul` | Çakışmayan eşleşmeleri toplar. | O(n²·m) | — | [`tum_bul(&değişken r, bayt_metni(b))`](../../tests/stdlib/ek/regex.kem#L20)
`degistir` | Eşleşmeleri değiştirir. | O(n²·m) | — | [`degistir(&değişken r, "a12b345c", "#")`](../../test/stdlib/test_regex.kem#L151)

## [stdlib/semafor.kem](../../stdlib/semafor.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`olustur` | İzin sayısını kurar. | O(1) | — | [`olustur(1)`](../../test/stdlib/test_semafor.kem#L22)
`semaforda` | İzin alır, çalıştırır ve iade eder. | O(1) | Yok edilmiş tutamaç | [`semaforda(s, sabit_kirkiki)`](../../test/stdlib/test_semafor.kem#L23)
`yok_et` | Semaforu siler. | O(1) | Yok edilmiş tutamaç | [`yok_et(s)`](../../test/stdlib/test_semafor.kem#L65)

## [stdlib/sirali.kem](../../stdlib/sirali.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`sirali_boyut` | Öğeleri sayar. | O(1) | — | [`sirali_boyut(sirali_ekle([10, 30], 20))`](../../test/stdlib/test_sirali.kem#L41)
`sirali_dogrula` | Öğelerin sıralı olup olmadığını sınar. | O(n) | — | [`sirali_dogrula(sirali_ekle([10, 30], 20))`](../../test/stdlib/test_sirali.kem#L45)
`sirali_konum` | Öğenin sıralamayı bozmadan ekleneceği indisi bulur. | O(log n) | — | [`sirali_konum(d, 20)`](../../test/stdlib/test_sirali.kem#L16)
`sirali_ekle` | Öğeyi sıralamayı koruyarak ekler. | O(n) | — | [`sirali_ekle([10, 30], 20)`](../../test/stdlib/test_sirali.kem#L41)
`birlestir_sirali` | Sıralı dizileri eşit öğelerin sırasını koruyarak birleştirir. | O(n) | — | [`birlestir_sirali([1, 3, 5], [2, 4])`](../../test/stdlib/test_sirali.kem#L71)
`hizli_sirala` | Diziyi hızlı sıralama yöntemiyle yerinde sıralar. | O(n²) | — | [`hizli_sirala(d)`](../../test/stdlib/test_sirali.kem#L100)

## [stdlib/sonuc.kem](../../stdlib/sonuc.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`tamam_yap` | Başarılı bir sonuç oluşturur. | O(1) | — | [`tamam_yap(42)`](../../test/stdlib/test_sonuc.kem#L9)
`hata_yap` | Hata sonucu oluşturur. | O(1) | — | [`hata_yap("baz hata")`](../../test/stdlib/test_sonuc.kem#L13)
`basarili_mi` | Başarılı mı? | O(1) | — | [`basarili_mi(c)`](../../tests/stdlib/ek/sonuc.kem#L8)
`basarisiz_mi` | Hatalı mı? | O(1) | — | [`basarisiz_mi(r)`](../../test/stdlib/test_sonuc.kem#L242)
`ya_da` | Hata durumunda yedeği döndürür. | O(1) | — | [`ya_da(c, 0)`](../../tests/stdlib/ek/sonuc.kem#L8)
`harita` | Başarıyı dönüştürür. | O(1) | Çağrılan işlev paniklerse | [`harita(a, artir)`](../../tests/stdlib/ek/sonuc.kem#L6)
`harita_hata` | Hatayı dönüştürür. | O(1) | Çağrılan işlev paniklerse | [`harita_hata(d, artir)`](../../tests/stdlib/ek/sonuc.kem#L10)
`bagla` | Sonuç işlemi zincirler. | O(1) | Çağrılan işlev paniklerse | [`bagla(b, iki)`](../../tests/stdlib/ek/sonuc.kem#L7)
`sonuc_to_opsiyonel` | Başarıyı seçer. | O(1) | — | [`sonuc_to_opsiyonel(r)`](../../test/stdlib/test_sonuc.kem#L195)
`sonuc_hata_opsiyonel` | Hatayı seçer. | O(1) | — | [`sonuc_hata_opsiyonel(r)`](../../test/stdlib/test_sonuc.kem#L213)
`opsiyonel_to_sonuc` | Boşsa hata kurar. | O(1) | — | [`opsiyonel_to_sonuc(o, 0 - 1)`](../../test/stdlib/test_sonuc.kem#L233)
`k_tamam` | Başarılı bir sonuç oluşturur. | O(1) | — | [`k_tamam(42)`](../../test/stdlib/test_sonuc.kem#L18)
`k_hata` | Hata sonucu oluşturur. | O(1) | — | [`k_hata(8)`](../../tests/stdlib/ek/sonuc.kem#L14)
`k_basarili_mi` | Başarılı mı? | O(1) | — | [`k_basarili_mi(r)`](../../test/stdlib/test_sonuc.kem#L28)
`k_basarisiz_mi` | Hatalı mı? | O(1) | — | [`k_basarisiz_mi(r)`](../../test/stdlib/test_sonuc.kem#L38)
`k_ya_da` | Hata durumunda yedeği döndürür. | O(1) | — | [`k_ya_da(r, 0)`](../../test/stdlib/test_sonuc.kem#L49)
`k_hata_ya_da` | Başarı durumunda yedek hatayı döndürür. | O(1) | — | [`k_hata_ya_da(r, "varsayilan")`](../../test/stdlib/test_sonuc.kem#L59)
`k_secimlik` | Başarıyı seçer. | O(1) | — | [`k_secimlik(r)`](../../test/stdlib/test_sonuc.kem#L70)
`k_hata_secimlik` | Hatayı seçer. | O(1) | — | [`k_hata_secimlik(r)`](../../tests/stdlib/ek/sonuc.kem#L15)
`k_harita_tam` | Sayıyı dönüştürür. | O(1) | Çağrılan işlev paniklerse | [`k_harita_tam(r, iki_kat_lokal)`](../../test/stdlib/test_sonuc.kem#L93)
`k_harita_hata_tam` | Hatayı dönüştürür. | O(1) | Çağrılan işlev paniklerse | [`k_harita_hata_tam(r, hata_buyuk_yap)`](../../test/stdlib/test_sonuc.kem#L108)
`k_bagla_tam` | Sayı işlemi zincirler. | O(1) | Çağrılan işlev paniklerse | [`k_bagla_tam(r, guvenli_bol_lokal)`](../../test/stdlib/test_sonuc.kem#L126)
`k_alternatif` | İlk başarılı sonucu seçer. | O(1) | — | [`k_alternatif(a, b)`](../../test/stdlib/test_sonuc.kem#L146)
`k_dene_tam` | Alternatif dener. | O(1) | Çağrılan işlev paniklerse | [`k_dene_tam(r, guvenli_bol_lokal)`](../../test/stdlib/test_sonuc.kem#L160)
`k_esit_mi` | İki sonucu karşılaştırır. | O(1) | — | [`k_esit_mi(a, b)`](../../test/stdlib/test_sonuc.kem#L168)

## [stdlib/tablo.kem](../../stdlib/tablo.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`tablo_olustur` | Sabit kapasiteli tablo kurar. | O(n) | Kapasite > 715827882 | [`tablo_olustur(3)`](../../tests/stdlib/ek/tablo.kem#L2)
`tablo_kapasite` | Tablonun kapasitesini verir. | O(1) | — | [`tablo_kapasite(tablo_olustur(4))`](../../test/stdlib/test_tablo.kem#L11)
`tablo_boyut` | Dolu yuvaları sayar. | O(n) | — | [`tablo_boyut(tablo_olustur(4))`](../../test/stdlib/test_tablo.kem#L23)
`tablo_bos_mu` | Boş mu? | O(n) | — | [`tablo_bos_mu(tablo_olustur(4))`](../../test/stdlib/test_tablo.kem#L19)
`tablo_bul` | Değeri arar. | O(n) | — | [`tablo_bul(t, 10)`](../../test/stdlib/test_tablo.kem#L35)
`tablo_var_mi` | Hedefin bulunup bulunmadığını sınar. | O(n) | — | [`tablo_var_mi(tablo_olustur(3), 0)`](../../tests/stdlib/ek/tablo.kem#L2)
`tablo_koy` | Ekler veya günceller. | O(n) | — | [`tablo_koy(t, 10, 100)`](../../test/stdlib/test_tablo.kem#L29)
`tablo_sil` | Mezartaşıyla siler. | O(n) | — | [`tablo_sil(t, 10)`](../../test/stdlib/test_tablo.kem#L126)

## [stdlib/temel/denetli.kem](../../stdlib/temel/denetli.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`panikle` | İletiyi yazar ve durur. | O(1) | Her çağrıda | [`panikle("PANIK: elle istendi")`](../../test/stdlib/test_denetli.kem#L6)
`tam32_sigdir` | tam32'ye çevirir. | O(1) | Sonuç hedef tipe sığmıyorsa | [`tam32_sigdir(2147483647, n)`](../../test/stdlib/test_denetli.kem#L7)
`denetli_topla` | Toplamı taşma denetimiyle hesaplar. | O(1) | Sonuç hedef tipe sığmıyorsa | [`denetli_topla(2147483600, 47, n)`](../../test/stdlib/test_denetli.kem#L9)
`denetli_carp` | Çarpımı taşma denetimiyle hesaplar. | O(1) | Sonuç hedef tipe sığmıyorsa | [`denetli_carp(kucuk, bir8, n)`](../../test/stdlib/test_denetli.kem#L14)
`genis_deger` | Yüksek ve alçak 32 biti birleştirir. | O(1) | — | [`genis_deger(0, 5)`](../../test/stdlib/test_denetli.kem#L25)

## [stdlib/temel/karsilastir.kem](../../stdlib/temel/karsilastir.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`esit_mi` | İki değerin eşitliğini sınar. | O(1) | — | [`esit_mi(nan, 1.0)`](../../tests/stdlib/ek/karsilastir.kem#L7)
`farkli_mi` | İki değerin farklı olup olmadığını sınar. | O(1) | — | [`farkli_mi(3, 4)`](../../tests/stdlib/ek/karsilastir.kem#L2)
`karsilastir` | Küçük, eşit ve büyük durumlarını ayırır. | O(1) | — | [`karsilastir(nan, 1.0)`](../../tests/stdlib/ek/karsilastir.kem#L7)
`en_kucuk_uc` | Üç değerin küçüğünü seçer. | O(1) | — | [`en_kucuk_uc(5, 2, 8)`](../../test/stdlib/test_karsilastir.kem#L26)
`en_buyuk_uc` | Üç değerin büyüğünü seçer. | O(1) | — | [`en_buyuk_uc(7, 9, 8)`](../../tests/stdlib/ek/karsilastir.kem#L2)
`karsilastir_ters` | Değerleri ters sırayla karşılaştırır. | O(1) | — | [`karsilastir_ters(3, 5)`](../../test/stdlib/test_karsilastir.kem#L31)
`sirali_mi` | Artan sırada mı? | O(n) | — | [`sirali_mi([nan])`](../../tests/stdlib/ek/karsilastir.kem#L5)
`ters_sirali_mi` | Azalan sırada mı? | O(n) | — | [`ters_sirali_mi([nan])`](../../tests/stdlib/ek/karsilastir.kem#L5)
`dizi_karsilastir` | Dizileri sözlük sırasıyla karşılaştırır. | O(n) | — | [`dizi_karsilastir([1, 2, 3], [1, 2, 4])`](../../test/stdlib/test_karsilastir.kem#L67)
`dizi_esit_mi` | Öğeleri tek tek eşitlik açısından karşılaştırır. | O(n) | — | [`dizi_esit_mi([1, 2, 3], [1, 2, 3])`](../../test/stdlib/test_karsilastir.kem#L84)
`en_kucuk_dizi` | En küçük öğeyi arar. | O(n) | — | [`en_kucuk_dizi([5, 2, 8, 1, 9])`](../../test/stdlib/test_karsilastir.kem#L93)
`en_buyuk_dizi` | En büyük öğeyi arar. | O(n) | — | [`en_buyuk_dizi([5, 2, 8, 1, 9])`](../../test/stdlib/test_karsilastir.kem#L97)

## [stdlib/temel/matematik.kem](../../stdlib/temel/matematik.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`mutlak` | Mutlak değeri hesaplar. | O(1) | Sonuç sığmıyorsa | [`mutlak(7)`](../../test/stdlib/test_matematik.kem#L11)
`en_kucuk` | İki değerin küçüğünü seçer. | O(1) | — | [`en_kucuk(3, 8)`](../../test/stdlib/test_matematik.kem#L16)
`en_buyuk` | İki değerin büyüğünü seçer. | O(1) | — | [`en_buyuk(3, 8)`](../../test/stdlib/test_matematik.kem#L18)
`kare` | Sayının karesini alır. | O(1) | — | [`kare(5)`](../../test/stdlib/test_matematik.kem#L22)
`kup` | Sayının küpünü alır. | O(1) | — | [`kup(3)`](../../test/stdlib/test_matematik.kem#L23)
`sinirla` | Aralığa kırpar. | O(1) | — | [`sinirla(0 - 5, 0, 10)`](../../test/stdlib/test_matematik.kem#L26)
`isaret` | Sayının işaretini belirler. | O(1) | — | [`isaret(42)`](../../test/stdlib/test_matematik.kem#L31)
`kuvvet` | Sayının tamsayı kuvvetini hesaplar. | O(n) | Eksi üs veya sığmayan sonuç | [`kuvvet(2, 10)`](../../test/stdlib/test_matematik.kem#L36)
`kok_tam` | Karekökün tam kısmını hesaplar. | O(log n) | — | [`kok_tam(144)`](../../test/stdlib/test_matematik.kem#L46)
`mod` | Bölümden kalanı bulur. | O(1) | Tamsayı böleni sıfırsa | [`mod(17, 5)`](../../test/stdlib/test_matematik.kem#L51)
`asal_mi` | Sayının asal olup olmadığını sınar. | O(√n) | — | [`asal_mi(2)`](../../test/stdlib/test_matematik.kem#L55)
`fibonacci` | İstenen Fibonacci sayısını hesaplar. | O(n) | n > 46 | [`fibonacci(0)`](../../test/stdlib/test_matematik.kem#L63)
`faktoriyel` | Faktöriyeli hesaplar. | O(n) | n > 12 | [`faktoriyel(0)`](../../test/stdlib/test_matematik.kem#L68)
`cift_mi` | Çift mi? | O(1) | — | [`cift_mi(4)`](../../test/stdlib/test_matematik.kem#L73)
`tek_mi` | Tek mi? | O(1) | — | [`tek_mi(5)`](../../test/stdlib/test_matematik.kem#L75)
`negatif_mi` | Negatif mi? | O(1) | — | [`negatif_mi(0 - 5)`](../../test/stdlib/test_matematik.kem#L79)
`pozitif_mi` | Pozitif mi? | O(1) | — | [`pozitif_mi(5)`](../../test/stdlib/test_matematik.kem#L80)
`sifir_mi` | Değerin sıfır olup olmadığını sınar. | O(1) | — | [`sifir_mi(0)`](../../test/stdlib/test_matematik.kem#L81)
`iki_kat` | İkiyle çarpar. | O(1) | — | [`iki_kat(21)`](../../test/stdlib/test_matematik.kem#L84)
`yarisi` | İkiye böler. | O(1) | — | [`yarisi(10)`](../../test/stdlib/test_matematik.kem#L85)
`ikili_obeb` | En büyük ortak böleni hesaplar. | O(1) | — | [`ikili_obeb(8, 12)`](../../tests/stdlib/ek/matematik.kem#L2)
`ikili_ekok` | En küçük ortak katı hesaplar. | O(1) | Sonuç sığmıyorsa | [`ikili_ekok(8, 12)`](../../tests/stdlib/ek/matematik.kem#L2)
`obeb_dizi` | Dizinin ortak bölenini hesaplar. | O(n) | — | [`obeb_dizi(d)`](../../test/stdlib/test_matematik.kem#L110)
`ekok_dizi` | Dizinin ortak katını hesaplar. | O(n) | Sonuç sığmıyorsa | [`ekok_dizi(d)`](../../test/stdlib/test_matematik.kem#L126)
`us_mod` | Üs alıp modüle indirger. | O(log n) | Üs negatifse veya modül sıfırsa | [`us_mod(2, 10, 1000)`](../../test/stdlib/test_matematik.kem#L138)
`kombinasyon` | Kombinasyon sayısını hesaplar. | O(n) | Sonuç sığmıyorsa | [`kombinasyon(10, 3)`](../../test/stdlib/test_matematik.kem#L145)
`permutasyon` | Permütasyon sayısını hesaplar. | O(n) | Sonuç sığmıyorsa | [`permutasyon(5, 2)`](../../test/stdlib/test_matematik.kem#L150)
`palindrom_mu` | Basamaklar simetrik mi? | O(1) | — | [`palindrom_mu(121)`](../../test/stdlib/test_matematik.kem#L155)

## [stdlib/temel/sayisal.kem](../../stdlib/temel/sayisal.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`ortalama` | İki sayının ortalamasını alır. | O(1) | — | [`ortalama(10, 20)`](../../test/stdlib/test_sayisal.kem#L19)
`us` | Sayının tamsayı kuvvetini hesaplar. | O(n) | Eksi üs veya sığmayan sonuç | [`us(0, 0)`](../../tests/stdlib/ek/sayisal.kem#L2)
`obe` | En büyük ortak böleni hesaplar. | O(1) | — | [`obe(48, 36)`](../../test/stdlib/test_sayisal.kem#L23)
`ekok` | En küçük ortak katı hesaplar. | O(1) | Sonuç sığmıyorsa | [`ekok(4, 6)`](../../test/stdlib/test_sayisal.kem#L27)
`dizi_toplam` | Öğeleri toplar. | O(n) | Sonuç sığmıyorsa | [`dizi_toplam(d)`](../../test/stdlib/test_sayisal.kem#L33)
`dizi_say` | Öğeleri sayar. | O(n) | — | [`dizi_say(d)`](../../test/stdlib/test_sayisal.kem#L38)
`dizi_ortalama` | Ortalamayı tamsayı olarak verir. | O(n) | — | [`dizi_ortalama(d)`](../../test/stdlib/test_sayisal.kem#L43)
`dizi_min` | En küçük değeri seçer. | O(n) | — | [`dizi_min(d)`](../../test/stdlib/test_sayisal.kem#L54)
`dizi_maks` | En büyük değeri seçer. | O(n) | — | [`dizi_maks(d)`](../../test/stdlib/test_sayisal.kem#L59)
`varyans` | Kitle varyansını hesaplar. | O(n) | Sonuç sığmıyorsa | [`varyans(d)`](../../test/stdlib/test_sayisal.kem#L70)
`karekok` | Karekökün tam kısmını hesaplar. | O(log n) | — | [`karekok(144)`](../../test/stdlib/test_sayisal.kem#L79)
`std_sapma` | Standart sapmayı hesaplar. | O(n) | — | [`std_sapma(d)`](../../test/stdlib/test_sayisal.kem#L75)
`medyan` | Ortancayı bulur. | O(n²) | — | [`medyan([3, 1, 2, 5, 4])`](../../test/stdlib/test_sayisal.kem#L93)
`en_sik` | En sık görülen değeri bulur. | O(n²) | — | [`en_sik([1, 2, 2, 3, 2, 1])`](../../test/stdlib/test_sayisal.kem#L107)
`dizi_aralik` | En küçük değeri en büyükten çıkarır. | O(n) | Sonuç sığmıyorsa | [`dizi_aralik(d)`](../../test/stdlib/test_sayisal.kem#L88)

## [stdlib/yigin.kem](../../stdlib/yigin.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`yigin_olustur_tam` | Boş bir tamsayı yığını kurar. | O(1) | — | [`yigin_olustur_tam()`](../../test/stdlib/test_yigin.kem#L13)
`yigin_olustur_metin` | Boş bir metin yığını kurar. | O(1) | — | [`yigin_olustur_metin()`](../../test/stdlib/test_yigin.kem#L17)
`yigin_boyut` | Öğeleri sayar. | O(1) | — | [`yigin_boyut(yigin_olustur_metin())`](../../test/stdlib/test_yigin.kem#L17)
`yigin_bos_mu` | Boş mu? | O(1) | — | [`yigin_bos_mu(yigin_olustur_tam())`](../../test/stdlib/test_yigin.kem#L13)
`yigin_tepe` | Son öğeyi arar. | O(1) | — | [`yigin_tepe(yigin_it(yigin_it(yigin_it(y, 10), 20), 30))`](../../test/stdlib/test_yigin.kem#L28)
`yigin_it` | Sona ekler. | O(1) | — | [`yigin_it(yigin_it(y, 10), 20)`](../../test/stdlib/test_yigin.kem#L23)
`yigin_cek` | Son öğeyi dışarıda bırakarak kopyalar. | O(n) | — | [`yigin_cek([10, 20, 30])`](../../test/stdlib/test_yigin.kem#L56)
`yigin_temizle` | Boş yığın verir. | O(1) | — | [`yigin_temizle([1, 2, 3])`](../../test/stdlib/test_yigin.kem#L74)

## [stdlib/zaman.kem](../../stdlib/zaman.kem)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`artik_yil_mi` | Artık yıl mı? | O(1) | — | [`artik_yil_mi(2000)`](../../test/stdlib/test_zaman.kem#L10)
`yil_gun_sayisi` | Yıldaki günleri sayar. | O(1) | — | [`yil_gun_sayisi(2024)`](../../test/stdlib/test_zaman.kem#L16)
`ay_gun_sayisi` | Ayın gün sayısını verir. | O(1) | — | [`ay_gun_sayisi(2024, 2)`](../../test/stdlib/test_zaman.kem#L20)
`tarih_gecerli_mi` | Takvim tarihi mi? | O(1) | — | [`tarih_gecerli_mi(2024, 2, 29)`](../../test/stdlib/test_zaman.kem#L27)
`gun_numarasi` | 1970 başından bu yana geçen günleri sayar. | O(1) | Sonuç sığmıyorsa | [`gun_numarasi(1970, 1, 1)`](../../test/stdlib/test_zaman.kem#L36)
`gun_farki` | İkinci tarihten ilkini çıkarıp farkı gün olarak verir. | O(1) | Sonuç sığmıyorsa | [`gun_farki(2024, 1, 1, 2024, 12, 31)`](../../test/stdlib/test_zaman.kem#L43)
`haftanin_gunu` | Pazartesiden başlayarak günün indisini verir. | O(1) | — | [`haftanin_gunu(1970, 1, 1)`](../../test/stdlib/test_zaman.kem#L56)
`yilin_gunu` | Yılın başından itibaren gün sırasını bulur. | O(1) | Sonuç tam32’ye sığmazsa | [`yilin_gunu(2023, 1, 1)`](../../test/stdlib/test_zaman.kem#L62)

## Şablon modüllerini dene

Bu iki dosyayı aynı boş dizine **gruplu.kem** ve **paralel.kem** adlarıyla
kopyala. Giriş dosyasında her iki modülü de içe aktar. Depo kökünden derle.
Aşağıdaki örneklerde `a` dizisinin öğeleri 2, 1, 2, 3 ve tipi `Dizi<tam32>`.
Aynı tipteki `b` dizisine 1, 0, 0, 1 koy.
`t` değişkenini `grup_olustur(19)` ile oluştur. Sıralama dizinin kendisini
değiştirir. [Görev örneği](../../tests/hiz185/ithal.kem.in) modüllerin
birlikte nasıl kullanıldığını gösterir.

## [stdlib/gruplu.kem.in](../../stdlib/gruplu.kem.in)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`grup_olustur` | Sabit kapasiteli eşlem kurar. | O(n) | Kapasite 715827882’yi aşarsa | `grup_olustur(19)`
`grup_koy` | Anahtarın değerini ekler veya günceller. | O(n) | — | `grup_koy(t, 7, 9)`
`grup_bul` | Anahtarın değerini veya hiç döndürür. | O(n) | — | `grup_bul(t, 7)`
`grup_sil` | Anahtarı siler ve bulunup bulunmadığını bildirir. | O(n) | — | `grup_sil(t, 7)`
`grup_var` | Anahtarın bulunup bulunmadığını sınar. | O(n) | — | `grup_var(t, 7)`
`grup_benzersiz` | Her sayının yalnız ilk örneğini tutar. | O(n²) | İç tablonun kapasitesi sınırı aşarsa | `grup_benzersiz(a)`

## [stdlib/paralel.kem.in](../../stdlib/paralel.kem.in)

İşlev | Ne yapar? | Süre | Panik | Örnek
---|---|---|---|---
`mat_carp_paralel` | Satırları bölerek iki matrisi çarpar. | O(mnp + mp + np) | Uyumsuz boyut veya taşan öğe | `mat_carp_paralel(a, b, 2, 2, 2)`
`sirala_tam` | İşaretli tamsayıları yerinde artan sıraya dizer. | O(n) | — | `sirala_tam(a)`
`sirala_paralel` | Büyük dizinin parçalarını görevlerde sıralayıp birleştirir. | O(n) | — | `sirala_paralel(a)`
`suz_buyuk` | Eşiği aşan sayıları giriş sırasıyla seçer. | O(n) | — | `suz_buyuk(a, 1)`
`paralel_bol` | Başlangıcı içerip bitişi dışarıda tutan kesiti kopyalar. | O(n) | — | `paralel_bol(a, 1, 3)`
`paralel_esle` | Her sayıyı tur başına karesiyle sabitin toplamına dönüştürür. | O(n(k+1)) | — | `paralel_esle(a, 2, 1)`
`paralel_indirge` | Aynı dönüşümün sonuçlarını tam64 ile toplar. | O(n(k+1)) | — | `paralel_indirge(a, 2, 1)`
