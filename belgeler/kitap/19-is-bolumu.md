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

## Alıştırma

Sınırı 5'ten 6'ya taşı. Hangi iki çağrıyı daha değiştirmen gerekir?
Sol iş 1…5'i, sağ iş 6…8'i alır. Sağ işin hem normal hem de hata
kolundaki başlangıcını 6 yap. İkinci satır sabit kalsın. İki sonuç yine
eşit olmalı. Bir sonucu beklerken veri de alacaksan
[kanalın dolmasını](07-gorev.md) hesaba kat. Gönderici dolu kanalda
beklerken onu birleştirmeye çalışırsan iki taraf da bekleyebilir.

[Sonraki bölüm · C'den geçiş](20-c.md)
