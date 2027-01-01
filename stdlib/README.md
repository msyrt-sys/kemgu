# KEMGU standart kütüphanesi

[Üretilen başvuru dizini](../belgeler/stdlib/README.md) her genel bildirimin
imzasını, önkoşulunu, maliyetini ve testini listeler. KEMGU ile yazılmış
modüller dizi, metin ve dosya işlemleri için çalışma zamanından yararlanır.

## Kullanım

```kemgu
kullan stdlib::arama::{alt_sinir};
işlev main() -> tam32 {
    değişken d: Dizi<tam32> = [9, 12, 12, 15];
    yazdir_tam(alt_sinir(d, 12));
    ver 0;
}
```

Dizi sıralıdır. İlk 12'nin indisi 1'dir.
[Kitaptaki turda](../belgeler/kitap/12-stdlib.md) sıralama ve tekrar sayma
örneklerini de çalıştırabilirsin.

## Altı dilde küçük karşılaştırmalar

Her satır bir program çiftinin standart çıktısını gösterir. Bu ölçümden
bellek kullanımı, hız veya bütün türler hakkında sonuç çıkarılamaz.

| Dil | Deney | Öteki dil | KEMGU |
|---|---|---:|---:|
| Java | Ayrı oluşturulan `ab` metnini `String.equals` ve `metin.esit_mi` ile karşılaştır | 1 | 1 |
| C | 255'e 1 ekle, sonucu `uint8_t` ve `dtam8` içinde sakla | 0 | 0 |
| Python | 2147483647'ye 1 ekle (`int` ve `tam32`) | 2147483648 | -2147483648 |
| Go | Tür parametreli `ikinci(3, 7)` çağrısında ikinci değeri döndür | 7 | 7 |
| C++ | Yukarıdaki dizide 12'nin ilk konumunu `std::lower_bound` ve `alt_sinir` ile bul | 1 | 1 |
| Rust | Aynı diziden `&[i32]` ve `&Dizi<tam32>` ile ilk değeri oku | 9 | 9 |

C deneyi işaretsiz türe dönüşümü ölçer. KEMGU'da `tam32` toplaması bu
örnekte sarar. Rust örneği bir değer döndürdüğünden açık yaşam süresi adı
gerektirmez. Go ve KEMGU çağrılarının ikisinde de tür argümanı çıkarılır.

[Kaynaklar ve doğrulama](../tests/stdlib/karsilastir.py) için JDK 11+,
C11, C++17, Python 3.10+, Go 1.18+ ve Rust gerekir.

```sh
make -f Makefile -f tests/drivers/mk/90-stdlib.mk karsilastir90
```

## Veri yapıları ve algoritmalar

Koleksiyonlar `Dizi<T>` kullanır (sarmalayıcı
yapı yok); eleman SİLME primitifi olmadığı için küçülten işlemler yeni
dizi döner; çok-değerli dönüş olmadığı için "oku (tepe/on), sonra
küçült (cek/cikar)" iki adımı; yokluk `seçimlik<T>`.

- **`yigin.kem`** — LIFO yığın: `yigin_it`, `yigin_tepe`, `yigin_cek`,
  `yigin_bos_mu`, `yigin_boyut`, `yigin_temizle` + somut kurucular
- **`kuyruk.kem`** — FIFO kuyruk: `kuyruk_ekle`, `kuyruk_on`,
  `kuyruk_cikar`, `kuyruk_bos_mu`, `kuyruk_boyut` + somut kurucular
- **`obek.kem`** — ikili min-öbek (priority queue): `obek_kur` (O(n)
  heapify), `obek_ekle`, `obek_cek`, `obek_tepe`, `obek_gecerli_mi`
- **`arama.kem`** — `dogrusal_ara`, `ikili_ara`, `ilk_uygun`,
  `son_uygun`, `alt_sinir`, `ust_sinir` (bulunamama `seçimlik<tam32>`;
  sınırlar konum döner — C++ lower/upper_bound eşleniği)
- **`sirali.kem`** — `sirali_konum`, `sirali_ekle`, `birlestir_sirali`
  (kararlı merge), `hizli_sirala` (yerinde, kararlı birleştirmeli
  sıralama; `<` işleci olan öğeler için)
- **`siralama.kem`** — `olcutle_sirala` (ölçüt işleviyle, yapı dizileri
  için), `metin_sirala` (bayt sırası; `metin`de `<` yoktur)
- **`eslem.kem`** — paralel-dizi anahtar->değer eşlemi:
  `eslem_bul`, `eslem_bul_ya_da`, `eslem_koy` (yerinde),
  `eslem_sil_anahtar`/`eslem_sil_deger`, `eslem_gecerli_mi`
- **`bit.kem`** — tamamen aritmetik bit işlemleri (alan: x >= 0,
  indeks 0..30): `bit_al/kur/temizle/cevir`, `bit_say`, `onde_sifir`,
  `guc_iki_mi`, `sola_dondur`/`saga_dondur` (açık genişlik parametreli)
- **`istatistik.kem`** — tam32 betimleyici istatistik: `ist_ortalama`,
  `ist_medyan` (girdiyi bozmaz), `ist_aralik`, `ist_varyans`,
  `ist_std_sapma`, `ist_en_sik` (kırpılma noktaları belgeli)
- **`zaman.kem`** — saf takvim aritmetiği (saat okumaz): `artik_yil_mi`,
  `ay_gun_sayisi`, `tarih_gecerli_mi`, `gun_numarasi` (Hinnant
  days_from_civil, epoch 1970-01-01), `gun_farki`, `haftanin_gunu`
  (0=Pazartesi), `yilin_gunu`; alan yıl >= 1
- **`matris.kem`** — düz-bellek (row-major) tam32 matris: `mat_al/yaz`,
  `mat_olustur`, `mat_birim`, `mat_topla`, `mat_skaler_carp`,
  `mat_carp`, `mat_transpoze`, `mat_iz`, `mat_gecerli_mi`
- **`kesir.kem`** — kesin rasyonel aritmetik (`[pay, payda]` çifti,
  kurucuda normalize; geçersizlik NaN-tarzı `[0,0]` zehir değeriyle
  yayılır — çökme yok, sessiz yanlış sayı yok): `kesir_olustur`,
  `kesir_topla/cikar/carp/bol`, `kesir_neg/ters`, `kesir_esit_mi`,
  `kesir_kucuk_mu`, `kesir_tam_kisim`, `kesir_gecerli_mi`
- **`rastgele.kem`** — deterministik MINSTD PRNG (Park-Miller, Schrage
  çarpanlamasıyla taşmasız; KRİPTO DEĞİL — o iş `kripto/rastgele.kem`):
  `rastgele_tohumla`, `rastgele_sonraki`, `rastgele_aralikta`,
  `rastgele_dizi`, `rastgele_karistir` (Fisher-Yates); global durum
  yok, durum parametreyle iplenir
- **`karma.kem`** — taşmasız polinom karma (Rabin-Karp ailesi, mod
  1e9+7; FNV/djb2 bilinçli değil — taşan çarpma + XOR ister):
  `karma_tam`, `karma_dizi_tam`, `karma_birlestir`, `karma_kova`
  (eslem karma-tablo V2 köprüsü), `karma_modcarp`, `karma_normalize`
- **`tablo.kem`** — açık adresli karma tablo (tam32->tam32, O(1)
  amortize; tek düz dizi: `[kapasite | anahtarlar | değerler |
  işaretler]`; silme mezartaşıyla — zincir kopmaz): `tablo_olustur`,
  `tablo_koy` (1=yeni/0=güncel/-1=dolu), `tablo_bul`, `tablo_var_mi`,
  `tablo_sil`, `tablo_boyut`; sabit kapasite, rehash V2
- **`geometri.kem`** — kesin tamsayı 2B geometri (epsilon yok, her
  predikat kesin): `geo_yon` (ccw/cw/doğrusal), `geo_capraz`,
  `geo_nokta_carpim`, `geo_manhattan`, `geo_uzaklik_kare`,
  `geo_dikdortgen_icinde_mi`, `geo_parca_uzerinde_mi`,
  `geo_parcalar_kesisir_mi` (CLRS), `geo_alan_iki_kat[_isaretli]`
  (shoelace ×2); |koordinat| <= 16000 sınırı belgeli

## Testler

```sh
make calistir_stdlib_check calistir_stdlib_ithal
```

Bu iki kapı modül denetimini ve içe aktarmayı sınar. [Bağımsız karşılaştırma
ve uç değer testleri](../tests/stdlib/README.md) çalıştırılan örnekleri,
bağımlılıkları ve ölçüm sınırlarını açıklar.
