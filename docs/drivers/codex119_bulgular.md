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

## B · H3 ve H5

`python3 -B tools/derleme/dosya119.py --olc` her sürümün çıkışını, iletilerini
ve hedefin her baytını bağımsız Python beklentisiyle karşılaştırır. 3 MiB ölçümünde
dört dönüşümlü turun en düşük süreç CPU süresi ve ayrı strace koşusunun bütün
read/write çağrıları (yükleyici ve standart çıktı dahil) aşağıda. İkili veri 0…255
döngüsü, satır LF'siz x dizisi. Satır kipinde libc zaten tamponluyordu.

| İş | Önce µs | Sonra µs | Önce read/write | Sonra read/write |
|---|---:|---:|---:|---:|
| ikili_oku + ikili_yaz | 81848 | 12624 | 774 / 769 | 66 / 2 |
| kopyala | 82751 | 15043 | 774 / 769 | 66 / 2 |
| satir_oku | 79819 | 31248 | 774 / 2 | 774 / 2 |

sikistir girdisi 1037 bayt. 112'de okuma yerleşiği çağrıları 1038 → 2
(veri ve dosya sonu), büyüme 29 → 20. İlk istek 65536 iken ayrılan bayt
1224 → 65640 oldu. 4096 ile başlatınca 4200 oldu. Yazmada 64 KiB'lik
ara dizi ve NUL aralarındaki metinler kalktı. Ayırma 14 → 6, metin kopyası
536 → 0, genel erişim 6821 → 5461, hızlı erişim 2082'de kaldı.
112 ve 113 deneyleri ilk blok çağrısında bağımsız C okumasını kullanıyor.

### Çağıranlar

`git grep -nE '\b(ikili_oku|ikili_yaz|satir_oku|kopyala)\b'` ile kaynaklar,
gömülü örnekler ve belgeler incelendi. Dizi, ekran, bellek ve sıkıştırmanın
kendi kopyala işlevleri ayrı. Doğrudan kullanım sonuçları aşağıda.

- test/bellek_bitti/uclar.kem iki sürümde izin 000 dahil rc 0, stdout boş.
  test/stdlib/test_dosya.kem ikisinde de dosya testlerinin geçtiğini yazdı.
- test/programlar110/sikistir.kem aynı 1037, 542, 6, 5, 130 satırlarını verdi,
  hedefler cmp ile aynı. dilsinama110_cekirdek.py içindeki okuma C ile eşit.
- tests/drivers/fs/ext2_{meta,buyuk}_test.kem iki sürümde debugfs ile 1024 ve
  4096 bayt blok, bozuk imza ve bozuk çift dolaylı blok denetimlerini geçti.
  16 MiB SHA-256 her ikisinde 30b726c8cf38e211ca52d59ceea592af70a7ebd1daaae1e1de03e3c6b52b79ec.
- test/stdlib/dalga113/karsilastir.kem.in iki sürümde 10.018 örneği geçti.
  olcum113.py yazma örneği 1037 döndürdü, iki hedef de girdiyle aynı.
  belgeler/stdlib/dosya.md satır döngüsü ve kopyalama parçalarının davranışı
  dene.kem.in ile sınandı.

Belgeden alınan satir_say gövdesi ve kopyala ifadesi ayrı bir denemede de
çalıştırıldı. Her iki sürümde 3 satır, 7 bayt ve aynı yedek (a, CR, LF, LF, son).
test/bare_metal içindeki satir_oku işlevleri C UART okuyucuları.

### KEMGU-OS bağlama sınırı

Dalga 117'yi içeren e4c070e5 ile doğrudan ELF bağlantısında ld.lld dört eksik
simge bildirdi. kdl_dosya_var_mi için mevcut kullanıcı aracı gövdesini aldım.
117 parça yazmasını çağrı içinde tamamlıyor. Yalnız test kopyasındaki bosalt_kapat
için kdl_dosya_yaz ile boş metin göndermek yerine sıfır baytlık parça yazdım.
kdl_dosya_dizin_listele ve kdl_metin_gecerli olmadığı için test kopyasında dizin
listeleme hata döndürüyor. Konukta bu yol sınanmadı. Dört hedef işlevin gövdeleri
ve Dalga 117 çalışma zamanı aynı kaldı. Bağımsız stdlib modülünü uyarlamasız
bağlamak için bu dört simge çalışma zamanında tamamlanmalı. Bu bir bağlama eksiği.
Derleyici kusuru saptanmadı.

ARM'da ek RAM diski olmayan ilk denemede /ram yazması 1 döndürdü. Kalıcı
deney, konuğa özel FAT imajında ARM için /ev, x86 için /diskler/usb0p2
kullanıyor. Dört işlev altı baytlık a, CR, LF, b, NUL, 255 örneğinde yazma
ve kopya uzunluğu, her bayt, ilk satır ve ikinci satırın NUL hatası ile sınandı.
