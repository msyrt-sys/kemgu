# Dalga 266 · Kitaplık tutarlılığı
- Üç gereksiz paniği giderdim. Sonucu sığmayan işlemler hâlâ panik veriyor.
- 13 eski kaydı inceledim, 20 işlev grubunun sınırlarını karşılaştırdım.
- 20 günlük program 99 girdiyi geçti. Yeni kapı 42 bozmayı yakaladı.
- Eski 52 başvuru programının çıktısı aynı. Yeni yardımcılar örnek modülünde.

## Önce ve sonra

| Girdi | h0/k120 | Bu dal |
|---|---|---|
| ekok(0, 0) | sıfıra bölme | 0 |
| ekok_dizi([50000, 50001, 0]) | ara çarpım taşıyor | 0 |
| ekok_dizi([0, −2147483648]) | mutlak değer taşıyor | 0 |
| obeb_dizi([−2147483648, 2]) | mutlak değer taşıyor | 2 |
| ekok(50000, 50001) ve sıfırsız dizi karşılığı | taşma paniği | taşma paniği |
| obeb_dizi([−2147483648]) | taşma paniği | taşma paniği |

**Sürüm notu** · İki sıfırın EKOK'u artık 0. Dizi EKOK'unda sıfır
hangi konumda olursa olsun sonuç 0. Bunun maliyeti sıfırsız girdide
bir ek doğrusal tarama. Dizi OBEB'inde mutlak değer yalnız sonda
alınıyor. Genel imzalar aynı. Ölçülen kazanç doğru sonuç sayısı,
bu çalışmada hız kazancı ölçülmedi.

[İlk durum](codex266_acik.md) ve [işlev tablosu](codex266_esler.md)
sınır davranışlarını ve ad farklarını gösteriyor. İlk iki yeni kayıtta
[dizi EKOK](codex266_yamalar/C266-001.md) ve
[dizi OBEB](codex266_yamalar/C266-002.md) için küçük örnekler var.

## Ölçüm ve ek turlar

Depo kökünden `make -j2 -f Makefile -f tests/drivers/Makefile.drivers calistir_tutar266`
ile 60 saniyelik kapı çalışır. Konak ARM64 Linux, derleyici build/kemgu.
Python math, statistics, bisect, datetime ve Fraction ile bağımsız
sonuçlar üretildi. Aritmetik ve sözleşme sınamaları 127 satır, eş
işlevler 154 satır denetliyor. Beklenen paniklerde sinyal ve iki
tanı satırı da denetleniyor. Bozmalar geçici kaynak kopyasında derleniyor.

| Tur | Ayırt edici girdi | Yakalanan bozma |
|---|---|---|
| İlk | 20 programda olağan, sınır, geçersiz | Program başına bir değişiklik 20/20. Üç istatistik işlevini birbiriyle değiştirme 0/6 |
| İkinci | 1,1,3,8,37 ile ortanca 3, ortalama 10, tepe değer 1 | Aynı altı değişiklik 6/6. Üç iç hesap hatası 0/3 |
| Üçüncü | Çift boy, geniş toplam, eşit sıklık ve 15–17 öğe | Üç iç hata 3/3 |
| Ek sınırlar | Saat, basamak sayısı, 2³² çapraz çarpım | Ortak yardımcılar 6/6 |

Yedi kitaplık bozmasıyla toplam 42. Taban commit'ine erişilen ağaçta
`python3 -B tests/tutar266/uyum.py` eski kaynak ve beklenen çıktıları
Git'ten okur. Eski ve yeni çalıştırmada 52 programın kaynak, çıkış,
stdout ve stderr özeti birebir aynı. Diğer örnek kümelerinin kâhinleri
ve kapı sonuçları [ilerleme kaydında](../../otomasyon/chatgpt/codex266_ilerleme.md).

## Kalanlar

- [Günlük araçlar](../../ornekler/gunluk/README.md) sayilar, dakika,
  saat ve denk_mi işlevlerini paylaşıyor. Bunların genel kitaplıkta
  yayımlanması için [C266-003](codex266_yamalar/C266-003.md) kapsamındaki
  sözleşme ve envanter değişiklikleri gerekiyor.
- C260-002 ve C260-003 için güncel başvuru doğru. Kapsam dışındaki eski
  sözleşmede başarı devamı ve bileşen eşitliği düzeltmeleri bekliyor.
  Ağ modülü istemciyle sınırlı. JSON metninde U+0000 reddi sürüyor.
- Derleyici kusuru gözlenmedi. Tam, geniş ve dayanıklılık takımları
  çalıştırılmadı. Geniş koşum kaydına bağlı denetimler entegrasyona kaldı.
