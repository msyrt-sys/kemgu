# Dalga 90 bulguları

## A · İmzalar

- `kütüphane/dizi.kem` bölgeye bağlı `Liste<T>` sağlar. `test/moduller/dizi_{kullan,coklu,nitelikli_param,yapi}.kem` dört doğrudan tüketicidir. `stdlib/dizi.kem` yerleşik `Dizi<T>` için 44 genel işlev sunar. İki yolun da silinmesi mevcut tüketicileri kırar.
- Dizi, öbek, kuyruk, yığın, eşlem, tablo, matris, sıralama ve şifre yordamları aynı dizi tutamacını değerle alır. Örneğin `mat_al` okur, `mat_yaz` yazar. Mevcut testler ikisini de doğrudan diziyle çağırır. Başvurulu imza çağrı sözdizimini değiştirir. `grup_sayisi` salt okur ama `&değişken Regex` ister. `drivers/uygulama/degistir.kem` bu imzayı kullanır.
- `metin.kes` başlangıç ve uzunluk, `dizi.dilimle` başlangıç ve bitiş alır. `mat_al` sütun sayısını konumdan önce, `mat_carp` boyutları iki diziden sonra alır. Aynı türdeki argümanları taşımak mevcut çağrıları sessizce değiştirir.
- `temel/sayisal.obe` ve `temel/matematik.ikili_obeb`, `sonuc_to_opsiyonel` ve `k_secimlik` aynı kavram için farklı adlar kullanır. `_sifre_rotl_u32` dışa açık yardımcıdır. Testler veya şifre sarmalayıcısı bu adları kullanır.
- Yokluk aramada `hiç`, kesirde `[0,0]`, tablo dolunca `-1`, ikinci matris kısa olduğunda sınır paniği, G/Ç'de `hata` ile gösterilir. `KSonuc` uyumluluk yüzeyi ayrıca sınanıyor. Geriye uyumluluk için korundu.
- Envanter çağrı yerini statik olarak saptar. Bir tip testinin varlığı o işlevin bütün dallarının çalıştığı anlamına gelmez.

## 1.0 sonrası

İmza değişikliği gerektiren geçişler ve eski adların kaldırılması ayrı uyumluluk kararı gerektirir.
