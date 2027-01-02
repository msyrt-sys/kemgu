# Standart kütüphane sözleşmeleri

Üretim komutu `python3 tools/belge/stdlib.py --yaz`. İmzalar kaynaktan gelir. Anlam, önkoşul ve maliyet girdileri `tools/belge/sozlesme.tsv` içindedir.

n girdi veya çıktı boyu, m ikinci boyut, k tekrar sayısıdır. Süreler sabit sözcük genişliğinde, geri çağrı ve işletim sistemi bekleme süresi hariç üst sınırlardır. Ekleme maliyeti amortidir. metin_bayt(s, i) ilk i + 1 baytı tarayabilir. Genel kurallar her satırda geçerlidir. Taşma sarar, sıfıra tamsayı bölme, geçersiz kaydırma ve sınır dışı indis panik üretir. Dizi karşılaştırmaları öğenin kendi işleçlerini kullanır.

Test bağlantısı doğrudan çağrıyı veya tipi kullanan sınamayı gösterir. `test/stdlib` içinde yalnız tip denetimi yapılan örnekler de vardır. `ek` programları ayrıca çalıştırılır. Çekirdek çağrıları sifre sarmalayıcısından geçebilir.

Ayrıntılı örnekler için [dizi](dizi.md), [dosya](dosya.md), [karsilastir](karsilastir.md), [kripto](kripto.md), [matematik](matematik.md), [metin](metin.md), [opsiyonel](opsiyonel.md), [sayisal](sayisal.md), [sonuc](sonuc.md) belgelerine bakabilirsin.

## [stdlib/ag.kem](../../stdlib/ag.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel yapı tekkez Baglanti { h: SoketTutamacı; }` | Açık TCP soketi | Alanlar imzada | — | [ag](../../tests/stdlib/ek/ag.kem) (tip)
`genel işlev baglan(y: yetki<Soket>, host: metin, port: tam32) -> sonuç<Baglanti, metin>` | TCP bağlantısı açar | hata · Geçersiz girdi veya soket hatası | O(n) | [ag](../../tests/stdlib/ek/ag.kem) (çağrı)
`genel işlev gonder(b: Baglanti, veri: metin) -> sonuç<Baglanti, metin>` | Baytları yollar | hata · Geçersiz girdi veya soket hatası | O(n) | [ag](../../tests/stdlib/ek/ag.kem) (çağrı)
`genel yapı tekkez AlSonuc { genel b: Baglanti; genel veri: metin; }` | Bağlantı ve gelen veri | Alanlar imzada | — | [ag](../../tests/stdlib/ek/ag.kem) (al)
`genel işlev zaman_asimi_ayarla(b: Baglanti, ms: tam32) -> sonuç<Baglanti, metin>` | Okuma süresini ms olarak ayarlar | ms ≤ 0 süresiz, hatada bağlantı kapanır | O(1) | [ag](../../tests/stdlib/ek/ag.kem) (çağrı)
`genel işlev al(b: Baglanti, azami: tam32) -> sonuç<AlSonuc, metin>` | En çok azami bayt alır | hata · Geçersiz girdi veya soket hatası | O(n) | [ag](../../tests/stdlib/ek/ag.kem) (çağrı)
`genel işlev kapat(b: Baglanti) -> sonuç<tam32, metin>` | Soketi tüketir | hata · kapatma başarısız | O(1) | [ag](../../tests/stdlib/ek/ag.kem) (çağrı)

## [stdlib/arama.kem](../../stdlib/arama.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel işlev dogrusal_ara<T>(xs: Dizi<T>, hedef: T) -> seçimlik<tam32>` | İlk eşit konum | Yoksa hiç | O(n) | [test_arama](../../test/stdlib/test_arama.kem) (çağrı)
`genel işlev ilk_uygun<T>(xs: Dizi<T>, pred: işlev(T) -> mantıksal) -> seçimlik<tam32>` | İlk uygun konum | Yoksa hiç | O(n) | [test_arama](../../test/stdlib/test_arama.kem) (çağrı)
`genel işlev son_uygun<T>(xs: Dizi<T>, pred: işlev(T) -> mantıksal) -> seçimlik<tam32>` | Son uygun konum | Yoksa hiç | O(n) | [test_arama](../../test/stdlib/test_arama.kem) (çağrı)
`genel işlev ikili_ara<T>(xs: Dizi<T>, hedef: T) -> seçimlik<tam32>` | Sıralı dizide eşit konum | Yoksa hiç | O(log n) | [test_arama](../../test/stdlib/test_arama.kem) (çağrı)
`genel işlev alt_sinir<T>(xs: Dizi<T>, hedef: T) -> tam32` | İlk ≥ hedef | Dizi sıralı olmalı | O(log n) | [test_arama](../../test/stdlib/test_arama.kem) (çağrı)
`genel işlev ust_sinir<T>(xs: Dizi<T>, hedef: T) -> tam32` | İlk > hedef | Dizi sıralı olmalı | O(log n) | [test_arama](../../test/stdlib/test_arama.kem) (çağrı)

## [stdlib/bariyer.kem](../../stdlib/bariyer.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel yapı Bariyer { h: BariyerTutamacı; }` | Bariyer | Alanlar imzada | — | [test_bariyer](../../test/stdlib/test_bariyer.kem) (tip)
`genel işlev olustur(hedef: tam32) -> Bariyer` | Katılımcı sayısını kurar | Canlı tutamaç, silerken bekleyen olmamalı | O(1) | [test_bariyer](../../test/stdlib/test_bariyer.kem) (çağrı)
`genel işlev bekle(b: Bariyer) -> tam32` | Tüm katılımcıları bekler | Canlı tutamaç, silerken bekleyen olmamalı | O(1) | [test_bariyer](../../test/stdlib/test_bariyer.kem) (çağrı)
`genel işlev yok_et(b: Bariyer) -> tam32` | Bariyeri bırakır | Canlı tutamaç, silerken bekleyen olmamalı | O(1) | [test_bariyer](../../test/stdlib/test_bariyer.kem) (çağrı)

## [stdlib/bit.kem](../../stdlib/bit.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel işlev bit_ikinin_ussu(n: tam32) -> tam32` | İkinin kuvveti | Negatif olmayan sayı, bit 0…30 | O(1) | [bit](../../tests/stdlib/ek/bit.kem) (çağrı)
`genel işlev bit_al(x: tam32, i: tam32) -> mantıksal` | Seçili bit bir mi | Negatif olmayan sayı, bit 0…30 | O(1) | [test_bit](../../test/stdlib/test_bit.kem) (çağrı)
`genel işlev bit_kur(x: tam32, i: tam32) -> tam32` | Biti bir yapar | Negatif olmayan sayı, bit 0…30 | O(1) | [test_bit](../../test/stdlib/test_bit.kem) (çağrı)
`genel işlev bit_temizle(x: tam32, i: tam32) -> tam32` | Biti sıfırlar | Negatif olmayan sayı, bit 0…30 | O(1) | [test_bit](../../test/stdlib/test_bit.kem) (çağrı)
`genel işlev bit_cevir(x: tam32, i: tam32) -> tam32` | Biti tersler | Negatif olmayan sayı, bit 0…30 | O(1) | [test_bit](../../test/stdlib/test_bit.kem) (çağrı)
`genel işlev bit_say(x: tam32) -> tam32` | Bir bitlerini sayar | Negatif olmayan sayı, bit 0…30 | O(1) | [test_bit](../../test/stdlib/test_bit.kem) (çağrı)
`genel işlev onde_sifir(x: tam32) -> tam32` | Soldaki sıfırları sayar | Negatif olmayan sayı, bit 0…30 | O(1) | [test_bit](../../test/stdlib/test_bit.kem) (çağrı)
`genel işlev guc_iki_mi(x: tam32) -> mantıksal` | İkinin kuvveti mi | Negatif olmayan sayı, bit 0…30 | O(1) | [test_bit](../../test/stdlib/test_bit.kem) (çağrı)
`genel işlev sola_dondur(x: tam32, kac: tam32, genislik: tam32) -> tam32` | Sola döndürür | Negatif olmayan sayı, bit 0…30 | O(1) | [test_bit](../../test/stdlib/test_bit.kem) (çağrı)
`genel işlev saga_dondur(x: tam32, kac: tam32, genislik: tam32) -> tam32` | Sağa döndürür | Negatif olmayan sayı, bit 0…30 | O(1) | [test_bit](../../test/stdlib/test_bit.kem) (çağrı)

## [stdlib/buyuk_sayi.kem](../../stdlib/buyuk_sayi.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel işlev buyuk_oku(s: metin) -> sonuç<Dizi<tam32>, tam32>` | İşaretli ondalığı 10⁹ tabanına çevirir, kriptografi için uygun değildir | İşaret isteğe bağlı, en az bir ASCII rakamı gerekir, hatada 1 | O(n) | [test_buyuk_sayi](../../test/stdlib/test_buyuk_sayi.kem) (çağrı)
`genel işlev buyuk_yaz(a: Dizi<tam32>) -> sonuç<metin, tam32>` | Kanonik ondalık metni verir | Bozuk gösterim 1, boy sınırı 3 | O(n) | [test_buyuk_sayi](../../test/stdlib/test_buyuk_sayi.kem) (çağrı)
`genel işlev buyuk_topla(a: Dizi<tam32>, b: Dizi<tam32>) -> sonuç<Dizi<tam32>, tam32>` | İşaretli toplam | Bozuk gösterim 1, boy sınırı 3 | O(m+n) | [test_buyuk_sayi](../../test/stdlib/test_buyuk_sayi.kem) (çağrı)
`genel işlev buyuk_carp(a: Dizi<tam32>, b: Dizi<tam32>) -> sonuç<Dizi<tam32>, tam32>` | Dengeli büyük çarpanlarda Karatsuba | Bozuk gösterim 1, boy sınırı 3 | O(mn) | [test_buyuk_sayi](../../test/stdlib/test_buyuk_sayi.kem) (çağrı)
`genel işlev buyuk_bol(a: Dizi<tam32>, b: Dizi<tam32>) -> sonuç<Dizi<tam32>, tam32>` | Bölümü sıfıra doğru keser | Bozuk gösterim 1, sıfıra bölme 2 | O(m+n+mn) | [test_buyuk_sayi](../../test/stdlib/test_buyuk_sayi.kem) (çağrı)

## [stdlib/dizi.kem](../../stdlib/dizi.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel işlev uzunluk<T>(xs: Dizi<T>) -> tam32` | Öğe sayısı | Öğe işleçleri tanımlı olmalı | O(1) | [dizi](../../tests/stdlib/ek/dizi.kem) (çağrı)
`genel işlev bos_mu<T>(xs: Dizi<T>) -> mantıksal` | Öğesiz mi | Öğe işleçleri tanımlı olmalı | O(1) | [test_dizi](../../test/stdlib/test_dizi.kem) (çağrı)
`genel işlev dolu_mu<T>(xs: Dizi<T>) -> mantıksal` | Öğe var mı | Öğe işleçleri tanımlı olmalı | O(1) | [test_dizi](../../test/stdlib/test_dizi.kem) (çağrı)
`genel işlev ilk<T>(xs: Dizi<T>) -> seçimlik<T>` | İlk öğe | Yoksa hiç | O(1) | [test_dizi](../../test/stdlib/test_dizi.kem) (çağrı)
`genel işlev son<T>(xs: Dizi<T>) -> seçimlik<T>` | Son öğe | Yoksa hiç | O(1) | [test_dizi](../../test/stdlib/test_dizi.kem) (çağrı)
`genel işlev al<T>(xs: Dizi<T>, i: tam32) -> seçimlik<T>` | İndisle okur | Yoksa hiç | O(1) | [test_dizi](../../test/stdlib/test_dizi.kem) (çağrı)
`genel işlev icerir<T>(xs: Dizi<T>, hedef: T) -> mantıksal` | Üyelik | Öğe işleçleri tanımlı olmalı | O(n) | [test_dizi](../../test/stdlib/test_dizi.kem) (çağrı)
`genel işlev bul<T>(xs: Dizi<T>, hedef: T) -> seçimlik<T>` | Koşula uyan öğe | Yoksa hiç | O(n) | [test_dizi](../../test/stdlib/test_dizi.kem) (çağrı)
`genel işlev indeks_bul<T>(xs: Dizi<T>, hedef: T) -> seçimlik<tam32>` | İlk eşit indis | Yoksa hiç | O(n) | [test_dizi](../../test/stdlib/test_dizi.kem) (çağrı)
`genel işlev ters_cevir<T>(xs: Dizi<T>) -> Dizi<T>` | Yerinde ters çevirir | Öğe işleçleri tanımlı olmalı | O(n) | [test_dizi](../../test/stdlib/test_dizi.kem) (çağrı)
`genel işlev sirala<T>(xs: Dizi<T>) -> Dizi<T>` | Yerinde kararlı olarak küçükten büyüğe dizer | Öğe işleçleri tanımlı olmalı | O(n log n) | [test_dizi](../../test/stdlib/test_dizi.kem) (çağrı)
`genel işlev indirgeme_tam(xs: Dizi<tam32>, baslangic: tam32, op: işlev(tam32, tam32) -> tam32) -> tam32` | Soldan katlar | Öğe işleçleri tanımlı olmalı | O(n) | [test_dizi](../../test/stdlib/test_dizi.kem) (çağrı)
`genel işlev toplam_tam(xs: Dizi<tam32>) -> tam32` | Toplam | Sonuç sığmıyorsa panik | O(n) | [test_dizi](../../test/stdlib/test_dizi.kem) (çağrı)
`genel işlev carpim_tam(xs: Dizi<tam32>) -> tam32` | Çarpım | Sonuç sığmıyorsa panik | O(n) | [test_dizi](../../test/stdlib/test_dizi.kem) (çağrı)
`genel işlev min_tam(xs: Dizi<tam32>) -> seçimlik<tam32>` | En küçük | Yoksa hiç | O(n) | [test_dizi](../../test/stdlib/test_dizi.kem) (çağrı)
`genel işlev maks_tam(xs: Dizi<tam32>) -> seçimlik<tam32>` | En büyük | Yoksa hiç | O(n) | [test_dizi](../../test/stdlib/test_dizi.kem) (çağrı)
`genel işlev say_tam(xs: Dizi<tam32>, pred: işlev(tam32) -> mantıksal) -> tam32` | Uyanların sayısı | Öğe işleçleri tanımlı olmalı | O(n) | [test_dizi](../../test/stdlib/test_dizi.kem) (çağrı)
`genel işlev tum_mu_tam(xs: Dizi<tam32>, pred: işlev(tam32) -> mantıksal) -> mantıksal` | Tümü uyuyor mu | Öğe işleçleri tanımlı olmalı | O(n) | [test_dizi](../../test/stdlib/test_dizi.kem) (çağrı)
`genel işlev bir_mu_tam(xs: Dizi<tam32>, pred: işlev(tam32) -> mantıksal) -> mantıksal` | Uyan var mı | Öğe işleçleri tanımlı olmalı | O(n) | [test_dizi](../../test/stdlib/test_dizi.kem) (çağrı)
`genel işlev harita_yerinde_tam(xs: Dizi<tam32>, f: işlev(tam32) -> tam32) -> Dizi<tam32>` | Yerinde dönüştürür | Öğe işleçleri tanımlı olmalı | O(n) | [test_dizi](../../test/stdlib/test_dizi.kem) (çağrı)
`genel işlev esit_mi<T>(a: Dizi<T>, b: Dizi<T>) -> mantıksal` | Sırayla eşitlik | Öğe işleçleri tanımlı olmalı | O(n) | [test_dizi](../../test/stdlib/test_dizi.kem) (çağrı)
`genel işlev harita<T, U>(xs: Dizi<T>, f: işlev(T) -> U) -> Dizi<U>` | Her öğeyi dönüştürür | Öğe işleçleri tanımlı olmalı | O(n) | [dizi](../../tests/stdlib/ek/dizi.kem) (çağrı)
`genel işlev filtre<T>(xs: Dizi<T>, pred: işlev(T) -> mantıksal) -> Dizi<T>` | Uyanları seçer | Öğe işleçleri tanımlı olmalı | O(n) | [dizi](../../tests/stdlib/ek/dizi.kem) (çağrı)
`genel işlev indirgeme<T, U>(xs: Dizi<T>, baslangic: U, op: işlev(U, T) -> U) -> U` | Soldan katlar | Öğe işleçleri tanımlı olmalı | O(n) | [dizi](../../tests/stdlib/ek/dizi.kem) (çağrı)
`genel işlev katla_sag<T, U>(xs: Dizi<T>, baslangic: U, op: işlev(T, U) -> U) -> U` | Sağdan katlar | Öğe işleçleri tanımlı olmalı | O(n) | [test_dizi](../../test/stdlib/test_dizi.kem) (çağrı)
`genel işlev kopyala<T>(xs: Dizi<T>) -> Dizi<T>` | Sığ kopya | Öğe işleçleri tanımlı olmalı | O(n) | [test_dizi](../../test/stdlib/test_dizi.kem) (çağrı)
`genel işlev birlestir_iki<T>(a: Dizi<T>, b: Dizi<T>) -> Dizi<T>` | Ardışık ekler | Öğe işleçleri tanımlı olmalı | O(n) | [test_dizi](../../test/stdlib/test_dizi.kem) (çağrı)
`genel işlev benzersiz<T>(xs: Dizi<T>) -> Dizi<T>` | İlk oluşumları tutar | Öğe işleçleri tanımlı olmalı | O(n²) | [test_dizi](../../test/stdlib/test_dizi.kem) (çağrı)
`genel işlev dilimle<T>(xs: Dizi<T>, bas: tam32, son: tam32) -> Dizi<T>` | Baş dahil, son hariç kesit | Öğe işleçleri tanımlı olmalı | O(n) | [test_dizi](../../test/stdlib/test_dizi.kem) (çağrı)
`genel işlev al_ilk_n<T>(xs: Dizi<T>, n: tam32) -> Dizi<T>` | Önek alır | Öğe işleçleri tanımlı olmalı | O(n) | [test_dizi](../../test/stdlib/test_dizi.kem) (çağrı)
`genel işlev atla_n<T>(xs: Dizi<T>, n: tam32) -> Dizi<T>` | Önek atar | Öğe işleçleri tanımlı olmalı | O(n) | [test_dizi](../../test/stdlib/test_dizi.kem) (çağrı)
`genel işlev tekrarla<T>(xs: Dizi<T>, kez: tam32) -> Dizi<T>` | Art arda kopyalar | Öğe işleçleri tanımlı olmalı | O(n·k) | [test_dizi](../../test/stdlib/test_dizi.kem) (çağrı)
`genel işlev aralik(bas: tam32, son: tam32) -> Dizi<tam32>` | Birim adımlı aralık | Öğe işleçleri tanımlı olmalı | O(n) | [test_dizi](../../test/stdlib/test_dizi.kem) (çağrı)
`genel işlev aralik_adim(bas: tam32, son: tam32, adim: tam32) -> Dizi<tam32>` | Belirli adımlı aralık | Öğe işleçleri tanımlı olmalı | O(n) | [test_dizi](../../test/stdlib/test_dizi.kem) (çağrı)
`genel işlev say<T>(xs: Dizi<T>, pred: işlev(T) -> mantıksal) -> tam32` | Uyanları sayar | Öğe işleçleri tanımlı olmalı | O(n) | [test_dizi](../../test/stdlib/test_dizi.kem) (çağrı)
`genel işlev tum_mu<T>(xs: Dizi<T>, pred: işlev(T) -> mantıksal) -> mantıksal` | Tümü uyuyor mu | Öğe işleçleri tanımlı olmalı | O(n) | [test_dizi](../../test/stdlib/test_dizi.kem) (çağrı)
`genel işlev bir_mu<T>(xs: Dizi<T>, pred: işlev(T) -> mantıksal) -> mantıksal` | Uyan var mı | Öğe işleçleri tanımlı olmalı | O(n) | [test_dizi](../../test/stdlib/test_dizi.kem) (çağrı)
`genel işlev kesisim<T>(a: Dizi<T>, b: Dizi<T>) -> Dizi<T>` | Ortak öğeler | Öğe işleçleri tanımlı olmalı | O(n²) | [test_dizi](../../test/stdlib/test_dizi.kem) (çağrı)
`genel işlev birlesim<T>(a: Dizi<T>, b: Dizi<T>) -> Dizi<T>` | İki kümenin birleşimi | Öğe işleçleri tanımlı olmalı | O(n²) | [test_dizi](../../test/stdlib/test_dizi.kem) (çağrı)
`genel işlev fark<T>(a: Dizi<T>, b: Dizi<T>) -> Dizi<T>` | İlkine özgü öğeler | Öğe işleçleri tanımlı olmalı | O(n²) | [test_dizi](../../test/stdlib/test_dizi.kem) (çağrı)
`genel işlev pozisyonlar<T>(xs: Dizi<T>, hedef: T) -> Dizi<tam32>` | Tüm eşit indisler | Öğe işleçleri tanımlı olmalı | O(n) | [test_dizi](../../test/stdlib/test_dizi.kem) (çağrı)
`genel işlev son_n<T>(xs: Dizi<T>, n: tam32) -> Dizi<T>` | Sonek alır | Öğe işleçleri tanımlı olmalı | O(n) | [test_dizi](../../test/stdlib/test_dizi.kem) (çağrı)
`genel işlev say_esit<T>(xs: Dizi<T>, hedef: T) -> tam32` | Eşit öğeleri sayar | Öğe işleçleri tanımlı olmalı | O(n) | [test_dizi](../../test/stdlib/test_dizi.kem) (çağrı)
`genel işlev tekrar_eden_mi<T>(xs: Dizi<T>) -> mantıksal` | Yinelenen var mı | Öğe işleçleri tanımlı olmalı | O(n²) | [test_dizi](../../test/stdlib/test_dizi.kem) (çağrı)

## [stdlib/dosya.kem](../../stdlib/dosya.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel işlev gecersiz_handle() -> DosyaTutamacı` | Geçersiz tutamaç | Yol, kip veya G/Ç hatası | O(1) | [test_dosya](../../test/stdlib/test_dosya.kem) (çağrı)
`genel işlev handle_gecerli_mi(h: DosyaTutamacı) -> mantıksal` | Tutamaç denetimi | Yol, kip veya G/Ç hatası | O(n) | [test_dosya](../../test/stdlib/test_dosya.kem) (çağrı)
`genel işlev mod_okuma() -> metin` | Okuma kipi | Yol, kip veya G/Ç hatası | O(1) | [test_dosya](../../test/stdlib/test_dosya.kem) (çağrı)
`genel işlev mod_yazma() -> metin` | Yazma kipi | Yol, kip veya G/Ç hatası | O(1) | [test_dosya](../../test/stdlib/test_dosya.kem) (çağrı)
`genel işlev mod_ekleme() -> metin` | Ekleme kipi | Yol, kip veya G/Ç hatası | O(1) | [test_dosya](../../test/stdlib/test_dosya.kem) (çağrı)
`genel yapı tekkez Dosya { h: DosyaTutamacı; }` | Açık dosya | Alanlar imzada | — | [test_dosya](../../test/stdlib/test_dosya.kem) (tip)
`genel işlev ac(yol: metin, mod: metin) -> sonuç<Dosya, metin>` | Dosyayı açar | hata · Kip okuma, yazma, ekleme dışında ya da G/Ç hatası | O(n) | [test_dosya](../../test/stdlib/test_dosya.kem) (çağrı)
`genel işlev kapat(d: Dosya) -> sonuç<tam32, metin>` | Dosyayı tüketir | hata · Bekleyen yazma ya da okuma başarısız | O(n) | [test_dosya](../../test/stdlib/test_dosya.kem) (çağrı)
`genel yapı tekkez SatirSonuc { genel d: Dosya; genel satir: seçimlik<metin>; }` | Dosya ve okunan satır | Alanlar imzada | — | [test_dosya](../../test/stdlib/test_dosya.kem) (satir_oku)
`genel işlev yaz(d: Dosya, s: metin) -> sonuç<Dosya, metin>` | Açık dosyaya metin yazar | hata · Yazma hatası, dosya kapanır | O(n) | [test_dosya](../../test/stdlib/test_dosya.kem) (çağrı)
`genel işlev satir_yaz(d: Dosya, s: metin) -> sonuç<Dosya, metin>` | Açık dosyaya satır yazar | hata · Yazma hatası, dosya kapanır | O(n) | [test_dosya](../../test/stdlib/test_dosya.kem) (çağrı)
`genel işlev bosalt(d: Dosya) -> sonuç<Dosya, metin>` | Tamponu boşaltır | hata · Önceki yazma başarısız, dosya kapanır | O(n) | [test_dosya](../../test/stdlib/test_dosya.kem) (çağrı)
`genel işlev satir_oku(d: Dosya) -> sonuç<SatirSonuc, metin>` | Sıradaki satırı okur | Bitince satir hiç. hata · Okuma hatası ya da NUL, dosya kapanır | O(n) | [test_dosya](../../test/stdlib/test_dosya.kem) (çağrı)
`genel işlev oku_metin(yol: metin) -> sonuç<metin, metin>` | Tüm metni okur | hata · Yol, kip veya G/Ç hatası | O(n) | [test_dosya](../../test/stdlib/test_dosya.kem) (çağrı)
`genel işlev oku_satirlar(yol: metin) -> sonuç<Dizi<metin>, metin>` | Satırlara ayırır | hata · Yol, kip veya G/Ç hatası | O(n) | [test_dosya](../../test/stdlib/test_dosya.kem) (çağrı)
`genel işlev yaz_metin(yol: metin, icerik: metin) -> sonuç<tam32, metin>` | İçeriği değiştirir | hata · Yol, kip veya G/Ç hatası | O(n) | [test_dosya](../../test/stdlib/test_dosya.kem) (çağrı)
`genel işlev ekle(yol: metin, icerik: metin) -> sonuç<tam32, metin>` | Sona yazar | hata · Yol, kip veya G/Ç hatası | O(n) | [test_dosya](../../test/stdlib/test_dosya.kem) (çağrı)
`genel işlev ekle_satir(yol: metin, satir: metin) -> sonuç<tam32, metin>` | Satır ekler | hata · Yol, kip veya G/Ç hatası | O(n) | [test_dosya](../../test/stdlib/test_dosya.kem) (çağrı)
`genel işlev var_mi(yol: metin) -> mantıksal` | Dosya var mı | İzinsiz dosyada da doğru, üst dizin listelenemiyorsa yanlış | O(n) | [test_dosya](../../test/stdlib/test_dosya.kem) (çağrı)
`genel işlev sil(yol: metin) -> sonuç<tam32, metin>` | Dosyayı kaldırır | hata · Yol, kip veya G/Ç hatası | O(n) | [test_dosya](../../test/stdlib/test_dosya.kem) (çağrı)
`genel işlev boyut(yol: metin) -> sonuç<tam64, metin>` | Bayt sayısı | hata · Yol, kip veya G/Ç hatası | O(n) | [test_dosya](../../test/stdlib/test_dosya.kem) (çağrı)
`genel işlev yeniden_adlandir(eski: metin, yeni: metin) -> sonuç<tam32, metin>` | Taşır | hata · Yol, kip veya G/Ç hatası | O(n) | [test_dosya](../../test/stdlib/test_dosya.kem) (çağrı)
`genel işlev kopyala(kaynak: metin, hedef: metin) -> sonuç<tam32, metin>` | Dosya kopyalar | hata · Yol, kip veya G/Ç hatası | O(n) | [test_dosya](../../test/stdlib/test_dosya.kem) (çağrı)
`genel işlev ikili_oku(yol: metin) -> sonuç<Dizi<dtam8>, metin>` | Ham baytları okur | hata · Yol, kip veya G/Ç hatası | O(n) | [test_dosya](../../test/stdlib/test_dosya.kem) (çağrı)
`genel işlev ikili_yaz(yol: metin, veri: Dizi<dtam8>) -> sonuç<tam32, metin>` | Ham baytları yazar | hata · Yol, kip veya G/Ç hatası | O(n) | [test_dosya](../../test/stdlib/test_dosya.kem) (çağrı)
`genel işlev dizin_olustur(yol: metin) -> sonuç<tam32, metin>` | Dizin açar | hata · Yol, kip veya G/Ç hatası | O(n) | [test_dosya](../../test/stdlib/test_dosya.kem) (çağrı)
`genel işlev dizin_sil(yol: metin) -> sonuç<tam32, metin>` | Boş dizini siler | hata · Yol, kip veya G/Ç hatası | O(n) | [test_dosya](../../test/stdlib/test_dosya.kem) (çağrı)
`genel işlev dizin_var_mi(yol: metin) -> mantıksal` | Dizin var mı | Yol, kip veya G/Ç hatası | O(n) | [test_dosya](../../test/stdlib/test_dosya.kem) (çağrı)
`genel işlev dizin_listele(yol: metin) -> sonuç<Dizi<metin>, metin>` | Girdileri listeler | hata · Yol, kip veya G/Ç hatası | O(n) | [test_dosya](../../test/stdlib/test_dosya.kem) (çağrı)
`genel işlev yol_birlestir(a: metin, b: metin) -> metin` | Yol bileştirir | Yol, kip veya G/Ç hatası | O(n) | [test_dosya](../../test/stdlib/test_dosya.kem) (çağrı)
`genel işlev uzanti(yol: metin) -> metin` | Son uzantıyı alır | Yol, kip veya G/Ç hatası | O(n) | [test_dosya](../../test/stdlib/test_dosya.kem) (çağrı)

## [stdlib/eslem.kem](../../stdlib/eslem.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel işlev eslem_boyut<T>(xs: Dizi<T>) -> tam32` | Öğe sayısı | Paralel diziler aynı boyda olmalı | O(1) | [test_eslem](../../test/stdlib/test_eslem.kem) (çağrı)
`genel işlev eslem_gecerli_mi<K, V>(ks: Dizi<K>, vs: Dizi<V>) -> mantıksal` | Boylar eşit ve anahtarlar tekil mi | Paralel diziler aynı boyda olmalı | O(n²) | [test_eslem](../../test/stdlib/test_eslem.kem) (çağrı)
`genel işlev eslem_indeks<K>(ks: Dizi<K>, k: K) -> seçimlik<tam32>` | Anahtarın konumu | Yoksa hiç | O(n) | [test_eslem](../../test/stdlib/test_eslem.kem) (çağrı)
`genel işlev eslem_var_mi<K>(ks: Dizi<K>, k: K) -> mantıksal` | Anahtar kayıtlı mı | Paralel diziler aynı boyda olmalı | O(n) | [test_eslem](../../test/stdlib/test_eslem.kem) (çağrı)
`genel işlev eslem_bul<K, V>(ks: Dizi<K>, vs: Dizi<V>, k: K) -> seçimlik<V>` | Değeri arar | Yoksa hiç | O(n) | [test_eslem](../../test/stdlib/test_eslem.kem) (çağrı)
`genel işlev eslem_bul_ya_da<K, V>(ks: Dizi<K>, vs: Dizi<V>, k: K, varsayilan: V) -> V` | Bulamazsa yedeği verir | Paralel diziler aynı boyda olmalı | O(n) | [test_eslem](../../test/stdlib/test_eslem.kem) (çağrı)
`genel işlev eslem_koy<K, V>(ks: Dizi<K>, vs: Dizi<V>, k: K, v: V) -> mantıksal` | Yerinde ekler veya günceller | Paralel diziler aynı boyda olmalı | O(n) | [test_eslem](../../test/stdlib/test_eslem.kem) (çağrı)
`genel işlev eslem_sil_anahtar<K>(ks: Dizi<K>, k: K) -> Dizi<K>` | Anahtarı çıkarır | Paralel diziler aynı boyda olmalı | O(n) | [test_eslem](../../test/stdlib/test_eslem.kem) (çağrı)
`genel işlev eslem_sil_deger<K, V>(ks: Dizi<K>, vs: Dizi<V>, k: K) -> Dizi<V>` | Karşılık gelen değeri çıkarır | Paralel diziler aynı boyda olmalı | O(n) | [test_eslem](../../test/stdlib/test_eslem.kem) (çağrı)

## [stdlib/fft.kem](../../stdlib/fft.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel işlev fft_karmasik(d: Dizi<kesirli64>, ters: mantıksal) -> sonuç<Dizi<kesirli64>, tam32>` | Gerçek ve sanal çiftlerin ileri ya da 1/n ölçekli ters dönüşümü | 1..2²⁸ çift dışında 1, sonlu olmayan sonuç 2 | O(n log n) | [test_fft](../../test/stdlib/test_fft.kem) (çağrı)
`genel işlev fft_gercek(d: Dizi<kesirli64>) -> sonuç<Dizi<kesirli64>, tam32>` | Gerçek diziden n karmaşık çiftlik tam tayf | 1..2²⁸ öğe dışında 1, sonlu olmayan sonuç 2 | O(n log n) | [test_fft](../../test/stdlib/test_fft.kem) (çağrı)

## [stdlib/geometri.kem](../../stdlib/geometri.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel işlev geo_capraz(ox: tam32, oy: tam32, ax: tam32, ay: tam32, bx: tam32, by: tam32) -> tam32` | İki vektörün determinantı | Sonuç sığmıyorsa panik | O(1) | [test_geometri](../../test/stdlib/test_geometri.kem) (çağrı)
`genel işlev geo_nokta_carpim(ax: tam32, ay: tam32, bx: tam32, by: tam32) -> tam32` | Skaler çarpım | Sonuç sığmıyorsa panik | O(1) | [test_geometri](../../test/stdlib/test_geometri.kem) (çağrı)
`genel işlev geo_yon(ox: tam32, oy: tam32, ax: tam32, ay: tam32, bx: tam32, by: tam32) -> tam32` | Üç noktanın yönü | Bütün tam32 koordinatlarda kesin | O(1) | [test_geometri](../../test/stdlib/test_geometri.kem) (çağrı)
`genel işlev geo_manhattan(ax: tam32, ay: tam32, bx: tam32, by: tam32) -> tam32` | Şehir uzaklığı | Sonuç sığmıyorsa panik | O(1) | [test_geometri](../../test/stdlib/test_geometri.kem) (çağrı)
`genel işlev geo_uzaklik_kare(ax: tam32, ay: tam32, bx: tam32, by: tam32) -> tam32` | Öklid uzaklığının karesi | Sonuç sığmıyorsa panik | O(1) | [test_geometri](../../test/stdlib/test_geometri.kem) (çağrı)
`genel işlev geo_dikdortgen_icinde_mi(px: tam32, py: tam32, x1: tam32, y1: tam32, x2: tam32, y2: tam32) -> mantıksal` | Dikdörtgen içinde mi | Bütün tam32 koordinatlarda kesin | O(1) | [test_geometri](../../test/stdlib/test_geometri.kem) (çağrı)
`genel işlev geo_parca_uzerinde_mi(px: tam32, py: tam32, ax: tam32, ay: tam32, bx: tam32, by: tam32) -> mantıksal` | Doğru parçasında mı | Bütün tam32 koordinatlarda kesin | O(1) | [test_geometri](../../test/stdlib/test_geometri.kem) (çağrı)
`genel işlev geo_parcalar_kesisir_mi(p1x: tam32, p1y: tam32, p2x: tam32, p2y: tam32, p3x: tam32, p3y: tam32, p4x: tam32, p4y: tam32) -> mantıksal` | Parçalar kesişiyor mu | Bütün tam32 koordinatlarda kesin | O(1) | [test_geometri](../../test/stdlib/test_geometri.kem) (çağrı)
`genel işlev geo_alan_iki_kat_isaretli(xs: Dizi<tam32>, ys: Dizi<tam32>) -> tam32` | İşaretli alanın iki katı | Sonuç sığmıyorsa panik | O(n) | [test_geometri](../../test/stdlib/test_geometri.kem) (çağrı)
`genel işlev geo_alan_iki_kat(xs: Dizi<tam32>, ys: Dizi<tam32>) -> tam32` | Alanın iki katı | Sonuç sığmıyorsa panik | O(n) | [test_geometri](../../test/stdlib/test_geometri.kem) (çağrı)

## [stdlib/goruntu.kem](../../stdlib/goruntu.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel işlev bulaniklastir(a: Dizi<tam32>, w: tam32, h: tam32) -> sonuç<Dizi<tam32>, tam32>` | Kenar tekrarlı 3×3 kutu ortalaması, en yakın tam sayı | Pozitif gri8 biçimi dışında 1, kanal aralığı dışında 2 | O(n) | [test_goruntu](../../test/stdlib/test_goruntu.kem) (çağrı)
`genel işlev sobel(a: Dizi<tam32>, w: tam32, h: tam32) -> sonuç<Dizi<tam32>, tam32>` | Kenar tekrarlı Sobel, mutlak gradyan toplamını 255 ile sınırlar | Pozitif gri8 biçimi dışında 1, kanal aralığı dışında 2 | O(n) | [test_goruntu](../../test/stdlib/test_goruntu.kem) (çağrı)
`genel işlev olcekle(a: Dizi<tam32>, w: tam32, h: tam32, en: tam32, boy: tam32) -> sonuç<Dizi<tam32>, tam32>` | Sol üst köşeye göre en yakın komşu, kaynak indisinde taban | Pozitif gri8 veya hedef biçimi dışında 1, kanal aralığı dışında 2 | O(n + çıktı) | [test_goruntu](../../test/stdlib/test_goruntu.kem) (çağrı)
`genel işlev rgb_gri(a: Dizi<tam32>) -> sonuç<Dizi<tam32>, tam32>` | RGB8 üçlülerinden yuvarlanmış gri, 299/587/114 ağırlıkları | Boş veya eksik üçlü 1, kanal aralığı dışında 2 | O(n) | [test_goruntu](../../test/stdlib/test_goruntu.kem) (çağrı)

## [stdlib/gruplu.kem](../../stdlib/gruplu.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel yapı Gruplu { iz: Dizi<tam8>; anahtar: Dizi<tam32>; veri: Dizi<tam32>; sira: Dizi<tam8>; }` | Sabit kapasiteli tam32 eşlem · [Örnekler](../../docs/drivers/codex216_kullanim.md) | Alanlar kapalı | — | [test_gruplu](../../test/stdlib/test_gruplu.kem) (tip)
`genel işlev grup_olustur(kapasite: tam32) -> Gruplu` | 16 yuvalı gruplarla tablo açar | En az bir yuva, 715827882 üstü panik | O(n) | [test_gruplu](../../test/stdlib/test_gruplu.kem) (çağrı)
`genel işlev grup_koy(t: Gruplu, x: tam32, y: tam32) -> tam32` | Eklerse 1, güncellerse 0 verir | Yer yoksa -1 | O(n) | [test_gruplu](../../test/stdlib/test_gruplu.kem) (çağrı)
`genel işlev grup_bul(t: Gruplu, x: tam32) -> seçimlik<tam32>` | Anahtarın değerini okur | Yoksa hiç | O(n) | [test_gruplu](../../test/stdlib/test_gruplu.kem) (çağrı)
`genel işlev grup_sil(t: Gruplu, x: tam32) -> mantıksal` | Anahtarı siler | Yoksa yanlış | O(n) | [test_gruplu](../../test/stdlib/test_gruplu.kem) (çağrı)
`genel işlev grup_var(t: Gruplu, x: tam32) -> mantıksal` | Küme üyeliğini sınar | Yoksa yanlış | O(n) | [test_gruplu](../../test/stdlib/test_gruplu.kem) (çağrı)
`genel işlev grup_benzersiz(a: Dizi<tam32>) -> Dizi<tam32>` | İlk görülme sırasıyla tekilleştirir | Boşta boş dizi | O(n²) | [test_gruplu](../../test/stdlib/test_gruplu.kem) (çağrı)

## [stdlib/istatistik.kem](../../stdlib/istatistik.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel işlev ist_kok_tam(x: tam32) -> tam32` | Aşağı yuvarlanan kök | Ara değerler tam32 içine sığmalı | O(√n) | [test_istatistik](../../test/stdlib/test_istatistik.kem) (çağrı)
`genel işlev ist_toplam(xs: Dizi<tam32>) -> tam32` | Toplam | Sonuç sığmıyorsa panik | O(n) | [test_istatistik](../../test/stdlib/test_istatistik.kem) (çağrı)
`genel işlev ist_ortalama(xs: Dizi<tam32>) -> seçimlik<tam32>` | Tamsayı ortalama | Yoksa hiç | O(n) | [test_istatistik](../../test/stdlib/test_istatistik.kem) (çağrı)
`genel işlev ist_medyan(xs: Dizi<tam32>) -> seçimlik<tam32>` | Ortadaki değer | Yoksa hiç | O(n) | [test_istatistik](../../test/stdlib/test_istatistik.kem) (çağrı)
`genel işlev ist_en_sik(xs: Dizi<tam32>) -> seçimlik<tam32>` | En sık değer | Yoksa hiç | O(n log n) | [test_istatistik](../../test/stdlib/test_istatistik.kem) (çağrı)
`genel işlev ist_aralik(xs: Dizi<tam32>) -> seçimlik<tam32>` | En büyük eksi en küçük | Boş dizide ve sığmayan sonuçta hiç | O(n) | [test_istatistik](../../test/stdlib/test_istatistik.kem) (çağrı)
`genel işlev ist_varyans(xs: Dizi<tam32>) -> seçimlik<tam32>` | Kitle varyansı | Boş dizide ve sığmayan sonuçta hiç | O(n) | [test_istatistik](../../test/stdlib/test_istatistik.kem) (çağrı)
`genel işlev ist_std_sapma(xs: Dizi<tam32>) -> seçimlik<tam32>` | Kitle standart sapması | Yoksa hiç | O(n) | [test_istatistik](../../test/stdlib/test_istatistik.kem) (çağrı)

## [stdlib/json.kem](../../stdlib/json.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel çeşit JsonDeger { Bos, Mantik(mantıksal), Sayi(tam64), Ondalik(kesirli64), Metin(metin), Dizi(Dizi<JsonDeger>), Nesne(Dizi<metin>, Dizi<JsonDeger>) }` | JSON değer ağacı | Alanlar imzada | — | [json](../../tests/stdlib/ek/json.kem) (tip)
`genel işlev tirnak() -> metin` | Çift tırnak | Yok | O(1) | [test_json](../../test/stdlib/test_json.kem) (çağrı)
`genel işlev ters_bolu() -> metin` | Ters eğik çizgi | Yok | O(1) | [test_json](../../test/stdlib/test_json.kem) (çağrı)
`genel işlev yaz(d: JsonDeger) -> metin` | JSON metni üretir | Sonlu olmayan sayıda boş metin, alan dizileri eş uzunlukta olmalı | O(n²) | [test_json](../../test/stdlib/test_json.kem) (çağrı)
`genel işlev satir_sonu() -> metin` | LF baytı | Yok | O(1) | [json](../../tests/stdlib/ek/json.kem) (çağrı)
`genel işlev json_ayristir(girdi: metin) -> sonuç<JsonDeger, metin>` | Tek JSON değeri okur | hata · bozuk UTF-8, bozuk JSON, 128 kap üstü veya sayı sınırı | O(n²) | [test_json](../../test/stdlib/test_json.kem) (çağrı)
`genel işlev json_alan(d: JsonDeger, anahtar: metin) -> seçimlik<JsonDeger>` | Nesne alanı | Yoksa hiç | O(n) | [test_json](../../test/stdlib/test_json.kem) (çağrı)
`genel işlev json_indeks(d: JsonDeger, i: tam32) -> seçimlik<JsonDeger>` | Dizi öğesi | Yoksa hiç | O(1) | [test_json](../../test/stdlib/test_json.kem) (çağrı)
`genel işlev json_sayi_al(d: JsonDeger) -> seçimlik<tam64>` | Tamsayıyı açar | Yoksa hiç | O(1) | [test_json](../../test/stdlib/test_json.kem) (çağrı)
`genel işlev json_metin_al(d: JsonDeger) -> seçimlik<metin>` | Metni açar | Yoksa hiç | O(1) | [test_json](../../test/stdlib/test_json.kem) (çağrı)
`genel işlev json_uzunluk(d: JsonDeger) -> tam32` | Öğe sayısı | Geçerli ağaç ve eş uzunlukta alan dizileri | O(1) | [test_json](../../test/stdlib/test_json.kem) (çağrı)
`genel işlev json_ondalik_al(d: JsonDeger) -> seçimlik<kesirli64>` | Ondalığı açar | Yoksa hiç | O(1) | [json](../../tests/stdlib/ek/json.kem) (çağrı)

## [stdlib/karma.kem](../../stdlib/karma.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel işlev karma_normalize(x: tam32) -> tam32` | Modül aralığına indirger | Yok | O(1) | [test_karma](../../test/stdlib/test_karma.kem) (çağrı)
`genel işlev karma_modcarp(a: tam32, b: tam32) -> tam32` | Modüler çarpım | Yok | O(1) | [test_karma](../../test/stdlib/test_karma.kem) (çağrı)
`genel işlev karma_tam(x: tam32) -> tam32` | Sayı karması | Yok | O(1) | [test_karma](../../test/stdlib/test_karma.kem) (çağrı)
`genel işlev karma_dizi_tam(xs: Dizi<tam32>) -> tam32` | Polinom karması | Yok | O(n) | [test_karma](../../test/stdlib/test_karma.kem) (çağrı)
`genel işlev karma_birlestir(h1: tam32, h2: tam32) -> tam32` | Karmaları birleştirir | Yok | O(1) | [test_karma](../../test/stdlib/test_karma.kem) (çağrı)
`genel işlev karma_kova(h: tam32, kova_sayisi: tam32) -> tam32` | Kova numarası | Sıfır bölen kullanma | O(1) | [test_karma](../../test/stdlib/test_karma.kem) (çağrı)

## [stdlib/kesir.kem](../../stdlib/kesir.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel işlev kesir_gecersiz() -> Dizi<tam32>` | Geçersiz kesir üretir | İki öğe, ara değerler sığmalı. Geçersiz kesir [0,0] | O(1) | [kesir](../../tests/stdlib/ek/kesir.kem) (çağrı)
`genel işlev kesir_olustur(pay: tam32, payda: tam32) -> Dizi<tam32>` | Sadeleştirir ve işareti paya taşır | İki öğe, ara değerler sığmalı. Geçersiz kesir [0,0] | O(1) | [test_kesir](../../test/stdlib/test_kesir.kem) (çağrı)
`genel işlev kesir_pay(k: Dizi<tam32>) -> tam32` | Pay | İki öğe, ara değerler sığmalı. Geçersiz kesir [0,0] | O(1) | [test_kesir](../../test/stdlib/test_kesir.kem) (çağrı)
`genel işlev kesir_payda(k: Dizi<tam32>) -> tam32` | Payda | İki öğe, ara değerler sığmalı. Geçersiz kesir [0,0] | O(1) | [test_kesir](../../test/stdlib/test_kesir.kem) (çağrı)
`genel işlev kesir_gecerli_mi(k: Dizi<tam32>) -> mantıksal` | Kesir geçerli mi | İki öğe, ara değerler sığmalı. Geçersiz kesir [0,0] | O(1) | [kesir](../../tests/stdlib/ek/kesir.kem) (çağrı)
`genel işlev kesir_topla(a: Dizi<tam32>, b: Dizi<tam32>) -> Dizi<tam32>` | Toplar | İki öğe, ara değerler sığmalı. Geçersiz kesir [0,0] | O(1) | [test_kesir](../../test/stdlib/test_kesir.kem) (çağrı)
`genel işlev kesir_cikar(a: Dizi<tam32>, b: Dizi<tam32>) -> Dizi<tam32>` | Çıkarır | İki öğe, ara değerler sığmalı. Geçersiz kesir [0,0] | O(1) | [test_kesir](../../test/stdlib/test_kesir.kem) (çağrı)
`genel işlev kesir_carp(a: Dizi<tam32>, b: Dizi<tam32>) -> Dizi<tam32>` | Çarpar | İki öğe, ara değerler sığmalı. Geçersiz kesir [0,0] | O(1) | [test_kesir](../../test/stdlib/test_kesir.kem) (çağrı)
`genel işlev kesir_bol(a: Dizi<tam32>, b: Dizi<tam32>) -> Dizi<tam32>` | Böler | İki öğe, ara değerler sığmalı. Geçersiz kesir [0,0] | O(1) | [test_kesir](../../test/stdlib/test_kesir.kem) (çağrı)
`genel işlev kesir_neg(a: Dizi<tam32>) -> Dizi<tam32>` | İşareti çevirir | İki öğe, ara değerler sığmalı. Geçersiz kesir [0,0] | O(1) | [test_kesir](../../test/stdlib/test_kesir.kem) (çağrı)
`genel işlev kesir_ters(a: Dizi<tam32>) -> Dizi<tam32>` | Çarpma tersini alır | İki öğe, ara değerler sığmalı. Geçersiz kesir [0,0] | O(1) | [test_kesir](../../test/stdlib/test_kesir.kem) (çağrı)
`genel işlev kesir_esit_mi(a: Dizi<tam32>, b: Dizi<tam32>) -> mantıksal` | Değerler eşit mi | İki öğe, ara değerler sığmalı. Geçersiz kesir [0,0] | O(1) | [test_kesir](../../test/stdlib/test_kesir.kem) (çağrı)
`genel işlev kesir_kucuk_mu(a: Dizi<tam32>, b: Dizi<tam32>) -> mantıksal` | İlki küçük mü | İki öğe, ara değerler sığmalı. Geçersiz kesir [0,0] | O(1) | [test_kesir](../../test/stdlib/test_kesir.kem) (çağrı)
`genel işlev kesir_tam_kisim(a: Dizi<tam32>) -> tam32` | Sıfıra doğru kırpar | İki öğe, ara değerler sığmalı. Geçersiz kesir [0,0] | O(1) | [test_kesir](../../test/stdlib/test_kesir.kem) (çağrı)

## [stdlib/kilit.kem](../../stdlib/kilit.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel yapı Kilit { h: KilitTutamacı; }` | Karşılıklı dışlama | Alanlar imzada | — | [test_kilit](../../test/stdlib/test_kilit.kem) (tip)
`genel işlev olustur() -> Kilit` | Kilit oluşturur | Canlı tutamaç, silerken bekleyen olmamalı | O(1) | [test_kilit](../../test/stdlib/test_kilit.kem) (çağrı)
`genel işlev kilitle(k: Kilit, f: işlev() -> tam32) -> tam32` | İşlevi kilit altında çağırır | Canlı tutamaç, silerken bekleyen olmamalı | O(1) | [test_kilit](../../test/stdlib/test_kilit.kem) (çağrı)
`genel işlev yok_et(k: Kilit) -> tam32` | Kilidi bırakıp siler | Canlı tutamaç, silerken bekleyen olmamalı | O(1) | [test_kilit](../../test/stdlib/test_kilit.kem) (çağrı)

## [stdlib/kripto/anahtar.kem](../../stdlib/kripto/anahtar.kem)

Dışa açık bildirim yok.

## [stdlib/kripto/blake3.kem](../../stdlib/kripto/blake3.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel işlev blake3_bayt(veri: Dizi<sabitsüre<dtam8>>, n: tam32) -> Dizi<sabitsüre<dtam32>>` | BLAKE3 özeti, ilk n bayt, sekiz küçük uçlu sözcük | Boylar dizilere sığmalı | O(n) | [test_kripto_kosum](../../test/stdlib/test_kripto_kosum.kem) (çağrı)

## [stdlib/kripto/cekirdek/sifre_cekirdek.kem](../../stdlib/kripto/cekirdek/sifre_cekirdek.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel işlev _sifre_rotl_u32(x: sabitsüre<dtam32>, n: tam32) -> sabitsüre<dtam32>` | 32 bit döndürme | Kaydırma 1…31 dışında panik | O(1) | [test_kripto](../../test/stdlib/test_kripto.kem) (çağrı)
`genel işlev chacha20_qr( state: Dizi<sabitsüre<dtam32>>, a_idx: tam32, b_idx: tam32, c_idx: tam32, d_idx: tam32 ) -> tam32` | Çeyrek tur | Geçerli blok ve indis gerekir | O(1) | [test_kripto](../../test/stdlib/test_kripto.kem) (çağrı)
`genel işlev chacha20_cekirdek(state: Dizi<sabitsüre<dtam32>>) -> tam32` | Blok turları | Geçerli blok ve indis gerekir | O(1) | [test_kripto](../../test/stdlib/test_kripto.kem) (çağrı)
`genel işlev chacha20_blok( key: Dizi<sabitsüre<dtam32>>, counter: dtam32, nonce: Dizi<sabitsüre<dtam32>>, keystream: Dizi<sabitsüre<dtam32>> ) -> tam32` | Akış bloğu | Geçerli blok ve indis gerekir | O(1) | [test_kripto](../../test/stdlib/test_kripto.kem) (çağrı)
`genel işlev chacha20_xor_blok( keystream: Dizi<sabitsüre<dtam32>>, metin: Dizi<sabitsüre<dtam32>>, cikti: Dizi<sabitsüre<dtam32>>, n: tam32 ) -> tam32` | Blok XOR | Geçerli blok ve indis gerekir | O(1) | [test_kripto](../../test/stdlib/test_kripto.kem) (çağrı)
`genel işlev poly1305_r_clamp(r: Dizi<sabitsüre<dtam8>>) -> tam32` | r maskesi | Geçerli blok ve indis gerekir | O(1) | [test_kripto](../../test/stdlib/test_kripto.kem) (çağrı)
`genel işlev sifre_sifir32(n: tam32) -> Dizi<sabitsüre<dtam32>>` | Sıfır sözcük dizisi | Geçerli blok ve indis gerekir | O(n) | [kripto](../../tests/stdlib/ek/kripto.kem) (çağrı)
`genel işlev sifre_le32(b: Dizi<sabitsüre<dtam8>>, bas: tam32) -> sabitsüre<dtam32>` | Küçük uçlu sözcük | Geçerli blok ve indis gerekir | O(1) | [kripto](../../tests/stdlib/ek/kripto.kem) (çağrı)
`genel işlev poly1305_blok_birikim(h: Dizi<sabitsüre<dtam32>>, r: Dizi<sabitsüre<dtam32>>, blok: Dizi<sabitsüre<dtam32>>) -> tam32` | Blok biriktirir | Geçerli blok ve indis gerekir | O(1) | [test_kripto](../../test/stdlib/test_kripto.kem) (çağrı)
`genel işlev poly1305_etiket(anahtar: Dizi<sabitsüre<dtam32>>, veri: Dizi<sabitsüre<dtam8>>) -> Dizi<sabitsüre<dtam32>>` | İleti etiketi | Kısa anahtarda boş dizi | O(n) | [kripto](../../tests/stdlib/ek/kripto.kem) (çağrı)
`genel işlev poly1305_esitlik(a: Dizi<sabitsüre<dtam32>>, b: Dizi<sabitsüre<dtam32>>) -> sabitsüre<dtam32>` | Etiket eşitliği | Geçerli blok ve indis gerekir | O(1) | [kripto](../../tests/stdlib/ek/kripto.kem) (çağrı)
`genel işlev chacha20_akis(anahtar: Dizi<sabitsüre<dtam32>>, nonce: Dizi<sabitsüre<dtam32>>, sayac: dtam32, girdi: Dizi<sabitsüre<dtam8>>, cikti: Dizi<sabitsüre<dtam8>>) -> tam32` | Bayt akışını uygular | Geçersiz boy veya işlem hatasında −1 | O(n) | [kripto](../../tests/stdlib/ek/kripto.kem) (çağrı)
`genel işlev aead_chacha20_poly1305_bayt_sifrele(anahtar: Dizi<sabitsüre<dtam32>>, nonce: Dizi<sabitsüre<dtam32>>, aad: Dizi<sabitsüre<dtam8>>, acik: Dizi<sabitsüre<dtam8>>, sifreli: Dizi<sabitsüre<dtam8>>, etiket: Dizi<sabitsüre<dtam32>>) -> tam32` | Baytları mühürler | Geçersiz boy veya işlem hatasında −1 | O(n) | [kripto](../../tests/stdlib/ek/kripto.kem) (çağrı)
`genel işlev aead_chacha20_poly1305_bayt_ac(anahtar: Dizi<sabitsüre<dtam32>>, nonce: Dizi<sabitsüre<dtam32>>, aad: Dizi<sabitsüre<dtam8>>, sifreli: Dizi<sabitsüre<dtam8>>, etiket: Dizi<sabitsüre<dtam32>>, acik: Dizi<sabitsüre<dtam8>>) -> tam32` | Etiketi denetleyip açar | Geçersiz boy veya işlem hatasında −1 | O(n) | [kripto](../../tests/stdlib/ek/kripto.kem) (çağrı)
`genel işlev sifre_sozcuk_sinir(d: Dizi<sabitsüre<dtam32>>, n: tam32) -> mantıksal` | Sözcük sınır denetimi | Geçerli blok ve indis gerekir | O(1) | [kripto](../../tests/stdlib/ek/kripto.kem) (çağrı)
`genel işlev sifre_baytlara(d: Dizi<sabitsüre<dtam32>>, n: tam32) -> Dizi<sabitsüre<dtam8>>` | Sözcükleri baytlara ayırır | Geçerli blok ve indis gerekir | O(n) | [kripto](../../tests/stdlib/ek/kripto.kem) (çağrı)
`genel işlev aead_chacha20_poly1305_sifrele(key: Dizi<sabitsüre<dtam32>>, nonce: Dizi<sabitsüre<dtam32>>, aad: Dizi<sabitsüre<dtam32>>, aad_uzunluk: tam32, plaintext: Dizi<sabitsüre<dtam32>>, plaintext_uzunluk: tam32, ciphertext: Dizi<sabitsüre<dtam32>>, tag: Dizi<sabitsüre<dtam32>>) -> tam32` | Sözcükleri mühürler | Geçersiz boy veya işlem hatasında −1 | O(n) | [test_kripto](../../test/stdlib/test_kripto.kem) (çağrı)

## [stdlib/kripto/drbg_chacha20.kem](../../stdlib/kripto/drbg_chacha20.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel yapı RastgeleAygit { akim: işlev(Dizi<sabitsüre<dtam32>>,dtam32,Dizi<sabitsüre<dtam32>>,Dizi<sabitsüre<dtam32>>) -> tam32; anahtar: Dizi<sabitsüre<dtam32>>; nonce: Dizi<sabitsüre<dtam32>>; onceki: Dizi<sabitsüre<dtam32>>; sayac: dtam32; saglikli: mantıksal; onceki_var: mantıksal; }` | Üretici durumu | Alanlar imzada | — | [kripto](../../tests/stdlib/ek/kripto.kem) (rastgele_aygit_ac)
`genel işlev rastgele_aygit_ac(tohum: Dizi<sabitsüre<dtam8>>, ozet: işlev(Dizi<sabitsüre<dtam8>>,tam32) -> Dizi<sabitsüre<dtam32>>, akim: işlev(Dizi<sabitsüre<dtam32>>,dtam32,Dizi<sabitsüre<dtam32>>,Dizi<sabitsüre<dtam32>>) -> tam32) -> sonuç<RastgeleAygit,metin>` | Tohumdan üretici kurar | hata · Tohum 32…4096, istek 1…4096, sağlık denetimi | O(n) | [kripto](../../tests/stdlib/ek/kripto.kem) (çağrı)
`genel işlev rastgele_aygit_oku(d: &değişken RastgeleAygit,n: tam32) -> sonuç<Dizi<sabitsüre<dtam8>>,metin>` | Bayt üretip durumu ilerletir | hata · Tohum 32…4096, istek 1…4096, sağlık denetimi | O(n) | [kripto](../../tests/stdlib/ek/kripto.kem) (çağrı)

## [stdlib/kripto/egri25519.kem](../../stdlib/kripto/egri25519.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel işlev x25519(skaler: Dizi<sabitsüre<dtam8>>,u: Dizi<sabitsüre<dtam8>>) -> sonuç<Dizi<sabitsüre<dtam8>>,metin>` | Ortak değer | hata · Geçersiz boy veya değer | O(n) | [kripto](../../tests/stdlib/ek/kripto.kem) (çağrı)
`genel işlev ed25519_acik_anahtar(ozetle: işlev(Dizi<sabitsüre<dtam8>>) -> Dizi<sabitsüre<dtam8>>, tohum: Dizi<sabitsüre<dtam8>>) -> sonuç<Dizi<sabitsüre<dtam8>>,metin>` | Açık anahtar | hata · Geçersiz boy veya değer | O(n) | [kripto](../../tests/stdlib/ek/kripto.kem) (çağrı)
`genel işlev ed25519_imzala(ozetle: işlev(Dizi<sabitsüre<dtam8>>) -> Dizi<sabitsüre<dtam8>>, tohum: Dizi<sabitsüre<dtam8>>,mesaj: Dizi<sabitsüre<dtam8>>) -> sonuç<Dizi<sabitsüre<dtam8>>,metin>` | İmzalar | hata · Geçersiz boy veya değer | O(n) | [kripto](../../tests/stdlib/ek/kripto.kem) (çağrı)
`genel işlev ed25519_dogrula(ozetle: işlev(Dizi<sabitsüre<dtam8>>) -> Dizi<sabitsüre<dtam8>>, acik: Dizi<sabitsüre<dtam8>>,mesaj: Dizi<sabitsüre<dtam8>>,imza: Dizi<sabitsüre<dtam8>>) -> mantıksal` | İmzayı doğrular | Geçersiz boy veya değer | O(n) | [kripto](../../tests/stdlib/ek/kripto.kem) (çağrı)

## [stdlib/kripto/hkdf_sha256.kem](../../stdlib/kripto/hkdf_sha256.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel işlev hkdf_sha256_cikar(tuz: Dizi<sabitsüre<dtam8>>, girdi: Dizi<sabitsüre<dtam8>>) -> Dizi<sabitsüre<dtam8>>` | Ara anahtar üretir | İkinci adımda PRK ≥ 32, çıktı 0…8160 | O(n) | [kripto](../../tests/stdlib/ek/kripto.kem) (çağrı)
`genel işlev hkdf_sha256_genislet(prk: Dizi<sabitsüre<dtam8>>, bilgi: Dizi<sabitsüre<dtam8>>, n: tam32) -> sonuç<Dizi<sabitsüre<dtam8>>, metin>` | Çıktı anahtarı üretir | hata · İkinci adımda PRK ≥ 32, çıktı 0…8160 | O(n) | [kripto](../../tests/stdlib/ek/kripto.kem) (çağrı)

## [stdlib/kripto/karma.kem](../../stdlib/kripto/karma.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel yapı Sha256 { zincir: Sha256Zincir; blok: Dizi<sabitsüre<dtam32>>; boy: tam64; }` | Parçalı özetin durumu | Yok | O(1) | [kripto](../../tests/stdlib/ek/kripto.kem) (tip)
`genel işlev sha256_yeni() -> Sha256` | Boş özet durumu | Yok | O(1) | [kripto](../../tests/stdlib/ek/kripto.kem) (çağrı)
`genel işlev sha256_ekle(c: &değişken Sha256, veri: Dizi<sabitsüre<dtam8>>, bas: tam32, n: tam32)` | Gizli bayt aralığını özete katar | Aralık diziye sığmalı | O(n) | [kripto](../../tests/stdlib/ek/kripto.kem) (çağrı)
`genel işlev sha256_ekle_acik(c: &değişken Sha256, veri: Dizi<dtam8>, bas: tam32, n: tam32)` | Açık bayt aralığını özete katar | Aralık diziye sığmalı | O(n) | [kripto](../../tests/stdlib/ek/kripto.kem) (çağrı)
`genel işlev sha256_bitir(c: &değişken Sha256) -> Dizi<sabitsüre<dtam32>>` | Dolguyu yazar, özeti verir | Bitirilen durum yeniden kullanılmaz | O(1) | [kripto](../../tests/stdlib/ek/kripto.kem) (çağrı)
`genel işlev sha256_bayt(veri: Dizi<sabitsüre<dtam8>>, n: tam32) -> Dizi<sabitsüre<dtam32>>` | SHA-256 özeti | Boylar dizilere sığmalı | O(n) | [test_kripto_kosum](../../test/stdlib/test_kripto_kosum.kem) (çağrı)
`genel yapı HmacSha256 { durum: Dizi<sabitsüre<dtam32>>; }` | Anahtarı işlenmiş HMAC durumu | Yok | O(1) | [kripto](../../tests/stdlib/ek/kripto.kem) (tip)
`genel işlev hmac_sha256_bos() -> HmacSha256` | Kurulmamış HMAC durumu | Kurulmadan kullanılmaz | O(1) | [kripto](../../tests/stdlib/ek/kripto.kem) (çağrı)
`genel işlev hmac_sha256_kur(anahtar: Dizi<sabitsüre<dtam8>>, an: tam32) -> HmacSha256` | Anahtarı HMAC durumuna işler | Boy diziye sığmalı | O(n) | [kripto](../../tests/stdlib/ek/kripto.kem) (çağrı)
`genel işlev hmac_sha256_sil(h: &HmacSha256)` | HMAC durumunu sıfırlar | Yok | O(1) | [kripto](../../tests/stdlib/ek/kripto.kem) (çağrı)
`genel işlev hmac_sha256_basla(h: &HmacSha256, c: &değişken Sha256)` | Yeni açılan özeti iletinin başına getirir | Durum kurulmuş, özet yeni açılmış olmalı | O(1) | [kripto](../../tests/stdlib/ek/kripto.kem) (çağrı)
`genel işlev hmac_sha256_bitir(h: &HmacSha256, c: &değişken Sha256) -> Dizi<sabitsüre<dtam32>>` | İletinin etiketini verir | Durum kurulmuş olmalı | O(1) | [kripto](../../tests/stdlib/ek/kripto.kem) (çağrı)
`genel işlev hmac_sha256( anahtar: Dizi<sabitsüre<dtam8>>, an: tam32, mesaj: Dizi<sabitsüre<dtam8>>, mn: tam32 ) -> Dizi<sabitsüre<dtam32>>` | HMAC-SHA256 etiketi | Boylar dizilere sığmalı | O(n) | [test_kripto_kosum](../../test/stdlib/test_kripto_kosum.kem) (çağrı)

## [stdlib/kripto/rastgele.kem](../../stdlib/kripto/rastgele.kem)

Dışa açık bildirim yok.

## [stdlib/kripto/sha384.kem](../../stdlib/kripto/sha384.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel işlev sha384_ozet(veri: Dizi<sabitsüre<dtam8>>) -> Dizi<sabitsüre<dtam8>>` | SHA-384 özeti | Yok | O(n) | [kripto](../../tests/stdlib/ek/kripto.kem) (çağrı)

## [stdlib/kripto/sha512.kem](../../stdlib/kripto/sha512.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel işlev sha512_ozet(veri: Dizi<sabitsüre<dtam8>>) -> Dizi<sabitsüre<dtam8>>` | SHA-512 özeti | Yok | O(n) | [kripto](../../tests/stdlib/ek/kripto.kem) (çağrı)
`genel işlev hmac_sha512(anahtar: Dizi<sabitsüre<dtam8>>,mesaj: Dizi<sabitsüre<dtam8>>) -> Dizi<sabitsüre<dtam8>>` | HMAC-SHA512 etiketi | Yok | O(n) | [kripto](../../tests/stdlib/ek/kripto.kem) (çağrı)

## [stdlib/kripto/sifre.kem](../../stdlib/kripto/sifre.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel işlev chacha20_blok( key: Dizi<sabitsüre<dtam32>>, counter: dtam32, nonce: Dizi<sabitsüre<dtam32>>, keystream: Dizi<sabitsüre<dtam32>> ) -> tam32` | Akış bloğu | Geçerli blok ve indis gerekir | O(1) | [test_kripto](../../test/stdlib/test_kripto.kem) (çağrı)
`genel işlev poly1305_r_clamp(r: Dizi<sabitsüre<dtam8>>) -> tam32` | r maskesi | Geçerli blok ve indis gerekir | O(1) | [test_kripto](../../test/stdlib/test_kripto.kem) (çağrı)
`genel işlev sifre_le32(b: Dizi<sabitsüre<dtam8>>, bas: tam32) -> sabitsüre<dtam32>` | Küçük uçlu sözcük | Geçerli blok ve indis gerekir | O(1) | [kripto](../../tests/stdlib/ek/kripto.kem) (çağrı)
`genel işlev poly1305_blok_birikim(h: Dizi<sabitsüre<dtam32>>, r: Dizi<sabitsüre<dtam32>>, blok: Dizi<sabitsüre<dtam32>>) -> tam32` | Blok biriktirir | Geçerli blok ve indis gerekir | O(1) | [test_kripto](../../test/stdlib/test_kripto.kem) (çağrı)
`genel işlev poly1305_etiket(anahtar: Dizi<sabitsüre<dtam32>>, veri: Dizi<sabitsüre<dtam8>>) -> Dizi<sabitsüre<dtam32>>` | İleti etiketi | Kısa anahtarda boş dizi | O(n) | [kripto](../../tests/stdlib/ek/kripto.kem) (çağrı)
`genel işlev poly1305_esit(a: Dizi<sabitsüre<dtam32>>, b: Dizi<sabitsüre<dtam32>>) -> sabitsüre<mantıksal>` | Etiket eşitliği | Geçerli blok ve indis gerekir | O(1) | [kripto](../../tests/stdlib/ek/kripto.kem) (çağrı)
`genel işlev chacha20_akis(anahtar: Dizi<sabitsüre<dtam32>>, nonce: Dizi<sabitsüre<dtam32>>, sayac: dtam32, girdi: Dizi<sabitsüre<dtam8>>, cikti: Dizi<sabitsüre<dtam8>>) -> tam32` | Bayt akışını uygular | Geçersiz boy veya işlem hatasında −1 | O(n) | [kripto](../../tests/stdlib/ek/kripto.kem) (çağrı)
`genel işlev aead_chacha20_poly1305_bayt_sifrele(anahtar: Dizi<sabitsüre<dtam32>>, nonce: Dizi<sabitsüre<dtam32>>, aad: Dizi<sabitsüre<dtam8>>, acik: Dizi<sabitsüre<dtam8>>, sifreli: Dizi<sabitsüre<dtam8>>, etiket: Dizi<sabitsüre<dtam32>>) -> tam32` | Baytları mühürler | Geçersiz boy veya işlem hatasında −1 | O(n) | [kripto](../../tests/stdlib/ek/kripto.kem) (çağrı)
`genel işlev aead_chacha20_poly1305_bayt_dogrula(anahtar: Dizi<sabitsüre<dtam32>>, nonce: Dizi<sabitsüre<dtam32>>, aad: Dizi<sabitsüre<dtam8>>, sifreli: Dizi<sabitsüre<dtam8>>, etiket: Dizi<sabitsüre<dtam32>>, acik: Dizi<sabitsüre<dtam8>>) -> sabitsüre<mantıksal>` | Etiketi denetleyip açar | Geçersiz etiket veya boyda yanlış | O(n) | [kripto](../../tests/stdlib/ek/kripto.kem) (çağrı)
`genel işlev aead_chacha20_poly1305_sifrele(key: Dizi<sabitsüre<dtam32>>, nonce: Dizi<sabitsüre<dtam32>>, aad: Dizi<sabitsüre<dtam32>>, aad_uzunluk: tam32, plaintext: Dizi<sabitsüre<dtam32>>, plaintext_uzunluk: tam32, ciphertext: Dizi<sabitsüre<dtam32>>, tag: Dizi<sabitsüre<dtam32>>) -> tam32` | Sözcükleri mühürler | Geçersiz boy veya işlem hatasında −1 | O(n) | [test_kripto](../../test/stdlib/test_kripto.kem) (çağrı)
`genel işlev aead_chacha20_poly1305_dogrula(key: Dizi<sabitsüre<dtam32>>, nonce: Dizi<sabitsüre<dtam32>>, aad: Dizi<sabitsüre<dtam32>>, aad_uzunluk: tam32, ciphertext: Dizi<sabitsüre<dtam32>>, ciphertext_uzunluk: tam32, beklenen_tag: Dizi<sabitsüre<dtam32>>, plaintext: Dizi<sabitsüre<dtam32>>) -> sabitsüre<mantıksal>` | Sözcükleri doğrulayıp açar | Geçersiz etiket veya boyda yanlış | O(n) | [test_kripto](../../test/stdlib/test_kripto.kem) (çağrı)

## [stdlib/kripto.kem](../../stdlib/kripto.kem)

Dışa açık bildirim yok.

## [stdlib/kuyruk.kem](../../stdlib/kuyruk.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel işlev kuyruk_olustur_tam() -> Dizi<tam32>` | Tamsayı kuyruğu | Yok | O(1) | [test_kuyruk](../../test/stdlib/test_kuyruk.kem) (çağrı)
`genel işlev kuyruk_olustur_metin() -> Dizi<metin>` | Metin kuyruğu | Yok | O(1) | [test_kuyruk](../../test/stdlib/test_kuyruk.kem) (çağrı)
`genel işlev kuyruk_boyut<T>(k: Dizi<T>) -> tam32` | Öğe sayısı | Yok | O(1) | [test_kuyruk](../../test/stdlib/test_kuyruk.kem) (çağrı)
`genel işlev kuyruk_bos_mu<T>(k: Dizi<T>) -> mantıksal` | Kuyruk boş mu | Yok | O(1) | [test_kuyruk](../../test/stdlib/test_kuyruk.kem) (çağrı)
`genel işlev kuyruk_on<T>(k: Dizi<T>) -> seçimlik<T>` | İlk öğe | Yoksa hiç | O(1) | [test_kuyruk](../../test/stdlib/test_kuyruk.kem) (çağrı)
`genel işlev kuyruk_ekle<T>(k: Dizi<T>, x: T) -> Dizi<T>` | Sona ekler | Yok | O(1) | [test_kuyruk](../../test/stdlib/test_kuyruk.kem) (çağrı)
`genel işlev kuyruk_cikar<T>(k: Dizi<T>) -> Dizi<T>` | Başsız kopya | Yok | O(n) | [test_kuyruk](../../test/stdlib/test_kuyruk.kem) (çağrı)

## [stdlib/matris.kem](../../stdlib/matris.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel işlev mat_eleman_sayisi(m: Dizi<tam32>) -> tam32` | Öğe sayısı | — | O(1) | [test_matris](../../test/stdlib/test_matris.kem) (çağrı)
`genel işlev mat_gecerli_mi(m: Dizi<tam32>, satir: tam32, sutun: tam32) -> mantıksal` | Boyut denetimi | Eksi boyutta yanlış | O(1) | [test_matris](../../test/stdlib/test_matris.kem) (çağrı)
`genel işlev mat_al(m: Dizi<tam32>, sutun: tam32, i: tam32, j: tam32) -> tam32` | Hücre okur | Sütun dizinin boyunu bölmüyorsa ya da konum dışarıdaysa panik | O(1) | [test_matris](../../test/stdlib/test_matris.kem) (çağrı)
`genel işlev mat_yaz(m: Dizi<tam32>, sutun: tam32, i: tam32, j: tam32, deger: tam32) -> Dizi<tam32>` | Hücre yazar | Sütun dizinin boyunu bölmüyorsa ya da konum dışarıdaysa panik | O(1) | [test_matris](../../test/stdlib/test_matris.kem) (çağrı)
`genel işlev mat_olustur(satir: tam32, sutun: tam32, deger: tam32) -> Dizi<tam32>` | Matris kurar | Eksi ya da sığmayan boyut panik | O(n) | [test_matris](../../test/stdlib/test_matris.kem) (çağrı)
`genel işlev mat_birim(n: tam32) -> Dizi<tam32>` | Birim matris | Eksi ya da sığmayan boyut panik | O(n²) | [test_matris](../../test/stdlib/test_matris.kem) (çağrı)
`genel işlev mat_topla(a: Dizi<tam32>, b: Dizi<tam32>) -> Dizi<tam32>` | Elemanları toplar | Boylar farklıysa ya da eleman sığmıyorsa panik | O(n) | [test_matris](../../test/stdlib/test_matris.kem) (çağrı)
`genel işlev mat_skaler_carp(m: Dizi<tam32>, k: tam32) -> Dizi<tam32>` | Skalerle çarpar | Eleman sığmıyorsa panik | O(n) | [test_matris](../../test/stdlib/test_matris.kem) (çağrı)
`genel işlev mat_carp(a: Dizi<tam32>, b: Dizi<tam32>, m: tam32, n: tam32, p: tam32) -> Dizi<tam32>` | Matris çarpımı | Boyutlar dizilere uymuyorsa ya da eleman sığmıyorsa panik | O(m·n·p) | [test_matris](../../test/stdlib/test_matris.kem) (çağrı)
`genel işlev mat_transpoze(m: Dizi<tam32>, satir: tam32, sutun: tam32) -> Dizi<tam32>` | Satır ve sütunları değiştirir | Boyutlar diziye uymuyorsa panik | O(n) | [test_matris](../../test/stdlib/test_matris.kem) (çağrı)
`genel işlev mat_iz(m: Dizi<tam32>, n: tam32) -> tam32` | Köşegen toplamı | Dizi n x n değilse ya da sonuç sığmıyorsa panik | O(n) | [test_matris](../../test/stdlib/test_matris.kem) (çağrı)

## [stdlib/metin.kem](../../stdlib/metin.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel işlev esit_mi(a: metin, b: metin) -> mantıksal` | İçerik eşitliği | UTF-8 gerekir, bayt kesiti karakteri bölebilir | O(n) | [test_metin](../../test/stdlib/test_metin.kem) (çağrı)
`genel işlev farkli_mi(a: metin, b: metin) -> mantıksal` | İçerik farklılığı | UTF-8 gerekir, bayt kesiti karakteri bölebilir | O(n) | [test_metin](../../test/stdlib/test_metin.kem) (çağrı)
`genel işlev bos_mu(s: metin) -> mantıksal` | Boş mu | UTF-8 gerekir, bayt kesiti karakteri bölebilir | O(1) | [test_metin](../../test/stdlib/test_metin.kem) (çağrı)
`genel işlev dolu_mu(s: metin) -> mantıksal` | Dolu mu | UTF-8 gerekir, bayt kesiti karakteri bölebilir | O(1) | [test_metin](../../test/stdlib/test_metin.kem) (çağrı)
`genel işlev sarmala(s: metin) -> seçimlik<metin>` | Seçimlik metne sarar | Yoksa hiç | O(1) | [test_metin](../../test/stdlib/test_metin.kem) (çağrı)
`genel işlev uzunluk(s: metin) -> tam32` | Bayt uzunluğu | UTF-8 gerekir, bayt kesiti karakteri bölebilir | O(n) | [test_metin](../../test/stdlib/test_metin.kem) (çağrı)
`genel işlev birlestir(a: metin, b: metin) -> metin` | Uç uca ekler | UTF-8 gerekir, bayt kesiti karakteri bölebilir | O(n) | [test_metin](../../test/stdlib/test_metin.kem) (çağrı)
`genel işlev birlestir_uc(a: metin, b: metin, c: metin) -> metin` | Üç parçayı ekler | UTF-8 gerekir, bayt kesiti karakteri bölebilir | O(n) | [test_metin](../../test/stdlib/test_metin.kem) (çağrı)
`genel işlev kes(s: metin, baslangic: tam32, uzunluk: tam32) -> metin` | Bayt kesiti | UTF-8 gerekir, bayt kesiti karakteri bölebilir | O(n) | [test_metin](../../test/stdlib/test_metin.kem) (çağrı)
`genel işlev bol(s: metin, ayirac: karakter) -> Dizi<metin>` | Karakterden böler | Tek baytlı ayraç kullan, çok baytlı metin için bol_metin | O(n²) | [metin](../../tests/stdlib/ek/metin.kem) (çağrı)
`genel işlev kucukharf(s: metin) -> metin` | Küçük harfe çevirir | UTF-8 gerekir, bayt kesiti karakteri bölebilir | O(n) | [metin](../../tests/stdlib/ek/metin.kem) (çağrı)
`genel işlev buyukharf(s: metin) -> metin` | Büyük harfe çevirir | UTF-8 gerekir, bayt kesiti karakteri bölebilir | O(n) | [metin](../../tests/stdlib/ek/metin.kem) (çağrı)
`genel işlev icerir(s: metin, alt: metin) -> mantıksal` | Altdizgi içeriyor mu | UTF-8 gerekir, bayt kesiti karakteri bölebilir | O(n·m) | [test_metin](../../test/stdlib/test_metin.kem) (çağrı)
`genel işlev baslar_ile(s: metin, prefix: metin) -> mantıksal` | Önek sınar | UTF-8 gerekir, bayt kesiti karakteri bölebilir | O(n) | [test_metin](../../test/stdlib/test_metin.kem) (çağrı)
`genel işlev biter_ile(s: metin, sufiks: metin) -> mantıksal` | Sonek sınar | UTF-8 gerekir, bayt kesiti karakteri bölebilir | O(n) | [test_metin](../../test/stdlib/test_metin.kem) (çağrı)
`genel işlev kirp(s: metin) -> metin` | Kenar boşluklarını siler | UTF-8 gerekir, bayt kesiti karakteri bölebilir | O(n) | [test_metin](../../test/stdlib/test_metin.kem) (çağrı)
`genel işlev yer_degistir(s: metin, hedef: metin, yeni: metin) -> metin` | Eşleşmeleri değiştirir | UTF-8 gerekir, bayt kesiti karakteri bölebilir | O(n·m) | [test_metin](../../test/stdlib/test_metin.kem) (çağrı)
`genel işlev tekrarla(s: metin, n: tam32) -> metin` | Art arda yazar | UTF-8 gerekir, bayt kesiti karakteri bölebilir | O(n·k) | [metin](../../tests/stdlib/ek/metin.kem) (çağrı)
`genel işlev cp_bayt_sayisi(lead: tam32) -> tam32` | Baş baytın kod genişliği | UTF-8 gerekir, bayt kesiti karakteri bölebilir | O(1) | [test_metin](../../test/stdlib/test_metin.kem) (çağrı)
`genel işlev karakter_sayisi(s: metin) -> tam32` | Kod noktalarını sayar | UTF-8 gerekir, bayt kesiti karakteri bölebilir | O(n²) | [test_metin](../../test/stdlib/test_metin.kem) (çağrı)
`genel işlev yansit(s: metin) -> metin` | Karakterleri ters dizer | UTF-8 gerekir, bayt kesiti karakteri bölebilir | O(n²) | [test_metin](../../test/stdlib/test_metin.kem) (çağrı)
`genel işlev bol_metin(s: metin, ayrac: metin) -> Dizi<metin>` | Ayraçtan böler | UTF-8 gerekir, bayt kesiti karakteri bölebilir | O(n²) | [test_metin](../../test/stdlib/test_metin.kem) (çağrı)
`genel işlev birlestir_liste(parcalar: Dizi<metin>, ayrac: metin) -> metin` | Ayraçla birleştirir | UTF-8 gerekir, bayt kesiti karakteri bölebilir | O(parça sayısı + çıktı boyu) | [metin](../../tests/stdlib/ek/metin.kem) (çağrı)
`genel işlev indeks(s: metin, alt: metin) -> seçimlik<tam32>` | İlk bayt konumu | Yoksa hiç | O(n²) | [test_metin](../../test/stdlib/test_metin.kem) (çağrı)
`genel işlev say(s: metin, alt: metin) -> tam32` | Oluşumları sayar | UTF-8 gerekir, bayt kesiti karakteri bölebilir | O(n²) | [test_metin](../../test/stdlib/test_metin.kem) (çağrı)
`genel işlev on_ek_kaldir(s: metin, on: metin) -> metin` | Öneki çıkarır | UTF-8 gerekir, bayt kesiti karakteri bölebilir | O(n) | [test_metin](../../test/stdlib/test_metin.kem) (çağrı)
`genel işlev son_ek_kaldir(s: metin, son: metin) -> metin` | Soneki çıkarır | UTF-8 gerekir, bayt kesiti karakteri bölebilir | O(n) | [test_metin](../../test/stdlib/test_metin.kem) (çağrı)
`genel işlev doldur_sol(s: metin, hedef_uz: tam32, dolgu: metin) -> metin` | Soldan tamamlar | UTF-8 gerekir, bayt kesiti karakteri bölebilir | O(n²) | [test_metin](../../test/stdlib/test_metin.kem) (çağrı)
`genel işlev doldur_sag(s: metin, hedef_uz: tam32, dolgu: metin) -> metin` | Sağdan tamamlar | UTF-8 gerekir, bayt kesiti karakteri bölebilir | O(n²) | [test_metin](../../test/stdlib/test_metin.kem) (çağrı)
`genel işlev basharf_buyut(s: metin) -> metin` | İlk harfi büyütür | UTF-8 gerekir, bayt kesiti karakteri bölebilir | O(n) | [test_metin](../../test/stdlib/test_metin.kem) (çağrı)
`genel işlev bul_tum(s: metin, alt: metin) -> Dizi<tam32>` | Konumları toplar | UTF-8 gerekir, bayt kesiti karakteri bölebilir | O(n²) | [test_metin](../../test/stdlib/test_metin.kem) (çağrı)
`genel işlev degistir_ilk(s: metin, hedef: metin, yeni: metin) -> metin` | İlk oluşumu değiştirir | UTF-8 gerekir, bayt kesiti karakteri bölebilir | O(n²) | [test_metin](../../test/stdlib/test_metin.kem) (çağrı)
`genel işlev kes_arasi(s: metin, bas: metin, son: metin) -> seçimlik<metin>` | İki sınırın arasını alır | Yoksa hiç | O(n²) | [test_metin](../../test/stdlib/test_metin.kem) (çağrı)
`genel işlev sadece_rakam_mi(s: metin) -> mantıksal` | Yalnız rakam mı | UTF-8 gerekir, bayt kesiti karakteri bölebilir | O(n²) | [test_metin](../../test/stdlib/test_metin.kem) (çağrı)
`genel işlev sadece_harf_mi(s: metin) -> mantıksal` | Yalnız harf mi | UTF-8 gerekir, bayt kesiti karakteri bölebilir | O(n²) | [test_metin](../../test/stdlib/test_metin.kem) (çağrı)
`genel işlev son_indeks(s: metin, alt: metin) -> seçimlik<tam32>` | Son bayt konumu | Yoksa hiç | O(n²) | [test_metin](../../test/stdlib/test_metin.kem) (çağrı)
`genel işlev kirp_sol(s: metin) -> metin` | Sol boşluğu atar | UTF-8 gerekir, bayt kesiti karakteri bölebilir | O(n²) | [test_metin](../../test/stdlib/test_metin.kem) (çağrı)
`genel işlev kirp_sag(s: metin) -> metin` | Sağ boşluğu atar | UTF-8 gerekir, bayt kesiti karakteri bölebilir | O(n²) | [test_metin](../../test/stdlib/test_metin.kem) (çağrı)
`genel işlev sozluk_karsilastir(a: metin, b: metin) -> tam32` | Bayt sırasıyla karşılaştırır | UTF-8 gerekir, bayt kesiti karakteri bölebilir | O(n²) | [test_metin](../../test/stdlib/test_metin.kem) (çağrı)
`genel işlev kod_noktalari(s: metin) -> Dizi<tam32>` | Kod noktalarını açar | UTF-8 gerekir, bayt kesiti karakteri bölebilir | O(n²) | [test_metin](../../test/stdlib/test_metin.kem) (çağrı)

## [stdlib/obek.kem](../../stdlib/obek.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel işlev obek_boyut<T>(o: Dizi<T>) -> tam32` | Öğe sayısı | Karşılaştırılabilir öğeler | O(1) | [test_obek](../../test/stdlib/test_obek.kem) (çağrı)
`genel işlev obek_bos_mu<T>(o: Dizi<T>) -> mantıksal` | Boş mu | Karşılaştırılabilir öğeler | O(1) | [test_obek](../../test/stdlib/test_obek.kem) (çağrı)
`genel işlev obek_gecerli_mi<T>(o: Dizi<T>) -> mantıksal` | Ebeveyn sırası geçerli mi | Karşılaştırılabilir öğeler | O(n) | [test_obek](../../test/stdlib/test_obek.kem) (çağrı)
`genel işlev obek_tepe<T>(o: Dizi<T>) -> seçimlik<T>` | En küçük | Yoksa hiç | O(1) | [test_obek](../../test/stdlib/test_obek.kem) (çağrı)
`genel işlev obek_ekle<T>(o: Dizi<T>, x: T) -> Dizi<T>` | Ekleyip yukarı eler | Karşılaştırılabilir öğeler | O(log n) | [test_obek](../../test/stdlib/test_obek.kem) (çağrı)
`genel işlev obek_kur<T>(xs: Dizi<T>) -> Dizi<T>` | Alttan öbek kurar | Karşılaştırılabilir öğeler | O(n) | [test_obek](../../test/stdlib/test_obek.kem) (çağrı)
`genel işlev obek_cek<T>(o: Dizi<T>) -> Dizi<T>` | Kökü çıkarıp aşağı eler | Karşılaştırılabilir öğeler | O(n) | [test_obek](../../test/stdlib/test_obek.kem) (çağrı)

## [stdlib/opsiyonel.kem](../../stdlib/opsiyonel.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel işlev var_mi<T>(opt: seçimlik<T>) -> mantıksal` | Değer var mı | Yok | O(1) | [opsiyonel](../../tests/stdlib/ek/opsiyonel.kem) (çağrı)
`genel işlev yok_mu<T>(opt: seçimlik<T>) -> mantıksal` | Değer yok mu | Yok | O(1) | [test_opsiyonel](../../test/stdlib/test_opsiyonel.kem) (çağrı)
`genel işlev bos_mu<T>(opt: seçimlik<T>) -> mantıksal` | Boş mu | Yok | O(1) | [test_opsiyonel](../../test/stdlib/test_opsiyonel.kem) (çağrı)
`genel işlev ya_da_varsayilan<T>(opt: seçimlik<T>, varsayilan: T) -> T` | Yedeğe düşer | Yok | O(1) | [test_opsiyonel](../../test/stdlib/test_opsiyonel.kem) (çağrı)
`genel işlev ilk_var<T>(a: seçimlik<T>, b: seçimlik<T>) -> seçimlik<T>` | İlk dolu seçimlik | Yoksa hiç | O(1) | [test_opsiyonel](../../test/stdlib/test_opsiyonel.kem) (çağrı)
`genel işlev her_iki_var<T>(a: seçimlik<T>, b: seçimlik<T>) -> seçimlik<T>` | İkisi dolu mu | Yoksa hiç | O(1) | [test_opsiyonel](../../test/stdlib/test_opsiyonel.kem) (çağrı)
`genel işlev esit_mi<T>(a: seçimlik<T>, b: seçimlik<T>) -> mantıksal` | Etiket ve içerik eşitliği | Yok | O(1) | [test_opsiyonel](../../test/stdlib/test_opsiyonel.kem) (çağrı)
`genel işlev sarmala<T>(x: T) -> seçimlik<T>` | Değer kurar | Yoksa hiç | O(1) | [test_opsiyonel](../../test/stdlib/test_opsiyonel.kem) (çağrı)
`genel işlev bos_olustur<T>(rumuz: T) -> seçimlik<T>` | Boş seçimlik kurar | Yoksa hiç | O(1) | [opsiyonel](../../tests/stdlib/ek/opsiyonel.kem) (çağrı)
`genel işlev harita<T, U>(opt: seçimlik<T>, f: işlev(T) -> U) -> seçimlik<U>` | Varsa dönüştürür | Yoksa hiç | O(1) | [opsiyonel](../../tests/stdlib/ek/opsiyonel.kem) (çağrı)
`genel işlev filtre<T>(opt: seçimlik<T>, pred: işlev(T) -> mantıksal) -> seçimlik<T>` | Koşulla süzer | Yoksa hiç | O(1) | [opsiyonel](../../tests/stdlib/ek/opsiyonel.kem) (çağrı)
`genel işlev bagla<T, U>(opt: seçimlik<T>, f: işlev(T) -> seçimlik<U>) -> seçimlik<U>` | Seçimlik işlemi zincirler | Yoksa hiç | O(1) | [opsiyonel](../../tests/stdlib/ek/opsiyonel.kem) (çağrı)
`genel işlev ya_da_cagir<T>(opt: seçimlik<T>, f: işlev() -> T) -> T` | Boşsa üretir | Yok | O(1) | [opsiyonel](../../tests/stdlib/ek/opsiyonel.kem) (çağrı)
`genel işlev harita_ya_da<T, U>(opt: seçimlik<T>, varsayilan: U, f: işlev(T) -> U) -> U` | Dönüştürür veya yedeği verir | Yok | O(1) | [test_opsiyonel](../../test/stdlib/test_opsiyonel.kem) (çağrı)
`genel işlev say<T>(opt: seçimlik<T>) -> tam32` | Öğe sayısı | Yok | O(1) | [test_opsiyonel](../../test/stdlib/test_opsiyonel.kem) (çağrı)
`genel işlev harita_tam(opt: seçimlik<tam32>, f: işlev(tam32) -> tam32) -> seçimlik<tam32>` | Sayıyı dönüştürür | Yoksa hiç | O(1) | [test_opsiyonel](../../test/stdlib/test_opsiyonel.kem) (çağrı)
`genel işlev filtre_tam(opt: seçimlik<tam32>, pred: işlev(tam32) -> mantıksal) -> seçimlik<tam32>` | Sayıyı süzer | Yoksa hiç | O(1) | [test_opsiyonel](../../test/stdlib/test_opsiyonel.kem) (çağrı)
`genel işlev bagla_tam(opt: seçimlik<tam32>, f: işlev(tam32) -> seçimlik<tam32>) -> seçimlik<tam32>` | Sayı işlemi zincirler | Yoksa hiç | O(1) | [test_opsiyonel](../../test/stdlib/test_opsiyonel.kem) (çağrı)
`genel işlev ya_da_cagir_tam(opt: seçimlik<tam32>, f: işlev() -> tam32) -> tam32` | Boşsa sayı üretir | Yok | O(1) | [test_opsiyonel](../../test/stdlib/test_opsiyonel.kem) (çağrı)
`genel işlev harita_metin(opt: seçimlik<metin>, f: işlev(metin) -> metin) -> seçimlik<metin>` | Metni dönüştürür | Yoksa hiç | O(1) | [test_opsiyonel](../../test/stdlib/test_opsiyonel.kem) (çağrı)
`genel işlev filtre_metin(opt: seçimlik<metin>, pred: işlev(metin) -> mantıksal) -> seçimlik<metin>` | Metni süzer | Yoksa hiç | O(1) | [test_opsiyonel](../../test/stdlib/test_opsiyonel.kem) (çağrı)

## [stdlib/paralel.kem](../../stdlib/paralel.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel işlev mat_carp_paralel(a: Dizi<tam32>, b: Dizi<tam32>, m: tam32, n: tam32, p: tam32) -> Dizi<tam32>` | Satırlara bölerek matris çarpar | Biçim ve taşma denetimi mat_carp ile aynı | O(mnp) | [test_paralel](../../test/stdlib/test_paralel.kem) (çağrı)
`genel işlev parcala(a: Dizi<tam32>, bas: tam32, bitis: tam32) -> Dizi<tam32>` | Yarı açık aralığı bağımsız kopyalar | Sınırlar kırpılır, ters aralık boştur | O(n) | [test_paralel](../../test/stdlib/test_paralel.kem) (çağrı)
`genel işlev sirala(a: Dizi<tam32>, pay: tam32) -> Dizi<tam32>` | tam32 dizisini yerinde artan sıralar | Pay 1–16 aralığına kırpılır | O(n) | [test_paralel](../../test/stdlib/test_paralel.kem) (çağrı)
`genel işlev esle(a: Dizi<tam32>, f: işlev(tam32) -> tam32, pay: tam32) -> Dizi<tam32>` | Öğeleri aynı sırayla dönüştürür · [Örnekler](../../docs/drivers/codex216_kullanim.md) | Saf işlem, pay 1–16 aralığına kırpılır | O(n) | [test_paralel](../../test/stdlib/test_paralel.kem) (çağrı)
`genel işlev indirge(a: Dizi<tam32>, birim: tam32, f: işlev(tam32, tam32) -> tam32, pay: tam32) -> tam32` | Soldan sağa birleştirir | Saf birleşmeli işlem ve iki yanlı birim | O(n) | [test_paralel](../../test/stdlib/test_paralel.kem) (çağrı)
`genel işlev tara(a: Dizi<tam32>, birim: tam32, f: işlev(tam32, tam32) -> tam32, pay: tam32) -> Dizi<tam32>` | Her öğe dahil önek değerlerini verir | Saf birleşmeli işlem ve iki yanlı birim | O(n) | [test_paralel](../../test/stdlib/test_paralel.kem) (çağrı)
`genel işlev kesirli_topla(a: Dizi<kesirli64>) -> kesirli64` | 1024 öğelik parça toplamlarını sırayla toplar | Boşta 0.0 | O(n) | [test_paralel](../../test/stdlib/test_paralel.kem) (çağrı)
`genel işlev satir_esle(a: Dizi<metin>, f: işlev(metin) -> tam32, pay: tam32) -> Dizi<tam32>` | Metin satırlarını sırayla tam32 sonuçlarına eşler · [Örnekler](../paralel_programlama.md) | Saf işlem, pay 1–16 aralığına kırpılır | O(n + işlem maliyeti) | [test_paralel](../../test/stdlib/test_paralel.kem) (çağrı)

## [stdlib/rastgele.kem](../../stdlib/rastgele.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel işlev rastgele_tohumla(tohum: tam32) -> tam32` | Durumu aralığa taşır | Geçerli MINSTD durumu gerekir | O(1) | [test_rastgele](../../test/stdlib/test_rastgele.kem) (çağrı)
`genel işlev rastgele_sonraki(durum: tam32) -> tam32` | Sonraki MINSTD durumu | Geçerli MINSTD durumu gerekir | O(1) | [test_rastgele](../../test/stdlib/test_rastgele.kem) (çağrı)
`genel işlev rastgele_aralikta(durum: tam32, alt: tam32, ust: tam32) -> tam32` | Aralığa indirger | Geçerli MINSTD durumu gerekir | O(1) | [test_rastgele](../../test/stdlib/test_rastgele.kem) (çağrı)
`genel işlev rastgele_dizi(n: tam32, tohum: tam32) -> Dizi<tam32>` | Sayı dizisi üretir | Geçerli MINSTD durumu gerekir | O(n) | [test_rastgele](../../test/stdlib/test_rastgele.kem) (çağrı)
`genel işlev rastgele_karistir<T>(xs: Dizi<T>, tohum: tam32) -> Dizi<T>` | Fisher–Yates karıştırması | Geçerli MINSTD durumu gerekir | O(n) | [test_rastgele](../../test/stdlib/test_rastgele.kem) (çağrı)

## [stdlib/regex.kem](../../stdlib/regex.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel yapı Regex { op: Dizi<tam32>; a: Dizi<tam32>; b: Dizi<tam32>; cr_alt: Dizi<tam32>; cr_ust: Dizi<tam32>; cls_bas: Dizi<tam32>; cls_adet: Dizi<tam32>; cls_ters: Dizi<tam32>; grup_say: tam32; }` | Derlenmiş desen | Alanlar imzada | — | [regex](../../tests/stdlib/ek/regex.kem) (tip)
`genel yapı Eslesme { genel baslangic: tam32; genel uzunluk: tam32; }` | Bayt aralığı | Alanlar imzada | — | [regex](../../tests/stdlib/ek/regex.kem) (ara)
`genel işlev derle(desen: metin) -> sonuç<Regex, metin>` | Deseni derler | hata · Geçerli desen ve UTF-8 | O(n·m) | [regex](../../tests/stdlib/ek/regex.kem) (çağrı)
`genel işlev ara(r: &değişken Regex, s: metin) -> seçimlik<Eslesme>` | İlk eşleşme | Yoksa hiç | O(n·m) | [regex](../../tests/stdlib/ek/regex.kem) (çağrı)
`genel işlev grup_sayisi(r: &değişken Regex) -> tam32` | Yakalama sayısı | Geçerli desen ve UTF-8 | O(1) | [regex](../../tests/stdlib/ek/regex.kem) (çağrı)
`genel işlev ara_gruplar(r: &değişken Regex, s: metin) -> seçimlik<Dizi<tam32>>` | Yakalama aralıkları | Yoksa hiç | O(n·m) | [test_regex](../../test/stdlib/test_regex.kem) (çağrı)
`genel işlev grup_metin(s: metin, yuvalar: Dizi<tam32>, k: tam32) -> seçimlik<metin>` | Yakalanan metin | Yoksa hiç | O(n·m) | [test_regex](../../test/stdlib/test_regex.kem) (çağrı)
`genel işlev tam_eslesir(r: &değişken Regex, s: metin) -> mantıksal` | Tüm metin uyuyor mu | Geçerli desen ve UTF-8 | O(n·m) | [test_regex](../../test/stdlib/test_regex.kem) (çağrı)
`genel işlev eslesir(r: &değişken Regex, s: metin) -> mantıksal` | Eşleşme var mı | Geçerli desen ve UTF-8 | O(n·m) | [test_regex](../../test/stdlib/test_regex.kem) (çağrı)
`genel işlev tum_bul(r: &değişken Regex, s: metin) -> Dizi<Eslesme>` | Çakışmayan eşleşmeler | Geçerli desen ve UTF-8 | O(n²·m) | [regex](../../tests/stdlib/ek/regex.kem) (çağrı)
`genel işlev degistir(r: &değişken Regex, s: metin, yeni: metin) -> metin` | Eşleşmeleri değiştirir | Geçerli desen ve UTF-8 | O(n²·m) | [test_regex](../../test/stdlib/test_regex.kem) (çağrı)

## [stdlib/semafor.kem](../../stdlib/semafor.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel yapı Semafor { h: SemaforTutamacı; }` | Sayma semaforu | Alanlar imzada | — | [test_semafor](../../test/stdlib/test_semafor.kem) (tip)
`genel işlev olustur(baslangic: tam32) -> Semafor` | İzin sayısını kurar | Canlı tutamaç, silerken bekleyen olmamalı | O(1) | [test_semafor](../../test/stdlib/test_semafor.kem) (çağrı)
`genel işlev semaforda(s: Semafor, f: işlev() -> tam32) -> tam32` | İzin alır, çalıştırır ve iade eder | Canlı tutamaç, silerken bekleyen olmamalı | O(1) | [test_semafor](../../test/stdlib/test_semafor.kem) (çağrı)
`genel işlev yok_et(s: Semafor) -> tam32` | Semaforu siler | Canlı tutamaç, silerken bekleyen olmamalı | O(1) | [test_semafor](../../test/stdlib/test_semafor.kem) (çağrı)

## [stdlib/ses.kem](../../stdlib/ses.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel işlev ses_karistir(a: Dizi<tam32>, b: Dizi<tam32>) -> sonuç<Dizi<tam32>, tam32>` | PCM16 doygun toplama | Farklı boylar 1, örnek aralığı dışında 2 | O(n) | [test_ses](../../test/stdlib/test_ses.kem) (çağrı)
`genel işlev ses_suz(a: Dizi<tam32>, katsayi: Dizi<tam32>) -> sonuç<Dizi<tam32>, tam32>` | Sıfır geçmişli Q15 FIR, sıfıra doğru keser ve doyurur | Boş katsayı 1, PCM16 veya Q15 aralığı dışında 2 | O(nk + k) | [test_ses](../../test/stdlib/test_ses.kem) (çağrı)
`genel işlev ses_ornekle(a: Dizi<tam32>, giris: tam32, cikis: tam32) -> sonuç<Dizi<tam32>, tam32>` | Doğrusal ara değer, son örnek sabit, süzme çağıranda | Geçersiz hız veya sığmayan boy 1, PCM16 dışında 2 | O(n + çıktı) | [test_ses](../../test/stdlib/test_ses.kem) (çağrı)

## [stdlib/seyrek.kem](../../stdlib/seyrek.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel işlev mat_blok_carp(a: Dizi<kesirli64>, b: Dizi<kesirli64>, m: tam32, n: tam32, p: tam32, bayt: tam32, paralel: mantıksal) -> sonuç<Dizi<kesirli64>, tam32>` | Önbellek bütçeli yoğun çarpım, paralel kip satırları böler | Pozitif m,n,p ve en az 128 bayt, biçim hatası 1, sonlu olmayan sonuç 2 | O(mnp) | [test_seyrek](../../test/stdlib/test_seyrek.kem) (çağrı)
`genel işlev mat_lu(a: Dizi<kesirli64>, n: tam32, paralel: mantıksal) -> sonuç<Dizi<kesirli64>, tam32>` | Kısmi pivotlu LU, her bloğun sonunda n takas indisi | k tane n×n blok, biçim hatası 1, tekil veya sonlu olmayan 2 | O(kn³) | [test_seyrek](../../test/stdlib/test_seyrek.kem) (çağrı)
`genel işlev mat_cholesky(a: Dizi<kesirli64>, n: tam32, paralel: mantıksal) -> sonuç<Dizi<kesirli64>, tam32>` | Alt üçgen Cholesky çarpanı | k tane n×n blok, biçim hatası 1, simetri, pozitif tanımlılık veya sonluluk ihlali 2 | O(kn³) | [test_seyrek](../../test/stdlib/test_seyrek.kem) (çağrı)
`genel işlev mat_coz(a: Dizi<kesirli64>, b: Dizi<kesirli64>, n: tam32, paralel: mantıksal) -> sonuç<Dizi<kesirli64>, tam32>` | LU ile her sisteme bir sağ taraf çözer | k tane n×n blok ve kn değer, biçim hatası 1, tekil veya sonlu olmayan 2 | O(kn³) | [test_seyrek](../../test/stdlib/test_seyrek.kem) (çağrı)
`genel işlev csr_carp(s: Dizi<tam32>, j: Dizi<tam32>, a: Dizi<kesirli64>, n: tam32, b: Dizi<kesirli64>, p: tam32) -> sonuç<Dizi<kesirli64>, tam32>` | CSR ile yoğun matris veya vektör çarpımı, k kayıt ve p çıktı sütunu | Bozuk biçim veya sırasız sütunlar 1, sonlu olmayan değer 2 | O((m+n+k)p) | [test_seyrek](../../test/stdlib/test_seyrek.kem) (çağrı)
`genel işlev csr_iki_carp(s: Dizi<tam32>, j: Dizi<tam32>, a: Dizi<kesirli64>, u: Dizi<tam32>, k: Dizi<tam32>, b: Dizi<kesirli64>, p: tam32) -> sonuç<Dizi<kesirli64>, tam32>` | İki CSR matrisin yoğun çarpımını verir, k toplam kayıt ve t eşleşen çift | Bozuk biçim veya sırasız sütunlar 1, sonlu olmayan değer 2 | O(mp+n+k+t) | [test_seyrek](../../test/stdlib/test_seyrek.kem) (çağrı)

## [stdlib/siralama.kem](../../stdlib/siralama.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel işlev olcutle_sirala<T>(xs: Dizi<T>, once: işlev(T, T) -> mantıksal) -> Dizi<T>` | Verilen ölçütle yerinde kararlı sıralama | once tutarlı bir sıra tanımlamalı | O(n log n) | [test_siralama](../../test/stdlib/test_siralama.kem) (çağrı)
`genel işlev metin_sirala(xs: Dizi<metin>) -> Dizi<metin>` | Metinleri bayt sırasına yerinde ve kararlı dizer | Yerel alfabe sıralaması uygulanmaz | O(n log n + toplam bayt) | [test_siralama](../../test/stdlib/test_siralama.kem) (çağrı)

## [stdlib/sirali.kem](../../stdlib/sirali.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel işlev sirali_boyut<T>(xs: Dizi<T>) -> tam32` | Öğe sayısı | Ekleme ve birleştirme sıralı girdi ister | O(1) | [test_sirali](../../test/stdlib/test_sirali.kem) (çağrı)
`genel işlev sirali_dogrula<T>(xs: Dizi<T>) -> mantıksal` | Sıra denetimi | Ekleme ve birleştirme sıralı girdi ister | O(n) | [test_sirali](../../test/stdlib/test_sirali.kem) (çağrı)
`genel işlev sirali_konum<T>(xs: Dizi<T>, hedef: T) -> tam32` | Ekleme konumu | Ekleme ve birleştirme sıralı girdi ister | O(log n) | [test_sirali](../../test/stdlib/test_sirali.kem) (çağrı)
`genel işlev sirali_ekle<T>(xs: Dizi<T>, x: T) -> Dizi<T>` | Sıralı ekleme | Ekleme ve birleştirme sıralı girdi ister | O(n) | [test_sirali](../../test/stdlib/test_sirali.kem) (çağrı)
`genel işlev birlestir_sirali<T>(a: Dizi<T>, b: Dizi<T>) -> Dizi<T>` | Kararlı birleştirme | Ekleme ve birleştirme sıralı girdi ister | O(n) | [test_sirali](../../test/stdlib/test_sirali.kem) (çağrı)
`genel işlev hizli_sirala<T>(xs: Dizi<T>) -> Dizi<T>` | Yerinde kararlı sıralama | Ekleme ve birleştirme sıralı girdi ister | O(n log n) | [test_sirali](../../test/stdlib/test_sirali.kem) (çağrı)

## [stdlib/sonuc.kem](../../stdlib/sonuc.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel işlev tamam_yap<T, E>(d: T) -> sonuç<T, E>` | Başarı kurar | hata · Hata kolu çağıranın E değeri | O(1) | [test_sonuc](../../test/stdlib/test_sonuc.kem) (çağrı)
`genel işlev hata_yap<T, E>(h: E) -> sonuç<T, E>` | Hata kurar | hata · Hata kolu çağıranın E değeri | O(1) | [test_sonuc](../../test/stdlib/test_sonuc.kem) (çağrı)
`genel işlev basarili_mi<T, E>(r: sonuç<T, E>) -> mantıksal` | Başarılı mı | Hata kolu çağıranın E değeri | O(1) | [sonuc](../../tests/stdlib/ek/sonuc.kem) (çağrı)
`genel işlev basarisiz_mi<T, E>(r: sonuç<T, E>) -> mantıksal` | Hatalı mı | Hata kolu çağıranın E değeri | O(1) | [test_sonuc](../../test/stdlib/test_sonuc.kem) (çağrı)
`genel işlev ya_da<T, E>(r: sonuç<T, E>, varsayilan: T) -> T` | Hatada yedek | Hata kolu çağıranın E değeri | O(1) | [sonuc](../../tests/stdlib/ek/sonuc.kem) (çağrı)
`genel işlev harita<T, U, E>(r: sonuç<T, E>, f: işlev(T) -> U) -> sonuç<U, E>` | Başarıyı dönüştürür | hata · Hata kolu çağıranın E değeri | O(1) | [sonuc](../../tests/stdlib/ek/sonuc.kem) (çağrı)
`genel işlev harita_hata<T, E, F>(r: sonuç<T, E>, f: işlev(E) -> F) -> sonuç<T, F>` | Hatayı dönüştürür | hata · Hata kolu çağıranın E değeri | O(1) | [sonuc](../../tests/stdlib/ek/sonuc.kem) (çağrı)
`genel işlev bagla<T, U, E>(r: sonuç<T, E>, f: işlev(T) -> sonuç<U, E>) -> sonuç<U, E>` | Sonuç işlemi zincirler | hata · Hata kolu çağıranın E değeri | O(1) | [sonuc](../../tests/stdlib/ek/sonuc.kem) (çağrı)
`genel işlev sonuc_to_opsiyonel<T, E>(r: sonuç<T, E>) -> seçimlik<T>` | Başarıyı seçer | Yoksa hiç | O(1) | [test_sonuc](../../test/stdlib/test_sonuc.kem) (çağrı)
`genel işlev sonuc_hata_opsiyonel<T, E>(r: sonuç<T, E>) -> seçimlik<E>` | Hatayı seçer | Yoksa hiç | O(1) | [test_sonuc](../../test/stdlib/test_sonuc.kem) (çağrı)
`genel işlev opsiyonel_to_sonuc<T, E>(opt: seçimlik<T>, hata_degeri: E) -> sonuç<T, E>` | Boşsa hata kurar | hata · Hata kolu çağıranın E değeri | O(1) | [test_sonuc](../../test/stdlib/test_sonuc.kem) (çağrı)
`genel yapı KSonuc<T, E> { deger_d: seçimlik<T>; hata_d: seçimlik<E>; }` | Uyumluluk sonucu | Alanlar imzada | — | [sonuc](../../tests/stdlib/ek/sonuc.kem) (tip)
`genel işlev k_tamam<T, E>(d: T) -> KSonuc<T, E>` | Başarı kurar | Hata kolu çağıranın E değeri | O(1) | [test_sonuc](../../test/stdlib/test_sonuc.kem) (çağrı)
`genel işlev k_hata<T, E>(h: E) -> KSonuc<T, E>` | Hata kurar | Hata kolu çağıranın E değeri | O(1) | [sonuc](../../tests/stdlib/ek/sonuc.kem) (çağrı)
`genel işlev k_basarili_mi<T, E>(r: KSonuc<T, E>) -> mantıksal` | Başarılı mı | Hata kolu çağıranın E değeri | O(1) | [test_sonuc](../../test/stdlib/test_sonuc.kem) (çağrı)
`genel işlev k_basarisiz_mi<T, E>(r: KSonuc<T, E>) -> mantıksal` | Hatalı mı | Hata kolu çağıranın E değeri | O(1) | [test_sonuc](../../test/stdlib/test_sonuc.kem) (çağrı)
`genel işlev k_ya_da<T, E>(r: KSonuc<T, E>, varsayilan: T) -> T` | Hatada yedek | Hata kolu çağıranın E değeri | O(1) | [test_sonuc](../../test/stdlib/test_sonuc.kem) (çağrı)
`genel işlev k_hata_ya_da<T, E>(r: KSonuc<T, E>, varsayilan: E) -> E` | Başarıda yedek hata | Hata kolu çağıranın E değeri | O(1) | [test_sonuc](../../test/stdlib/test_sonuc.kem) (çağrı)
`genel işlev k_secimlik<T, E>(r: KSonuc<T, E>) -> seçimlik<T>` | Başarıyı seçer | Yoksa hiç | O(1) | [test_sonuc](../../test/stdlib/test_sonuc.kem) (çağrı)
`genel işlev k_hata_secimlik<T, E>(r: KSonuc<T, E>) -> seçimlik<E>` | Hatayı seçer | Yoksa hiç | O(1) | [sonuc](../../tests/stdlib/ek/sonuc.kem) (çağrı)
`genel işlev k_harita_tam(r: KSonuc<tam32, metin>, f: işlev(tam32) -> tam32) -> KSonuc<tam32, metin>` | Sayıyı dönüştürür | Hata kolu çağıranın E değeri | O(1) | [test_sonuc](../../test/stdlib/test_sonuc.kem) (çağrı)
`genel işlev k_harita_hata_tam(r: KSonuc<tam32, metin>, g: işlev(metin) -> metin) -> KSonuc<tam32, metin>` | Hatayı dönüştürür | Hata kolu çağıranın E değeri | O(1) | [test_sonuc](../../test/stdlib/test_sonuc.kem) (çağrı)
`genel işlev k_bagla_tam(r: KSonuc<tam32, metin>, f: işlev(tam32) -> KSonuc<tam32, metin>) -> KSonuc<tam32, metin>` | Sayı işlemi zincirler | Hata kolu çağıranın E değeri | O(1) | [test_sonuc](../../test/stdlib/test_sonuc.kem) (çağrı)
`genel işlev k_alternatif<T, E>(a: KSonuc<T, E>, b: KSonuc<T, E>) -> KSonuc<T, E>` | İlk başarı | Hata kolu çağıranın E değeri | O(1) | [test_sonuc](../../test/stdlib/test_sonuc.kem) (çağrı)
`genel işlev k_dene_tam(r: KSonuc<tam32, metin>, devam: işlev(tam32) -> KSonuc<tam32, metin>) -> KSonuc<tam32, metin>` | Alternatif dener | Hata kolu çağıranın E değeri | O(1) | [test_sonuc](../../test/stdlib/test_sonuc.kem) (çağrı)
`genel işlev k_esit_mi<T, E>(a: KSonuc<T, E>, b: KSonuc<T, E>) -> mantıksal` | Sonuç eşitliği | Hata kolu çağıranın E değeri | O(1) | [test_sonuc](../../test/stdlib/test_sonuc.kem) (çağrı)

## [stdlib/tablo.kem](../../stdlib/tablo.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel işlev tablo_olustur(kapasite: tam32) -> Dizi<tam32>` | Sabit kapasiteli tablo | Kapasite > 715827882 panik | O(n) | [tablo](../../tests/stdlib/ek/tablo.kem) (çağrı)
`genel işlev tablo_kapasite(t: Dizi<tam32>) -> tam32` | Kapasite | Kurucu düzeninde tablo gerekir | O(1) | [test_tablo](../../test/stdlib/test_tablo.kem) (çağrı)
`genel işlev tablo_boyut(t: Dizi<tam32>) -> tam32` | Dolu yuva sayısı | Kurucu düzeninde tablo gerekir | O(n) | [test_tablo](../../test/stdlib/test_tablo.kem) (çağrı)
`genel işlev tablo_bos_mu(t: Dizi<tam32>) -> mantıksal` | Boş mu | Kurucu düzeninde tablo gerekir | O(n) | [test_tablo](../../test/stdlib/test_tablo.kem) (çağrı)
`genel işlev tablo_bul(t: Dizi<tam32>, anahtar: tam32) -> seçimlik<tam32>` | Değeri arar | Yoksa hiç | O(n) | [test_tablo](../../test/stdlib/test_tablo.kem) (çağrı)
`genel işlev tablo_var_mi(t: Dizi<tam32>, anahtar: tam32) -> mantıksal` | Üyelik | Kurucu düzeninde tablo gerekir | O(n) | [tablo](../../tests/stdlib/ek/tablo.kem) (çağrı)
`genel işlev tablo_koy(t: Dizi<tam32>, anahtar: tam32, deger_yeni: tam32) -> tam32` | Ekler veya günceller | Doluysa −1 | O(n) | [test_tablo](../../test/stdlib/test_tablo.kem) (çağrı)
`genel işlev tablo_sil(t: Dizi<tam32>, anahtar: tam32) -> mantıksal` | Mezartaşıyla siler | Kurucu düzeninde tablo gerekir | O(n) | [test_tablo](../../test/stdlib/test_tablo.kem) (çağrı)

## [stdlib/temel/denetli.kem](../../stdlib/temel/denetli.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel işlev panikle(ileti: metin)` | İletiyi yazar ve durur | Geri dönmez | O(1) | [test_denetli](../../test/stdlib/test_denetli.kem) (çağrı)
`genel işlev tam32_sigdir(x: tam64, ileti: metin) -> tam32` | tam32'ye çevirir | Sığmıyorsa verilen iletiyle panik | O(1) | [test_denetli](../../test/stdlib/test_denetli.kem) (çağrı)
`genel işlev denetli_topla<T>(a: T, b: T, ileti: metin) -> T` | Toplam | Sığmıyorsa verilen iletiyle panik | O(1) | [test_denetli](../../test/stdlib/test_denetli.kem) (çağrı)
`genel işlev denetli_carp<T>(a: T, b: T, ileti: metin) -> T` | Çarpım | Sığmıyorsa verilen iletiyle panik | O(1) | [test_denetli](../../test/stdlib/test_denetli.kem) (çağrı)
`genel işlev genis_deger(yuksek: tam64, alcak: tam64) -> tam64` | Yüksek ve alçak 32 biti birleştirir | |sonuç| > 2^62 ise ±2^62 | O(1) | [test_denetli](../../test/stdlib/test_denetli.kem) (çağrı)

## [stdlib/temel/karsilastir.kem](../../stdlib/temel/karsilastir.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel işlev esit_mi<T>(a: T, b: T) -> mantıksal` | Eşitlik | Öğe işleçleri tanımlı olmalı | O(1) | [karsilastir](../../tests/stdlib/ek/karsilastir.kem) (çağrı)
`genel işlev farkli_mi<T>(a: T, b: T) -> mantıksal` | Farklılık | Öğe işleçleri tanımlı olmalı | O(1) | [karsilastir](../../tests/stdlib/ek/karsilastir.kem) (çağrı)
`genel işlev karsilastir<T>(a: T, b: T) -> tam32` | Üç yönlü sıralama | Öğe işleçleri tanımlı olmalı | O(1) | [karsilastir](../../tests/stdlib/ek/karsilastir.kem) (çağrı)
`genel işlev en_kucuk_uc<T>(a: T, b: T, c: T) -> T` | Üçünün en küçüğü | Öğe işleçleri tanımlı olmalı | O(1) | [test_karsilastir](../../test/stdlib/test_karsilastir.kem) (çağrı)
`genel işlev en_buyuk_uc<T>(a: T, b: T, c: T) -> T` | Üçünün en büyüğü | Öğe işleçleri tanımlı olmalı | O(1) | [karsilastir](../../tests/stdlib/ek/karsilastir.kem) (çağrı)
`genel işlev karsilastir_ters<T>(a: T, b: T) -> tam32` | Ters sıralama | Öğe işleçleri tanımlı olmalı | O(1) | [test_karsilastir](../../test/stdlib/test_karsilastir.kem) (çağrı)
`genel işlev sirali_mi<T>(xs: Dizi<T>) -> mantıksal` | Artan sırada mı | Öğe işleçleri tanımlı olmalı | O(n) | [karsilastir](../../tests/stdlib/ek/karsilastir.kem) (çağrı)
`genel işlev ters_sirali_mi<T>(xs: Dizi<T>) -> mantıksal` | Azalan sırada mı | Öğe işleçleri tanımlı olmalı | O(n) | [karsilastir](../../tests/stdlib/ek/karsilastir.kem) (çağrı)
`genel işlev dizi_karsilastir<T>(a: Dizi<T>, b: Dizi<T>) -> tam32` | Sözlük sırası | Öğe işleçleri tanımlı olmalı | O(n) | [test_karsilastir](../../test/stdlib/test_karsilastir.kem) (çağrı)
`genel işlev dizi_esit_mi<T>(a: Dizi<T>, b: Dizi<T>) -> mantıksal` | Öğe eşitliği | Öğe işleçleri tanımlı olmalı | O(n) | [test_karsilastir](../../test/stdlib/test_karsilastir.kem) (çağrı)
`genel işlev en_kucuk_dizi<T>(xs: Dizi<T>) -> seçimlik<T>` | En küçük öğe | Yoksa hiç | O(n) | [test_karsilastir](../../test/stdlib/test_karsilastir.kem) (çağrı)
`genel işlev en_buyuk_dizi<T>(xs: Dizi<T>) -> seçimlik<T>` | En büyük öğe | Yoksa hiç | O(n) | [test_karsilastir](../../test/stdlib/test_karsilastir.kem) (çağrı)

## [stdlib/temel/matematik.kem](../../stdlib/temel/matematik.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel işlev mutlak<T>(x: T) -> T` | Mutlak değer | Sonuç sığmıyorsa panik | O(1) | [test_matematik](../../test/stdlib/test_matematik.kem) (çağrı)
`genel işlev en_kucuk<T>(a: T, b: T) -> T` | Küçük olan | Tamsayı aralığında çalışır | O(1) | [test_matematik](../../test/stdlib/test_matematik.kem) (çağrı)
`genel işlev en_buyuk<T>(a: T, b: T) -> T` | Büyük olan | Tamsayı aralığında çalışır | O(1) | [test_matematik](../../test/stdlib/test_matematik.kem) (çağrı)
`genel işlev kare<T>(x: T) -> T` | Kare | Taşma `*` gibi sarar | O(1) | [test_matematik](../../test/stdlib/test_matematik.kem) (çağrı)
`genel işlev kup<T>(x: T) -> T` | Küp | Taşma `*` gibi sarar | O(1) | [test_matematik](../../test/stdlib/test_matematik.kem) (çağrı)
`genel işlev sinirla<T>(x: T, alt: T, ust: T) -> T` | Aralığa kırpar | Tamsayı aralığında çalışır | O(1) | [test_matematik](../../test/stdlib/test_matematik.kem) (çağrı)
`genel işlev isaret<T>(x: T) -> tam32` | İşaret | Tamsayı aralığında çalışır | O(1) | [test_matematik](../../test/stdlib/test_matematik.kem) (çağrı)
`genel işlev kuvvet<T>(x: T, n: tam32) -> T` | Tam kuvvet | Eksi üs ve sığmayan sonuç panik | O(n) | [test_matematik](../../test/stdlib/test_matematik.kem) (çağrı)
`genel işlev kok_tam(n: tam32) -> tam32` | Tam karekök | Tamsayı aralığında çalışır | O(log n) | [test_matematik](../../test/stdlib/test_matematik.kem) (çağrı)
`genel işlev mod<T>(a: T, b: T) -> T` | Kalan | Sıfır bölen kullanma | O(1) | [test_matematik](../../test/stdlib/test_matematik.kem) (çağrı)
`genel işlev asal_mi(n: tam32) -> mantıksal` | Asallık | Tamsayı aralığında çalışır | O(√n) | [test_matematik](../../test/stdlib/test_matematik.kem) (çağrı)
`genel işlev fibonacci(n: tam32) -> tam32` | Fibonacci sayısı | n > 46 panik | O(n) | [test_matematik](../../test/stdlib/test_matematik.kem) (çağrı)
`genel işlev faktoriyel(n: tam32) -> tam32` | Faktöriyel | n > 12 panik | O(n) | [test_matematik](../../test/stdlib/test_matematik.kem) (çağrı)
`genel işlev cift_mi<T>(n: T) -> mantıksal` | Çift mi | Tamsayı aralığında çalışır | O(1) | [test_matematik](../../test/stdlib/test_matematik.kem) (çağrı)
`genel işlev tek_mi<T>(n: T) -> mantıksal` | Tek mi | Tamsayı aralığında çalışır | O(1) | [test_matematik](../../test/stdlib/test_matematik.kem) (çağrı)
`genel işlev negatif_mi<T>(x: T) -> mantıksal` | Negatif mi | Tamsayı aralığında çalışır | O(1) | [test_matematik](../../test/stdlib/test_matematik.kem) (çağrı)
`genel işlev pozitif_mi<T>(x: T) -> mantıksal` | Pozitif mi | Tamsayı aralığında çalışır | O(1) | [test_matematik](../../test/stdlib/test_matematik.kem) (çağrı)
`genel işlev sifir_mi<T>(x: T) -> mantıksal` | Sıfır mı | Tamsayı aralığında çalışır | O(1) | [test_matematik](../../test/stdlib/test_matematik.kem) (çağrı)
`genel işlev iki_kat<T>(x: T) -> T` | İkiyle çarpar | Taşma `*` gibi sarar | O(1) | [test_matematik](../../test/stdlib/test_matematik.kem) (çağrı)
`genel işlev yarisi<T>(x: T) -> T` | İkiye böler | Tamsayı aralığında çalışır | O(1) | [test_matematik](../../test/stdlib/test_matematik.kem) (çağrı)
`genel işlev ikili_obeb(a: tam32, b: tam32) -> tam32` | Ortak bölen | Tamsayı aralığında çalışır | O(1) | [matematik](../../tests/stdlib/ek/matematik.kem) (çağrı)
`genel işlev ikili_ekok(a: tam32, b: tam32) -> tam32` | Ortak kat | Sonuç sığmıyorsa panik | O(1) | [matematik](../../tests/stdlib/ek/matematik.kem) (çağrı)
`genel işlev obeb_dizi(xs: Dizi<tam32>) -> tam32` | Dizi ortak böleni | Tamsayı aralığında çalışır | O(n) | [test_matematik](../../test/stdlib/test_matematik.kem) (çağrı)
`genel işlev ekok_dizi(xs: Dizi<tam32>) -> tam32` | Dizi ortak katı | Sonuç sığmıyorsa panik | O(n) | [test_matematik](../../test/stdlib/test_matematik.kem) (çağrı)
`genel işlev us_mod(taban: tam32, us: tam32, m: tam32) -> tam32` | Modüler üs | Eksi üs panik, m ≥ 1 olmalı | O(log n) | [test_matematik](../../test/stdlib/test_matematik.kem) (çağrı)
`genel işlev kombinasyon(n: tam32, k: tam32) -> tam64` | Kombinasyon | Sonuç sığmıyorsa panik | O(n) | [test_matematik](../../test/stdlib/test_matematik.kem) (çağrı)
`genel işlev permutasyon(n: tam32, k: tam32) -> tam64` | Permütasyon | Sonuç sığmıyorsa panik | O(n) | [test_matematik](../../test/stdlib/test_matematik.kem) (çağrı)
`genel işlev palindrom_mu(n: tam32) -> mantıksal` | Basamaklar simetrik mi | Tamsayı aralığında çalışır | O(1) | [test_matematik](../../test/stdlib/test_matematik.kem) (çağrı)

## [stdlib/temel/sayisal.kem](../../stdlib/temel/sayisal.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel işlev ortalama<T>(a: T, b: T) -> T` | İki sayı ortalaması | Her girdide sığar | O(1) | [test_sayisal](../../test/stdlib/test_sayisal.kem) (çağrı)
`genel işlev us<T>(x: T, n: tam32) -> T` | Tam kuvvet | Eksi üs ve sığmayan sonuç panik | O(n) | [sayisal](../../tests/stdlib/ek/sayisal.kem) (çağrı)
`genel işlev obe<T>(a: T, b: T) -> T` | Ortak bölen | Ara değerler sığmalı | O(1) | [test_sayisal](../../test/stdlib/test_sayisal.kem) (çağrı)
`genel işlev ekok<T>(a: T, b: T) -> T` | Ortak kat | Sonuç sığmıyorsa panik | O(1) | [test_sayisal](../../test/stdlib/test_sayisal.kem) (çağrı)
`genel işlev dizi_toplam(xs: Dizi<tam32>) -> tam32` | Toplam | Sonuç sığmıyorsa panik | O(n) | [test_sayisal](../../test/stdlib/test_sayisal.kem) (çağrı)
`genel işlev dizi_say(xs: Dizi<tam32>) -> tam32` | Öğe sayısı | Ara değerler sığmalı | O(n) | [test_sayisal](../../test/stdlib/test_sayisal.kem) (çağrı)
`genel işlev dizi_ortalama(xs: Dizi<tam32>) -> tam32` | Tamsayı ortalaması | Ara değerler sığmalı | O(n) | [test_sayisal](../../test/stdlib/test_sayisal.kem) (çağrı)
`genel işlev dizi_min(xs: Dizi<tam32>) -> seçimlik<tam32>` | En küçük | Yoksa hiç | O(n) | [test_sayisal](../../test/stdlib/test_sayisal.kem) (çağrı)
`genel işlev dizi_maks(xs: Dizi<tam32>) -> seçimlik<tam32>` | En büyük | Yoksa hiç | O(n) | [test_sayisal](../../test/stdlib/test_sayisal.kem) (çağrı)
`genel işlev varyans(xs: Dizi<tam32>) -> tam32` | Kitle varyansı | Sonuç sığmıyorsa panik | O(n) | [test_sayisal](../../test/stdlib/test_sayisal.kem) (çağrı)
`genel işlev karekok(n: tam32) -> tam32` | Tam karekök | Ara değerler sığmalı | O(log n) | [test_sayisal](../../test/stdlib/test_sayisal.kem) (çağrı)
`genel işlev std_sapma(xs: Dizi<tam32>) -> tam32` | Standart sapma | Boş dizide 0 | O(n) | [test_sayisal](../../test/stdlib/test_sayisal.kem) (çağrı)
`genel işlev medyan(xs: Dizi<tam32>) -> seçimlik<tam32>` | Ortanca | Yoksa hiç | O(n²) | [test_sayisal](../../test/stdlib/test_sayisal.kem) (çağrı)
`genel işlev en_sik(xs: Dizi<tam32>) -> seçimlik<tam32>` | En sık değer | Yoksa hiç | O(n²) | [test_sayisal](../../test/stdlib/test_sayisal.kem) (çağrı)
`genel işlev dizi_aralik(xs: Dizi<tam32>) -> tam32` | En büyük eksi en küçük | Sonuç sığmıyorsa panik | O(n) | [test_sayisal](../../test/stdlib/test_sayisal.kem) (çağrı)

## [stdlib/yigin.kem](../../stdlib/yigin.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel işlev yigin_olustur_tam() -> Dizi<tam32>` | Tamsayı yığını | Yok | O(1) | [test_yigin](../../test/stdlib/test_yigin.kem) (çağrı)
`genel işlev yigin_olustur_metin() -> Dizi<metin>` | Metin yığını | Yok | O(1) | [test_yigin](../../test/stdlib/test_yigin.kem) (çağrı)
`genel işlev yigin_boyut<T>(y: Dizi<T>) -> tam32` | Öğe sayısı | Yok | O(1) | [test_yigin](../../test/stdlib/test_yigin.kem) (çağrı)
`genel işlev yigin_bos_mu<T>(y: Dizi<T>) -> mantıksal` | Boş mu | Yok | O(1) | [test_yigin](../../test/stdlib/test_yigin.kem) (çağrı)
`genel işlev yigin_tepe<T>(y: Dizi<T>) -> seçimlik<T>` | Son öğe | Yoksa hiç | O(1) | [test_yigin](../../test/stdlib/test_yigin.kem) (çağrı)
`genel işlev yigin_it<T>(y: Dizi<T>, x: T) -> Dizi<T>` | Sona ekler | Yok | O(1) | [test_yigin](../../test/stdlib/test_yigin.kem) (çağrı)
`genel işlev yigin_cek<T>(y: Dizi<T>) -> Dizi<T>` | Son öğesiz kopya | Yok | O(n) | [test_yigin](../../test/stdlib/test_yigin.kem) (çağrı)
`genel işlev yigin_temizle<T>(y: Dizi<T>) -> Dizi<T>` | Boş yığın verir | Yok | O(1) | [test_yigin](../../test/stdlib/test_yigin.kem) (çağrı)

## [stdlib/zaman.kem](../../stdlib/zaman.kem)

İmza | Anlam | Hata veya önkoşul | Süre | Test
---|---|---|---|---
`genel işlev artik_yil_mi(yil: tam32) -> mantıksal` | Artık yıl mı | Yıl ≥ 1, takvim hesaplarında geçerli tarih | O(1) | [test_zaman](../../test/stdlib/test_zaman.kem) (çağrı)
`genel işlev yil_gun_sayisi(yil: tam32) -> tam32` | Yıl uzunluğu | Yıl ≥ 1, takvim hesaplarında geçerli tarih | O(1) | [test_zaman](../../test/stdlib/test_zaman.kem) (çağrı)
`genel işlev ay_gun_sayisi(yil: tam32, ay: tam32) -> tam32` | Ay uzunluğu | Yıl ≥ 1, takvim hesaplarında geçerli tarih | O(1) | [test_zaman](../../test/stdlib/test_zaman.kem) (çağrı)
`genel işlev tarih_gecerli_mi(yil: tam32, ay: tam32, gun: tam32) -> mantıksal` | Takvim tarihi mi | Yıl ≥ 1, takvim hesaplarında geçerli tarih | O(1) | [test_zaman](../../test/stdlib/test_zaman.kem) (çağrı)
`genel işlev gun_numarasi(yil: tam32, ay: tam32, gun: tam32) -> tam32` | 1970 başından gün sayısı | Yıl ≥ 1, geçerli tarih. Sonuç sığmıyorsa panik | O(1) | [test_zaman](../../test/stdlib/test_zaman.kem) (çağrı)
`genel işlev gun_farki(yil1: tam32, ay1: tam32, gun1: tam32, yil2: tam32, ay2: tam32, gun2: tam32) -> tam32` | İki tarih arası gün | Yıl ≥ 1, geçerli tarih. Sonuç sığmıyorsa panik | O(1) | [test_zaman](../../test/stdlib/test_zaman.kem) (çağrı)
`genel işlev haftanin_gunu(yil: tam32, ay: tam32, gun: tam32) -> tam32` | Pazartesiden gün indisi | Yıl ≥ 1, takvim hesaplarında geçerli tarih | O(1) | [test_zaman](../../test/stdlib/test_zaman.kem) (çağrı)
`genel işlev yilin_gunu(yil: tam32, ay: tam32, gun: tam32) -> tam32` | Yıl başından gün sırası | Yıl ≥ 1, takvim hesaplarında geçerli tarih | O(1) | [test_zaman](../../test/stdlib/test_zaman.kem) (çağrı)
