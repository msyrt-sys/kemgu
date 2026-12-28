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

## C · Derleme süresi

Aynı çekirdekte sırayla yeni/tohum ve tohum/yeni, ardından sabit iş birimi
çalışır. Her süreç için /usr/bin/time %U kullanılır. taskset ile 0-19 maskesi
verildiğinde hızlı 0xd85 (5–9, 15–19), yalnız 0-4,10-14 verildiğinde 0xd87
seçildi. Her çiftte işlemci aynı, çiftler arasında aynı türden bir sonraki
işlemciye geçilir. Kısa sentetik girdilerde %U'nun yüzde bir saniyelik çözünürlüğü
yetmediği için 20000/5000 ölçek ve mutlak felaket kontrolleri korunuyor.

Yeni/tohum kararında üç sayının ortancası alınır. Bunlar en küçük sürelerin
oranı, ardışık çiftlerin oranlarının ortancası ve her iki sıranın toplamları
üzerinden hesaplanan oranların ortancasıdır. Sınıra yakın değerlerde 10 çiftten
20 ve gerekirse 25 çifte çıkılır. İlk denemede üç kestirimin ikisini sıra
başına minimumdan almak yükte %15 ek işi --llvm'de 1,067 gösterdi ve kaçırdı.
Son sürümde eski hatayı temsil eden iki aykırı minimumla öz sınama var.

Sabit iş birimi ve 3,236 / 1,817 referansları değişmedi. Küçük iş birimi
önbelleğe sığıyor. Aynı kabuk girdisindeki ortak yavaşlamayı yalnız
sure_taban.json içindeki SHA-256 ile birebir uyuşan kurucu ile düzeltiyoruz.
Kurucunun iş birimine oranı referansı aşınca ürün oranını aynı katsayıya
bölüyoruz. Ham değerler de raporda kalır. Bu ikilide yeni/tohum eşiği
eşit süreyle %15 artışın orta noktası 1,075. Başka bir ikilide düzeltme
uygulanmaz ve eski eşikler geçerlidir. Bu nedenle tohum ya da araç zinciri
değişince yük altında yeniden ölçüm gerekir. Otomatik taban yenileme yok.

Deney için test/olcum/derleme_harness.sh ile aynı UEFI_YALNIZ_DERLE=1
kabuk girdisi, ardından
`KEMGU_OLCUM_AYRINTI=1 python3 -B test/olcum/deney119.py <comb.kem> --yuk N`.
yavas119.c gerçek derleyiciyi çalıştırır, wait4 ile kullanıcı süresini ölçer
ve bunun %15'i kadar ek kullanıcı CPU zamanı tüketir. Çıkış hatasını korur.
Süre çarpımı veya uyutma yok. Yük üreticisi yalnız kendi çocuklarını sonlandırır.

İlk dört satır 97dbe635 kabuk girdisiyle. Son dört satır e4c070e5 ile
üretilen, kapının kullandığı comb.kem ile bayt bayt aynı girdide.

| Ek süreç | Sistem yükü, başlangıç → son | İkili | --llvm | --check | Karar |
|---:|---|---|---:|---:|---|
| 12 | 41,19 → 40,81 | ürün | 0,942 | 1,000 | geçti |
| 12 | 40,81 → 46,16 | %15 ek iş | 1,125 | 1,180 | ikisi de ret |
| 0 | 46,16 → 38,33 | ürün | 1,011 | 1,023 | geçti |
| 0 | 38,33 → 33,68 | %15 ek iş | 1,135 | 1,137 | ikisi de ret |
| 0 | 32,80 → 31,61 | ürün | 1,010 | 0,977 | geçti |
| 0 | 31,61 → 28,74 | %15 ek iş | 1,133 | 1,136 | ikisi de ret |
| 12 | 28,52 → 48,21 | ürün | 1,017 | 1,000 | geçti |
| 12 | 48,20 → 41,99 | %15 ek iş | 1,122 | 1,186 | ikisi de ret |

Son koşumda temiz --llvm iş birimi 4,000, kurucu da 4,000 ölçüldü.
Ortak etki çıkarılınca karar 3,236 oldu. Sabotajda düzeltme sonrası 3,572
eski sınırın altında kaldı, ama eşleştirilmiş 1,122 oranı yavaşlamayı yakaladı.

Son sürümde hücre başına on çift. Makinenin bir dakikalık yük ortalaması
önceki dakikayı da içeriyor. Diğer işlere müdahale edilmedi. Mutlak yük 0
koşulu bu makinede gözlenmedi. Sabit ikilinin kimliği değiştiğinde yeniden
ölçüm yapılmadan düzeltme uygulanmadığı ayrı öz sınamada doğrulandı.

### --check bellek sınırı

İlk tam derleme kapısında süre ve ölçek geçti. Ürün ve kurucu 97.696 KiB ile
90.000 KiB sınırını aştı. Bu yüzden girdi değişimini ayrıca ölçtüm. Aynı
build/codegen, aynı güncel içe aktarma ağacı, aynı x86_heap_bagla.py ve
`/usr/bin/time -f %M build/codegen --check --mimari x86_64-none <comb.kem>`.
Yalnız bm_x86_uefi_harness.sh içindeki birleştirilen .kem dosyalarını git show
ile ilgili sürümden alıp build altında birleştirdim.

| Girdi | Tepe RSS (KiB) |
|---|---:|
| 9de0d98e (90.000 sınırının konduğu sürüm) | 88.608 |
| 41927ef8 öncesi | 89.376 |
| 41927ef8 (kem_os_betik ayrı modül) | 97.376 |
| 97dbe635 (Dalga 119 öncesi) | 97.696 |
| e4c070e5 (117 dahil) | 97.696 |

Son girdide sadece kem_os_betik içe aktarımının yerine aynı modül gövdesini
koyunca ardışık çiftler 97.696 / 89.536 ve 97.744 / 89.536 KiB verdi.
Asıl kapıda modül ayrı kalıyor. Eşik konduğundan beri fark 9.088 KiB.
Yalnız kabuk_check için 9.000 KiB ekleyip tavanı 99.000 KiB yaptım.
Önceki pay 1.392, yeni pay 1.304 KiB. Tohuma göre 1,25 kat, --llvm
ve sentetik RSS sınırları korunuyor. Bu deneyde derleyici kodu değişmedi.
