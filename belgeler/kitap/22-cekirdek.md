# Çekirdekte KEMGU

Bir aygıtın durum sözcüğünü okudun. En düşük bit hazır veriyi,
ikinci bit taşmayı bildiriyor. Önce aygıta dokunmadan kararı sına.
Sözcüğü okuyan kod mimariye bağlı kalsın. Kararı veren işlev iki
mimaride de aynı hesabı yapabilir.

## Kesmeye ayrılan işi sınırla

Kesme, aygıtın işlemciye gönderdiği bildirimdir. Kesme işleyicisi
çabuk dönmeli. Burada yalnız durumu sınıflandırıyoruz. Taşma varsa
veri hazır olsa bile önce kaybı bildiriyoruz.

<!-- kos cikis=0 -->
```kemgu
gerçekzamanlı işlev durum(s: tam32) -> tam32 {
    eğer (s & 2) != 0 { ver -1; }
    ver s & 1;
}
işlev main() -> tam32 {
    yazdir_tam(durum(0));
    yazdir_tam(durum(1));
    yazdir_tam(durum(2));
    yazdir_tam(durum(3));
    ver 0;
}
```
```cikti
0
1
-1
-1
```

`main` burada konak bilgisayardaki sınama programı. Yazdırmayı ve
bellek ayırmayı işleyicinin dışında tut. `gerçekzamanlı` işaretinin
[denetlediği maliyet](../dil/KEMGU_Dil_Tanimi_1.0.md#dt-es-003)
işlemciye bağlıdır. Gerçek bir kesmenin gecikmesini ölçmek için
aygıta ve zamanlayıcıya da bakmak gerekir.

[Çekirdek mimarisini](../KEMGU_OS_Mimari.md) incele. Ardından
[sanal makinede](../kurulum/qemu.md) seri kabuğu açarak girdi yolunu izle.

## Alıştırma 1

Üçüncü biti de kur. 4, 5, 6 ve 7 için karar nasıl değişir?

[Çözümü aç](cozumler.md#ders-22-1)

## Alıştırma 2

Sekiz olası durumun kaçında taşma var? Sayımı işleyicinin dışında tut.

[Çözümü aç](cozumler.md#ders-22-2)

## Alıştırma 3

Yeni aygıt hazır bilgisini üçüncü bitte taşıyor. Taşma biti aynı kalıyor.
Eski aygıtla farklı sonuç veren iki girdi bul.

[Çözümü aç](cozumler.md#ders-22-3)

[İlk bölüme dön](01-baslangic.md)
