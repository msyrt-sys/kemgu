# Büyük girdide ilk beş komut farkı

[Taban](codex286_taban.tsv) K/C oranına göre sıralı. Clang 18 -O3
LLVM çıktısında çalışan bloklara baktım. Süre sıralaması farklıdır.
Örneğin say daha çok komutla C'den hızlı bitti.

| İşlev | K / C | Gözlem ve sınanacak değişiklik |
|---|---|---|
| json_ayristir | 5,77 | ja_metin_kacisli içinde kısa kaçışlar metin üretiyor. 4.330 ayırmaya karşı 1. Çözülen tek baytı doğrudan tampona ekle. |
| say | 2,44 | İki kolda KMP var. K, bul_tum ile bütün konumları yazıp yalnız dizi boyunu okuyor. 4 ayırmaya karşı 1. Adedi konum dizisi olmadan tut. |
| uzanti | 2,43 | strlen, kdl_metin_icerir ve ardından sağdan 64 baytlık tarama var. Kısa son bileşen için doğrudan sondan başla. libc içi sayaç dışında. |
| pozisyonlar | 2,20 | Yeni dizinin kapasitesi sıfır. IR'da n öğe sığarsa çalışan hızlı kol boş olmayan büyük girdide seçilemiyor. Bellek bedelini de ölç. |
| kirp_sol | 2,14 | İlk sekme 16 boşluk arayan vektör yolunu sona erdiriyor. Kalan 16.388 bayt tekil döngüye kalıyor. Dört boşluk türünü aynı blokta dene. |

Aynı sorun kirp_sag için de geçerli. karakter_sayisi işleminde
metin_bayt kaynakta çağrı olsa da en iyilenmiş gövdede yalnız uzunluk,
vektör toplamı ve hata dalı çağrıları var. Bu girdide komut farkı 12.
