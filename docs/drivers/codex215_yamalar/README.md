# C215-001 · Sonuç metni için ikinci veri alanı

Bu bir hız ve bellek bulgusu. İçerik farkı görülmedi.
Aşağıdaki örneği `build/kopya215.kem` olarak kaydet.

```kemgu
işlev yaz215(s: metin, adet: tam32) -> metin {
    değişken b = metin_baytlari(s);
    değişken d: Dizi<tam8> = dizi_olustur(adet * dizi_boyut(b));
    değişken i = 0;
    iken i < adet {
        için x: b { dizi_ekle(d, x); }
        i = i + 1;
    }
    ver metin_baytlardan(d, 0, dizi_boyut(d));
}
```

Pozitif, çarpımı tam32'ye sığan boylar için
`build/kemgu --llvm build/kopya215.kem` çıktısındaki üç çağrı aşağıda.

```llvm
%15 = call ptr @kdl_dizi_olustur(ptr %rho, i32 1)
call void @kdl_dizi_kapasite_ayarla(ptr %rho, ptr %15, i32 %14)
%63 = call ptr @kdl_metin_baytlardan_r(ptr %rho, ptr %60, i32 0, i32 %62)
```

Kaynak için bayt kopyası yok. Hedef dizinin başlığı ve verisi var.
Son çağrıda `runtime/kdl_dizi.inc` yeniden `uz + 1` bayt ayırıyor,
içeriği kopyalayıp NUL ekliyor. Liste birleştirmedeki genel yol da
aynı işlemi yapıyor. Yalnız sonucun kendisi kadar bellek isteyen
istemciler için bu fark önemli.

## Yama önerisi

Mevcut bayt görünümü çözümlemesinin ters yönünde, yalnız yerel
ve kaçmayan tampona uygulanacak bir indirme öneriyorum.

1. Başlangıç sıfır, uzunluk son dizi boyu ve hedef dizi yeni olmalı.
   Son çağrıdan sonra dizi okunmamalı, yazılmamalı ve başka bir adla
   yaşamamalı. Bilinmeyen çağrıya, alana veya kapanışa kaçarsa vazgeç.
2. Aynı sonuç bölgesinde, bilinen son boy için sonlandırıcı dahil
   yeterli alanı geniş aritmetikle bir kere ayır. Başlığı yerel tut.
   Dizi büyümesi veya bölge değişimi ihtimalinde eski yolu koru.
3. Son baytı sıfırla ve saklama alanını sonuç olarak döndür. Taşma,
   kırpma, boş metin ve tahliye davranışını mevcut yolla karşılaştır.

İki ayırt edici olumsuz örnek gerekir. Son çağrıdan sonra diziye
yazma önceki metni değiştirmemeli. Başlangıcı sıfırdan farklı kesit
kaynak önekiyle dönmemeli. Ayrıca tam kapasite, bir bayt eksik kapasite
ve gömülü NUL sınanmalı. Derleyici ve çalışma zamanında yama uygulanmadı.
