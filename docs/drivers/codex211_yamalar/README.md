# Kapsam dışında kalan kanıtlar

Bu koşuda tekrarlanabilir bir derleyici kusuru saptanmadı. C211 numarası
verilecek bir hata yok. Aşağıdaki örnekler performans sınırını gösteriyor.
Yüzdeler ilgili blokların komut payı, ölçülmüş süre kazancı değiller.

## Takma ad

```kem
işlev kaydır(a: Dizi<tam32>, b: &değişken Dizi<tam32>, n: tam32) {
    değişken i = 1;
    iken i < n {
        b[i] = a[i-1];
        i = i + 1;
    }
}
```

Aynı tampon iki yoldan görülüyorsa her tur önceki yazmayı okur.
Kanıt olmadan bağımsız erişim varsayımı sonucu değiştirir. Isı yayılımı
için C ve restrict kolu 512'de 120885481 ve 120885483 komut yürüttü.
Bu ölçümde beklenen kazanç yaklaşık sıfır. Genel bir ayrı tampon
varsayımı eklenmedi.

## Sahiplik ve bölge

```kem
işlev topla(a: &değişken Dizi<tam32>, n: tam32) -> tam32 {
    değişken i = 0;
    değişken t = 0;
    iken i < n {
        dizi_ekle(a, i);
        t = t + a[i];
        i = i + 1;
    }
    ver t;
}
```

Ekleme kapasiteyi aşabilir. Bir önceki veri adresinin bölge boyunca
geçerli kalacağı veya aynı başlığın yalnız çağırana ait olduğu varsayılamaz.
Ağaçta başlangıçtaki boy ve genişlik/veri bloklarının tamamı %10,2.
Yalnız bu bloklardan elde edilebilecek komut kazancı bunun altında kalır.
Verinin yüklenmesi yine gerekir. Ayırma ve kopya için libc içi ölçüm
olmadığından ayrıca bir süre kazancı çıkarmadım. Mevcut büyüme kapısının
koşulları ve bölge kuralları korundu.
