# Bir rota bul

Üst sırada başlangıç (`S`), geçiş ücreti dokuz olan bir kare ve hedef
(`H`) var. Alt sırada üç ucuz kare var. Bir noktaya ya da hedefe
girmek bir birim tutar. Başlangıç ücretsiz. Hangi yoldan gidersin?

```text
S9H
...
```

[Orta boy örnekler](../../examples/orta/README.md) içinden rotanın
giriş dosyasını sıfırdan yazacağız. Boş bir `build/rota.kem` aç.
Her adımda dosyanın tamamını yeni kutuyla değiştir. Yardımcı modüller
depoda hazır. Şu komutları depo kökünde her adımda tekrarla.

```sh
build/kemgu --check build/rota.kem
build/kemgu --llvm build/rota.kem > build/rota.ll
clang -O1 build/rota.ll build/kdl_runtime.o -pthread -lm -o build/rota
build/rota
```

## Satırları ayır

Önce haritayı bellekte kur. [Ortak modüldeki](../../examples/orta/ortak.kem)
`üç` üç metni birleştirir. `satırlar` satır sonlarından böler.
Bu haritada her simge tek bayt tutar. Dolayısıyla ilk satırın bayt
sayısı sütun sayısını verir.

<!-- kos cikis=0 -->
```kemgu
kullan examples::orta::ortak::*;
işlev main() -> tam32 {
    değişken g = satırlar(üç("S9H", kod_metin(10), "..."));
    yazdir_tam(metin_uzunluk(g[0]));
    yazdir_tam(dizi_boyut(g));
    ver 0;
}
```
```cikti
3
2
```

## Uçları bul

[Harita modülünden](../../examples/orta/rota/harita.kem) yapıyı ve
`yükle` işlevini al. Satırları uç uca koyunca kareler üstte 0, 1, 2
ve altta 3, 4, 5 diye numaralanır. `uç` dizisinde −1 henüz
bulunmayan kare demektir. `yükle` aynı dizinin öğelerini değiştirir.
Hata dönerse uçları kullanma.

<!-- kos cikis=0 -->
```kemgu
kullan examples::orta::ortak::*;
kullan examples::orta::rota::harita::*;
işlev göster(s: metin) {
    değişken g = satırlar(s);
    değişken h = Harita {
        en: metin_uzunluk(g[0]), boy: dizi_boyut(g),
        simge: doldur(0, 0), uç: [-1, -1]
    };
    değişken sorun = yükle(h, g);
    eğer sorun != "" {
        yazdir_metin(hata_yaz(sorun));
    } değilse {
        yazdir_tam(h.uç[0]);
        yazdir_tam(h.uç[1]);
    }
}
işlev main() -> tam32 {
    göster(üç("S9H", kod_metin(10), "..."));
    göster("S..");
    ver 0;
}
```
```cikti
0
2
HATA uç
```

## Bedeli hesapla

[Arama modülü](../../examples/orta/rota/arama.kem) Dijkstra yöntemini
kullanır. [Öncelik kuyruğu](../../examples/orta/rota/kuyruk.kem) sıradaki
kareler arasından toplam bedeli en düşük olanı verir. Bir komşuya daha
ucuza ulaşırsan geldiğin kareyi `önceki` dizisine yazarsın. Bedel
eşitse yalnız yol sayısını artırırsın. Her adımın bedeli pozitif olduğu
için hedef kuyruktan çıktığında daha ucuz bir yol kalmamıştır.

İki adımlı yol 9 + 1 tutar. Alt sıradan gidersen 1 + 1 + 1 + 1 ödersin.
`#` duvardır. İkinci denemede yol yoktur.

<!-- kos cikis=0 -->
```kemgu
kullan examples::orta::ortak::*;
kullan examples::orta::rota::harita::*;
kullan examples::orta::rota::arama::*;
işlev bedel(s: metin) -> metin {
    değişken g = satırlar(s);
    değişken h = Harita {
        en: metin_uzunluk(g[0]), boy: dizi_boyut(g),
        simge: doldur(0, 0), uç: [-1, -1]
    };
    değişken sorun = yükle(h, g);
    eğer sorun != "" { ver hata_yaz(sorun); }
    değişken n = dizi_boyut(h.simge);
    değişken önceki = doldur(n, -1);
    değişken sayı = doldur(n, 0);
    değişken tutar = ara(h, önceki, sayı);
    eğer tutar < 0 { ver hata_yaz("yol"); }
    ver ondalık(tutar);
}
işlev main() -> tam32 {
    yazdir_metin(bedel(üç("S9H", kod_metin(10), "...")));
    yazdir_metin(bedel("S#H"));
    ver 0;
}
```
```cikti
4
HATA yol
```

## Yolu çiz ve komut satırına bağla

`izle` hedeften başa doğru 2, 5, 4, 3, 0 karelerini toplar. Beş
kare arasında dört adım var. [Doğrulayıcı](../../examples/orta/rota/dogrula.kem)
bu yolu baştan yürür ve bedeli yeniden hesaplar. `tarif` aynı yöndeki
adımları gruplar. `çiz` ara karelere yıldız koyar.

Şimdi `bedel` yerine tüm raporu veren `işle` işlevini yaz.
[Okuyucu](../../examples/orta/girdi.kem) tek metin veya `--dosya YOL`
bekler. İlk çalıştırmada argüman vermeyip hata yolunu da dene.

<!-- kos cikis=0 -->
```kemgu
kullan examples::orta::ortak::*;
kullan examples::orta::rota::harita::*;
kullan examples::orta::rota::arama::*;
kullan examples::orta::girdi::*;

kullan examples::orta::rota::dogrula::*;

işlev işle(s: metin) -> metin {
    değişken g = satırlar(s);
    değişken h = Harita {
        en: metin_uzunluk(g[0]),
        boy: dizi_boyut(g),
        simge: doldur(0, 0),
        uç: [-1, -1]
    };
    değişken sorun = yükle(h, g);
    eğer sorun != "" {
        ver hata_yaz(sorun);
    }
    değişken n = dizi_boyut(h.simge);
    değişken önceki = doldur(n, -1);
    değişken sayı = doldur(n, 0);
    değişken tutar = ara(h, önceki, sayı);
    eğer tutar < 0 {
        ver hata_yaz("yol");
    }
    değişken iz = doldur(n, 0);
    değişken yol = izle(h, önceki, iz);
    eğer doğrula(h, yol, tutar) == yanlış {
        ver hata_yaz("iz");
    }
    değişken özet = birikim();
    dizi_ekle(özet, metin_birlestir("bedel ", ondalık(tutar)));
    dizi_ekle(özet, metin_birlestir("adım ", ondalık(dizi_boyut(yol) - 1)));
    dizi_ekle(özet, metin_birlestir("yol ", ondalık(sayı[h.uç[1]])));
    dizi_ekle(özet, tarif(h, yol));
    dizi_ekle(özet, çiz(h, iz));
    ver birleştir(özet, kod_metin(10));
}

işlev main() -> tam32 {
    eşleş girdiyi_oku() {
        tamam(s) => {
            yazdir_metin(işle(s));
        }
        hata(neden) => {
            yazdir_metin(hata_yaz(neden));
        }
    }
    ver 0;
}
```
```cikti
HATA girdi
```

Artık [bitmiş giriş dosyasıyla](../../examples/orta/rota/ana.kem)
aynı programı çalıştırıyorsun. Bash’te `build/rota $'S9H\n...'` yaz.
Burada satır sonunu kabuk üretir. Aşağıdaki çıktı bir kez aşağı,
iki kez sağa ve bir kez yukarı gitmeni söyler.

```text
bedel 4
adım 4
yol 1
D1 R2 U1
S9H
***
```

## Kendi programını dene

[Üç kısa proje](../../examples/okur/README.md) aynı yapı taşlarını
kullanıyor. Mozaikte karelerin renklerini ayrı bir dizide güncelle.
Sandıkta son sırayı paylaşan adayların elenme sırasını izle.
Sudoku’da her denemeden sonra hangi üç dizinin eski hâline
döndüğünü bul.

## Alıştırma 1

Üst satırı `S..`, alt satırı `.H` olan bir harita kur. Aramayı
başlatmadan `yükle` işlevinin verdiği hata adını yaz.

[Çözümü aç](cozumler.md#ders-18-1)

## Alıştırma 2

`S#H` tek satır olsun. Harita yüklenebiliyor mu? Hedefe
ulaşılamıyorsa `ara` işlevinin verdiği sayıyı yaz.

[Çözümü aç](cozumler.md#ders-18-2)

## Alıştırma 3

Dersin ilk haritasında 9 yerine 3 yaz. En ucuz geçişin bedelini
ve bu bedelle hedefe varan yolların sayısını ayrı satırlarda göster.
İki adımlık yolu seçmek sonucu nasıl etkiler?

[Çözümü aç](cozumler.md#ders-18-3)

[Sonraki bölüm · İki görevle bir toplam bul](19-is-bolumu.md)
