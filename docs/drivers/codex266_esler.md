# Aynı işin farklı girişleri

Yollar `stdlib` köküne göre yazıldı. `sayisal`, `matematik` ve
`karsilastir` modülleri `temel` altında. Sayı dizileri aksi
belirtilmedikçe tam32. “Yok” seçimlik değerin hiç koludur.

| İş | İşlevler ve parametre sırası | Dönüş ve hata | Sınır ve aykırılık |
|---|---|---|---|
| Ortak bölen | sayisal.obe(a,b), matematik.ikili_obeb(a,b) | T, tam32 | Negatif olmayanlarda aynı. (0,0) → 0. Eksi girdide işareti son kalan belirleyebilir. |
| Ortak kat | sayisal.ekok(a,b), matematik.ikili_ekok(a,b) | T, tam32. Taşma panik | Bir sıfır yeter. Dizi biçimi mutlak değer alır, ikili biçimler için negatif olmayan girdi seç. |
| Toplam | dizi.toplam_tam(xs), sayisal.dizi_toplam(xs), istatistik.ist_toplam(xs) | tam32, taşma panik | Boşta 0. Sonuç sığıyorsa ara toplamın tam32 sınırını aşması sorun olmaz. |
| Ortalama | sayisal.dizi_ortalama(xs), istatistik.ist_ortalama(xs) | tam32, seçimlik | Boşta 0 veya yok. Kesme sıfıra doğru. |
| Ortanca | sayisal.medyan(xs), istatistik.ist_medyan(xs) | ikisi de seçimlik | Boşta yok. Çift boyda ortadaki iki öğenin ortalaması. |
| Tepe değer | sayisal.en_sik(xs), istatistik.ist_en_sik(xs) | ikisi de seçimlik | Boşta yok, eşit sıklıkta ilk görülen. |
| Açıklık | sayisal.dizi_aralik(xs), istatistik.ist_aralik(xs) | tam32, seçimlik | Boşta 0 veya yok. Sonuç sığmazsa panik veya yok. |
| Varyans | sayisal.varyans(xs), istatistik.ist_varyans(xs) | tam32, seçimlik | Açıklık ile aynı hata ayrımı. Bölen öğe sayısı. |
| Standart sapma | sayisal.std_sapma(xs), istatistik.ist_std_sapma(xs) | tam32, seçimlik | Boşta 0 veya yok. Varyans tam32'ye sığmasa da kök sığabilir. |
| Karekök | sayisal.karekok(n), istatistik.ist_kok_tam(x) | tam32 | Negatifte 0, pozitif sayıda aşağı yuvarlar. |
| En küçük | dizi.min_tam(xs), sayisal.dizi_min(xs), karsilastir.en_kucuk_dizi(xs) | seçimlik | Boşta yok. Sonuncusu genel tip alır. |
| En büyük | dizi.maks_tam(xs), sayisal.dizi_maks(xs), karsilastir.en_buyuk_dizi(xs) | seçimlik | Boşta yok. Sonuncusu genel tip alır. |
| Arama | dizi.indeks_bul(xs,hedef), arama.dogrusal_ara(xs,hedef) | seçimlik indis | Yoksa hiç, tekrarda ilk indis. dizi.bul aynı sırayla öğeyi verir. |
| Sıralı ekleme yeri | arama.alt_sinir(xs,hedef), sirali.sirali_konum(xs,hedef) | tam32 | Artan dizide ilk uygun konum, boşta 0. ust_sinir eşitlerin sonrasını verir. |
| Dizi eşitliği | dizi.esit_mi(a,b), karsilastir.dizi_esit_mi(a,b) | mantıksal | İki boş dizi eşit. Kesir eşitliği önce geçerlilik arar. |
| Uzunluk | dizi.uzunluk(xs), sirali.sirali_boyut(xs), metin.uzunluk(s) | tam32 | Boşta 0. Metinde birim bayt, karakter_sayisi kod noktası döndürür. |
| Kesit | dizi.dilimle(xs,bas,son), metin.kes(s,baslangic,uzunluk) | dizi, metin | Üçüncü parametre sırasıyla hariç uç ve bayt sayısı. Metin kesiti karakteri bölebilir. |
| Katlama | dizi.indirgeme(xs,baslangic,f), dizi.katla_sag(xs,baslangic,f) | birikim tipi | Boşta başlangıç. f sırasıyla (birikim,öğe) ve (öğe,birikim) alır. |
| Devam | sonuc.k_bagla_tam(r,f), sonuc.k_dene_tam(r,devam) | KSonuc | Hata aynen döner. k_alternatif(a,b) ikinci sonuç alır, devam işlevi almaz. |
| Sorgu | dizi.say(xs,pred), dizi.say_tam(xs,pred) | tam32 | Boşta 0. tum_mu ve tum_mu_tam boşta doğru, bir_mu ve bir_mu_tam yanlış. |

**Uyum kararı** · Hata bilgisini korumak isteyen istatistik ailesini
seçebilir. Sıfırın anlamlı bir gözlem olduğu yerde boş kümeyi önceden
ayırt etmek gerekir. Parametre adını, sırayı veya dönüş tipini değiştirmek
mevcut çağrıları etkiler. Özellikle kesit ve katlamada bu farkı çağrı
yerinde belirtmek gerekir.
