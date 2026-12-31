# İki görevle bir toplam bul

Bir sayacın son değerini iki görev aynı anda değiştirirse hangisinin
önce yazacağını bilemezsin. Burada her görev kendi aralığını toplar.
Ana görev önce iki işi de başlatır. Sonuçları yalnız o birleştirir.

## İki sonuç, tek yazıcı

`aralık(a, b)` ilk sınırı içerir, son sınırı dışarıda bırakır.
Böylece 5 yalnız sağdaki toplamda yer alır. İlk görev başlayıp
ikincisi başlayamazsa ilkini yine beklemeliyiz. Örnekte o durumda
sağdaki toplamı ana görev hesaplar.

<!-- kos cikis=0 -->
```kemgu
işlev aralık(a: tam32, b: tam32) -> tam32 {
    değişken i = a;
    değişken s = 0;
    iken i < b {
        s = s + i;
        i = i + 1;
    }
    ver s;
}

işlev toplam() -> tam32 {
    eşleş görev_başlat(|| aralık(1, 5)) {
        hata(m) => { ver aralık(1, 9); }
        tamam(sol) => {
            eşleş görev_başlat(|| aralık(5, 9)) {
                hata(m) => { ver görev_birleştir(sol) + aralık(5, 9); }
                tamam(sağ) => {
                    değişken a = görev_birleştir(sol);
                    değişken b = görev_birleştir(sağ);
                    ver a + b;
                }
            }
        }
    }
}
işlev main() -> tam32 {
    yazdir_tam(toplam());
    yazdir_tam(aralık(1, 9));
    ver 0;
}
```
```cikti
36
36
```

İlk satırda 10 ile 26'nın toplamını, ikinci satırda aynı hesabın tek
görevli sonucunu gördün. Bu kadar küçük bir işte görev kurmanın maliyeti
toplamayı aşabilir. İş büyüdüğünde önce sonuçları, sonra süreleri karşılaştır.

Birleştirmeden önce kanalı oku. Gönderici dolu kanalda beklerken
onu birleştirmeye çalışırsan iki taraf da bekleyebilir.
[Kanalları yeniden incele](07-gorev.md).

## Alıştırma 1

Bölme sınırını 5’ten 6’ya taşı. Sağ görevin başlayamadığı yolu da güncelle.
İki toplam eşit kalıyor mu?

[Çözümü aç](cozumler.md#ders-19-1)

## Alıştırma 2

Sol işin aralığı boşsa iki parçanın toplamı ne olur?

[Çözümü aç](cozumler.md#ders-19-2)

## Alıştırma 3

Kapasitesi bir olan kanaldan önce 10, sonra 26 al.
Gönderici ikinci sayıyı yazarken bekleyebilir. Hangi adımı sona bırakırsın?

[Çözümü aç](cozumler.md#ders-19-3)

[Sonraki bölüm · C'den geçiş](20-c.md)
