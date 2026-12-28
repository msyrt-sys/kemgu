# Dalga 119 bulguları

## A · H1

Görevdeki 10.018, stdlib113 sayısı. sayi113 toplamı 22 uç + 13 × 3 × 2 sınır
+ 10.000 rastgele örnek. Altı kısa dalı kapatılmış geçici kopya ile ürün karşılaştırıldı.

### Olayların kaynağı

Her sürümün codegen.kem dosyasını git show ile build altında çıkarıp aynı build/kurucu
ile --llvm --tahliye, sonra clang -O0 ile derledim. İlk -O2 denemesi 60 sn sınırını
aştı. Ölçülen uygulamalarda her seferinde -O2, aynı küçük girdiler ve ilgili sürümün
sayaç eklenmiş çalışma zamanı kullanıldı. Hücreler genel / hızlı erişim sayısıdır.

| İş | 7b5b8da0 | D-1270 8e1879c9 | D-1271 2ccebe0b | D-1272 59e2e85e |
|---|---:|---:|---:|---:|
| depo | 7921 / 0 | 7921 / 0 | 7921 / 0 | 6037 / 1884 |
| sikistir | 8903 / 0 | 8903 / 0 | 8903 / 0 | 6821 / 2082 |
| dizi | 516 / 0 | 516 / 0 | 516 / 0 | 2 / 514 |
| birlesim | 514 / 0 | 514 / 0 | 514 / 0 | 0 / 514 |
| sirala | 13328 / 0 | 13328 / 0 | 13328 / 0 | 257 / 13071 |

D-1270 sayı dönüşümü ve D-1271'in henüz çağrılmayan parça işlemleri sayaçları
değiştirmedi. D-1272 ile al/yaz yerine alh/yazh çalıştığında eski sayaç bu
erişimleri görmüyordu. İki sütunun toplamı beş işte de korundu. Diğer sekiz
sayaç ve kalan altı iş değişmedi. İzinli test/olcum/olay112.tsv etkin tablo,
test/dilsinama altındaki tarihî dosya kapsam dışında.

G302 için 15 ayrı başlık ve aynı sırada çalışan ret örneklerine ek olarak her
kodda en az 25 tanı aranıyor. Önceki seçimdeki en küçük sayı LR002'nin 25
tanısıydı. Bu dalda 20. sıra 28'e yükselmişti.
