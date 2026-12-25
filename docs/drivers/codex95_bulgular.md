# Dalga 95 · Kural başına sabotaj

## Sessiz kabul ve C95

Bu taramada dil tanımına göre yeni bir sessiz kabul doğrulanmadı. Yeni C95 kaydı yok. Garanti tablosunda önceden `ACIK` olan G109 girdisi (`B goze adresi buyume`) aynen duruyor. DT-BEL-001, dizi öğesinin adresinden eski değerin okunmasını tanımlıyor. Bu çalışma derleme kararını ölçüyor. Başvurunun büyümeden sonra hangi değeri okuduğunu sınamıyor.

## H3 · Sonuç

| Nokta türü | Sayı | Yakalandı | Gizli | Değişti | Aynı | İz yok |
|---|---:|---:|---:|---:|---:|---:|
| Tanı | 547 | 473 | 43 | 8 | 9 | 14 |
| Muafiyet | 42 | 25 | 0 | 6 | 9 | 2 |
| Üretilen denetim | 12 | 12 | 0 | 0 | 0 | 0 |
| Toplam | 601 | 510 | 43 | 14 | 18 | 16 |

İlk yüzeyde 388 yakalama vardı. Yeni 122 ret ve 122 kabul ikiziyle 510'a çıktı. Dört modül dosyası da tek başına kabul ediliyor. Her ret tam bir tanı üretiyor ve beklenen nokta kapatılınca kabul ediliyor. İlk ölçümün tablosu 33b67c4d commit'inde.

**C7 kısmen açık.** 75 etkin nokta için tek başına kararı değiştiren çift bulunamadı. [Tekil ölçümler](../../tests/kural/tekil.tsv) her biri için bir tanık ve iki sonucu veriyor. Örneğin 265027626 kapatılınca aynı satırdaki T013 yerini T001'e bırakıyor. 1222284076 ve 1372832406 aynı konuma T040 yazıyor. Birini kaldırınca diğeri kalıyor ve döküm değişmiyor.

İlk 38 izsiz noktadan 22'sine ulaşıldı. Kalan 16 noktaya [üçer ayrı kaynak biçimi](../../tools/kural/denemeler.py) ve [gerekçe](../../tests/kural/izsiz.tsv) ayrıldı. Bu deneyler evrensel erişilemezlik kanıtı sunmuyor. Örneğin 2023447689 için yedek P000 ancak sayaç pozitif, ayrıştırıcı tanı listesi boşken yazılabilir. Üç eksik girdide de kodlu tanı kaydedildi.

## Yöntem ve sınırlar

- [Envanter](../../tests/kural/noktalar.tsv) satırdan bağımsız işlev, kod ve yerel sıra kimliğini, ateşleyen girdi sayısını, ilk yakalayan testi ve sınıfı içerir. Dinamik kodda yardımcı adı veya değişken görünür. Yardımcı ve çağrı noktaları ayrı sayıldığı için nokta sayısı benzersiz dil kuralı sayısı değildir.
- Kopya aynı derlemede `--kural iz`, `--kural ,N,` ve `--kural ,N,M,` kiplerini destekler. Kaynak kayması deneyi yorumun yeni kimlik üretmediğini doğrular. Tanı kaydı biçimi değişirse işaretleyici kapsanmayan eklemede durur. Muafiyet listesi elle seçilmiştir. AST dağıtımı, güvenli indis önkoşulları ve döngü kesicileri kapsam dışıdır.
- Sıfır sabotajda asıl ve geçici derleyicilerin çıkış kodu, standart çıktısı ve hata akışı karşılaştırılır. Bozma arşivindeki 17.982 kaynak tanı kipinde kullanılır. Diğer kabul edilen kaynaklarda LLVM de karşılaştırılır. İzlemeden sonra yalnız ateşlenen nokta ve girdi çiftleri yeniden derlenir.
- Tanıda ret → kabul, muafiyette kabul → ret aranır. Aynı satırdaki ikinci tanı reddi korursa sınıf gizlidir. Diğer döküm farkları değişti, eşit kalanlar aynı olarak kaydedilir. Birden çok girdi varsa tablodaki öncelik yakalandı, gizli, değişti, aynı sırasındadır.
- 498 derleyici hükmü ve 12 ayrı LLVM yapı denetimi vardır. Sıfıra bölme, kaydırma ve şerit için ilgili panik çağrısı aranır. Dizi ile Unicode kod noktası işlemlerinde denetimli çağrı geçici IR'da aynı imzalı etkisiz bir işleve yönlendirilir. İlgili çağrı azalmadan yakalama sayılmaz. Clang her noktanın iki çıktısını da ARM64 nesnesine çevirir. Sabotajlı program çalıştırılmaz. Bu ölçüm çalışma zamanı içindeki UTF-8 bayt doğrulamasının tamamını kapsamaz.

## Ek ölçümler

- [500 çift](../../tests/kural/ciftler.tsv) için tohum 95. Aynı girdide tek tek kapatıldıklarında ret korunuyor ve en az bir nokta genel tabloda da gizli. Birlikte 9 kabul, 491 farklı tanılı ret görüldü. Bunlar tekil kapsama eklenmedi.
- [Konum tablosu](../../tests/kural/konumlar.tsv) konum beklentisi olan 1.071 ret girdisini gösterir. Çıktı yazılırken satır veya sütun bir artırılır. Dökümde her konumun tam beklenen yönde değiştiği de sınanır. Satırı 1.071, sütunu 1.030 girdi yakaladı. Dil tanımındaki 41 örnek sütunu serbest bırakır. Altın sonuç, döküm ve insan iletisi aynı dosyayı ölçebildiğinden sütundaki test sayıları toplanmaz.

## Yeniden çalıştırma

```sh
make -j4 -f Makefile -f tests/drivers/mk/95-kural.mk calistir_kural_korpus
make -j4 -f Makefile -f tests/drivers/mk/95-kural.mk calistir_kural_sabotaj
```

Kısa kapı dil tanımına, uzun tarama geniş takımın `dalga57-derle` bağımlılığına bağlı. Varsayılan dört iş, üst sınır sekiz. `tools/kural/olc.py --rapor build/olcum95.tsv` yeni ölçümü karşılaştırmadan önce incelemek için kopyalar. Kapı beklenen tabloları kendiliğinden güncellemez. Kaynaklar ve ikili her koşumun kendi geçici dizininde temizlenir.

## 1.0 sonrası

Bu koşumda H2 ve H3 dışında çalışma yapılmadı.
