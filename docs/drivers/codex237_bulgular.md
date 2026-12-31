# Dalga 237 · Kitaplık hızı

- Aynı koşuda C’yi en az %3 geçen KEMGU ölçümlerinin sayısı 53’ten 55’e çıktı. Toplam 90 satırın 35’i eşiğin altında.
- JSON tamsayı okumasında 10 baytlık girdi 10,83 → 7,80 ns, 19 baytlık girdi 18,84 → 15,20 ns oldu.
- Küçük girdide en yüksek süre artışı %2,01 oldu. Beş modüldeki 115 genel bildirim değişmedi.
- İki ek turdan sonra 32 KiB küme hâlâ en büyük açık. KEMGU 53.048 ns, C 6.904 ns harcadı.
- Kit237, 41 kaynak ve 4 kayıt bozmasını 22,37 saniyede yakaladı. Süre sınırı 60 saniye.

## Önce ve sonra

[Dalga 232](codex232_lig.tsv) ölçümünde eşiğin altındaki [37 satır](codex237_sira.tsv) 14 farklı işe ait. Birincil neden 14 satırda ayırma ve kopyalama, 12’sinde dönüşüm, 8’inde arama ve 3’ünde genel eşitlik. Nedenler kaynak incelemesine dayanıyor. Tek başına bir maliyetin süre payını göstermiyor.

Aşağıda [son ölçümdeki](codex237_lig.tsv) taban süresi / yeni süre oranları var. 1,030 altını kazanç saymadım. C ile karşılaştırma ayrı bir eşik. Örneğin 64 baytta uzun desen araması tabana göre 1,306 kat hızlandı ama C’nin 10,83 ns süresine karşılık 10,53 ns ile %3 sınırına ulaşmadı.

| İş | Küçük | Orta | Büyük |
|---|---:|---:|---:|
| Tablo kurma | 1,169 | 1,279 | 1,266 |
| Tablo büyütme | 1,075 | 1,097 | 1,132 |
| Tekrarsız dizi | 1,021 | 1,011 | 1,041 |
| Uzun desen arama | 1,306 | 1,186 | 1,087 |
| Metin sıralama | 1,020 | 1,109 | 1,085 |
| Liste birleştirme | 1,064 | 1,040 | 0,986 |
| JSON tamsayı okuma | 1,077 | 1,388 | 1,239 |
| JSON kesir okuma | 1,041 | 1,034 | 1,104 |
| Düzenli ifade arama | 1,055 | 1,035 | 1,023 |

C’ye karşı eşiği yeni geçen iki satır `-987654321` ve `8123456789123456789`. Tabanın kazandığı satırlardan kayıp yok. Küçükte en yüksek artış başarısız metin aramasında 15,95 → 16,27 ns. Büyük listede 1152 → 1168 ns. Orta boy artan dizide aynı sıralama gövdesi 0,950 kat çıktı. Paylaşımlı makinedeki küçük farklar bir sonraki koşuda değişebilir. [İlk turda](codex237_ilk.tsv) 57, altılı taramadan hemen sonra 56 satır eşiği geçmişti. Son sayımda yalnız beş modülün birlikte ölçüldüğü koşuyu kullandım.

## Hangi yollar kaldı?

1. Liste birleştirmede ayraçlar dahil çıktı boyundan yararlandım. 4–64 parçada doğrudan eklemeyi sadeleştirdim. 3 veya 65–128 parçada ortalama en az 16 baytsa ara bayt dizisi kalktı. 65 kısa parçada koşulsuz ekleme 295,22 → 510,91 ns oldu. 256 parçada üç boy da kaybetti. Bu girdiler eski yolda kaldı. Büyük tekrarları katlayarak kopyalama iki bağlantı sırasıyla 11368 → 13632 ns çıktığı için geri alındı.
2. Tablo ilk boş yuvaya doğrudan yazıyor. Çakışmada kalan yuvaları birer kez geziyor, silinmiş ilk yuvayı saklıyor. Arama, iki tekil yoklamadan sonra toplu taramaya geçiyor. Metin aramasında ilk ve son baytın belirlediği aday konumu KMP’ye aktarılıyor. Sıralamada ilk iki bayt için önce eşitlik sınanıyor. Düzenli ifadede canlı eşleşme yokken ilk dolu parçanın maskesi ilk adayın konumunu veriyor.
3. JSON okuyucusu sekiz rakamı birlikte doğruluyor ve kalan basamakları tek tek okuyor. Kesir için birikmiş tam kısmı kullanıyor. 19 rakamda son basamak öncesi taşma sınaması ve hata yolu korunuyor. Örtüşen JSON dizgisi taraması ve Türkçe i denemesi eşiği geçmedi. Kod noktalarında dörtlü ASCII taraması kısa karma metni 26,58 → 28,48 ns geriletti. Üçünü de çıkardım.

## Ek turlar ve kalanlar

[Ek ölçümler](codex237_ek.tsv) ilk tur sonundaki 7ce1c565c ile karşılaştırılıyor. İkinci turda en gerideki üç satır 32 KiB küme, 64 bayt tablo kurma ve 2 KiB büyütmeydi. Üç sayacı bir tamsayıya toplamak kümede 53792 → 850752 ns oldu. Kova seçiminde ikinin kuvveti sınamasını değiştirmek iki tabloda da %1’i geçmedi.

Üçüncü turda üçüncü tekil yoklamayı kısa zincirde 5,95 → 6,78 ns yüzünden çıkardım. En az 64 öğeli dizilerde sonuç öneki 512 öğeyi geçene kadar altı adayı birlikte taradım. Aynı gruptaki tekrarları ve ardışık eşitleri ayıklayan son sürüm 58384 → 56096 ns oldu. İlk görülme sırası korunuyor. Genel türde eşitlik dışında bir işlem gerekmiyor.

Kalan 35 satırdan en düşük üç C/son oranı kümede %13,01, kısa tablo kurmada %19,94 ve orta boy büyütmede %20,04. [C237-001–004](codex237_yamalar/README.md) genel eşitlik, metin biriktirme, bayt kopyası ve tablo yazmaları için küçük derlenebilir örnekler içeriyor. Bunlar ölçülmemiş kod üretimi önerileri. Derleyici kaynağında değişiklik yok.

## Yeniden ölçüm ve denetim

```sh
/home/msyrt/sinirli.sh taskset -c 18 python3 -B tests/kit237/kiyas237.py 983d47997
/home/msyrt/sinirli.sh make -j2 -f Makefile -f tests/drivers/Makefile.drivers calistir_kit237
```

Lig215’in C karşılıkları, taban ve güncel gövdeler aynı çalıştırılabilir dosyada. CPU 18’de iş parçacığı süresi ölçüldü. Her iki bağlantı sırasında 25 süreç, süreç başına dönüşümlü beş tur ve her kolun en kısa süresi kullanıldı. İşlevler üç kolda da 64 bayta hizalandı. Küçük yerinde sıralamada 256 ayrı kopya saatin dışında hazırlandı, her çıktı karşılaştırıldı. Boylar 64, 2048 ve 32768 bayt. Sayılarda TSV alanı gerçek metin boyunu gösteriyor.

Kit237 canlı süre yerine kayıtlı 90 satırın tamlığını, oranlarını ve küçük girdi sınırını denetliyor. Kaynakları ayrıca derleyip Python sonuçlarıyla karşılaştırıyor. Denetimler arasında silinen yuva, sarma, 15 grup içi eş çifti, geçersiz rakamlar, tam64 sınırı, 128 başlangıçta düzenli ifade ve satır sonları var. [İlerleme kaydı](../../otomasyon/chatgpt/codex237_ilerleme.md) kapı sonuçlarını ve elenen denemeleri içeriyor.

## Kapanışta kalan denetim

`calistir_belge154` tabanda ve son sürümde örnekler kılavuzuna ait aynı yedi hatayı verdi. Dizin kaydı eksik ve denetçi altı yerde `--dosya` seçeneğinin kaynağını bulamıyor. [C237-005](codex237_yamalar/README.md) kapsam dışındaki iki düzeltmeyi ve bellekteki doğrulamayı gösteriyor. Belge bağlantıları ile Belge154’ün ayrı bozma sınamaları geçti.
