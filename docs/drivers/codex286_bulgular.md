# Dalga 286 · Günlük kitaplık işlevleri
20 işlevi üç boyda ölçtüm. Sekizi hızlandı, 60 ölçümün 23’ünde komut sayısı düştü, 37’sinde aynı kaldı.
Büyük JSON dizgisinde okuma 1,81 kat hızlandı. Bölgeden yer isteme sayısı 4330’dan 7’ye indi.
Karışık boşlukları soldan kırpma 8,71 kat, sağdan kırpma 10,34 kat hızlandı.
En büyük süreç belleği tabanda 1788 KiB, son ölçümde 1784 KiB. Bu farkı kazanç saymadım.

## Önce ve sonra

[Taban](codex286_taban.tsv) ile [son tablo](codex286_son.tsv) her işlevin küçük,
orta ve büyük ölçümünü içeriyor. T başlangıçtaki f577e24ab, K çalışma ağacı,
C aynı girdiyi işleyen C11 karşılığı. Boy 0, 1 ve 2 için üreteç sırasıyla
31, 1024 ve 16384 öğeyle çalışır. n metin ve dosyada gerçek bayt,
dizide öğe sayısıdır. Süreler çağrı başına ns. Aşağıda değişen sekiz
işlevin büyük boyu var.

| İşlev | T komut | K komut | C komut | T ns | K ns | C ns |
|---|---:|---:|---:|---:|---:|---:|
| sadece_harf_mi | 417826 | 328534 | 233474 | 13312 | 10368 | 9936 |
| kirp_sol | 245932 | 20658 | 114786 | 11712 | 1344 | 7905 |
| kirp_sag | 213166 | 20655 | 114787 | 11744 | 1136 | 7760 |
| say | 935435 | 478001 | 383957 | 27264 | 24609 | 40849 |
| json_ayristir | 2537698 | 1715943 | 439860 | 96497 | 53457 | 13280 |
| yaz | 1042393 | 811901 | 508852 | 46208 | 33137 | 40944 |
| uzanti | 314 | 195 | 129 | 320 | 192 | 192 |
| pozisyonlar | 415074 | 168873 | 189001 | 14720 | 9520 | 5376 |

[İlk beş farkın nedenleri](codex286_neden.md) büyük K/C komut oranına
göre sıralı. Süre ve komut farklı şeyler ölçüyor. Örneğin pozisyonlar
C’den az komut yürütse de bu girdide daha uzun sürüyor.

## Değişiklikler ve ek turlar

- [İlk turda](codex286_tur1.tsv) kısa JSON kaçışlarını tek bayt olarak
  ekledim. Çok baytlı sayımda konum dizisini kaldırdım. KMP önek tablosunu
  bul_tum ile paylaşıyor. Tam eşleşme sonrası önek sıfırlanıyor. Büyük
  sayımda 4 yerine 2 ayırma var. Uzantı son 16 baytta bitiyorsa aynı
  görünümden kesiliyor. Pozisyonlar her öğe için en fazla bir indis
  ayırıyor. Seyrek girdide gereksiz ilk kapasiteyi 64 KiB ile sınırladım.
- [İkinci turda](codex286_tur2.tsv) en büyük üç oran JSON okuma, JSON yazma
  ve harf denetimindeydi. Okuyucu elindeki ASCII baytını yeniden okumuyor.
  Yazıcı 16 şeritte kaçış başına 0, 1 veya 5 ek bayt topluyor. En yüksek
  ara toplam 80, işaretli sekiz bite sığıyor. Harf denetimi ASCII dışı
  baytlarda yalnız Türkçe harflerin üç olası başlangıcını deniyor.
- [Üçüncü turun](codex286_tur3.tsv) K sütunu geçici adayları gösterir.
  Yeni üçlü JSON okuma, yansıtma ve dosya okuma oldu. Önceki üçlüyü
  de sınadım. Doğrudan JSON indislemesi %1’e ulaşmadı, ASCII maskesi
  aynı komutları verdi. Yolun ilk baytını sınamak 177 komutu 188’e
  çıkardı. Yansıtmada ilk baytı saklamak büyükte komutları azaltsa da
  süre 41185’ten 46721 ns’ye çıktı. Yazıcıda tekil tarama sık kaçışta
  kazandı, 16384 harften sonra tek sekmede 266089 yerine 672599 komut
  kullandı. Bu beş adayı tutmadım.
- Karışık boşluk için dört türü birlikte sınamak düz boşluklarda daha
  pahalıydı. 16384 düz boşlukta eski tek karşılaştırmayı önde koruyunca
  sol / sağ 20642 / 20639 komuttan 15523 / 15520’ye döndü. Taban
  15517 / 15519. Bu iki örneğin ayrı tavanı var.

## Ölçüm sınırları ve doğrulama

ARM64 Linux, Clang 18.1.3, -O3, CPU 19. Donanım sayacı kullanılamadı.
Komut sütunu en iyilenmiş LLVM IR temel bloklarında komut sayısı ile
çalıştırılma sayısının çarpımları toplamıdır. KEMGU ve C işlevlerine
aynı sayaç eklendi. Çalışma zamanı dahil, libc, çekirdek, çağıran
ölçüm döngüsü ve sayaç komutları hariç. Bir vektör işlemi bir IR
komutudur. Sayılar doğrudan makine komutları değildir. Tavanlar bu
derleyici ve hedefteki son K değerinin %103’ünün aşağı yuvarlanmasıyla
üretildi. Başka LLVM sürümü veya hedefte yeniden doğrulama gerekir.

Süre ayrı sayaçsız ikilide CLOCK_MONOTONIC ile bir ısınmadan sonraki
61 denemenin en küçüğü. 256 bayta kadar 32, 4096 bayta kadar 4, üstünde
1 çağrı ölçüldü. Girdi hazırlama ve çıktı karşılaştırma saat dışında.
Girdi önceden okunduğu için dosya deneyi sıcak önbelleği ölçüyor.
Ayırma sütunu ayrı çalışma zamanı nesnesinde kdl_bolge_ayir_dene giriş
sayısı. KiB sütunu tek çağrıda, çıktı yazılmadan önce /proc/self/status
VmHWM değeri. Süreç ve girdi dahil. Büyük JSON okuması 1732 → 1632 KiB,
pozisyonlar 1728 → 1736 KiB. Kısa işlerde saat adımı ve yük etkili.

Değişen sekiz işlevde üç boyda %3’ü aşan süre gerilemesi görülmedi.
Komutu aynı kalan üç satır ilk sürede bu sınırı geçti. Sırası dönüşümlü
dokuz çift ve her çiftte 201 tekrarla T/K süre ortancası büyük
sadece_rakam_mi için 0,979, küçük ve orta toplam_tam için 1,000 oldu.

[C karşılıkları](../../tests/kithiz286/karsilik.c) aynı yöntem ailesini
kullanır. Örtüşmesiz KMP, kararlı birleştirme, doğrusal eşlem ve konum
araması, UTF-8 tarama ve tam dosya okuma. JSON karşılığı ölçülen dizgi
ve kısa kaçış alt kümesiyle sınırlı. C ve K aynı girdilerde bağımsız
[Python modeliyle](../../tests/kithiz286/model.py) tam çıktı üzerinden
karşılaştırılır. KEMGU için ayrıca tek vekil, NUL, bozuk kaçış, kısa
ve uzun desen, sınırda kırpma ve seyrek/yoğun eşleşmeler sınandı.

## Yineleme ve kalanlar

Depo kökünde aşağıdaki iki komut son tabloyu standart çıktıya yazar
ve kısa kapıyı çalıştırır. Kapı izlenen tabloları değiştirmez.

```sh
/home/msyrt/sinirli.sh python3 -B tests/kithiz286/olc.py --taban f577e24ab --tur 61
/home/msyrt/sinirli.sh make -j2 -f Makefile -f tests/drivers/Makefile.drivers calistir_kithiz286
```

Büyük girdide en yüksek K/C komut oranları JSON okumada 3,90,
yansıtmada 1,67, dosya okumada 1,64. Disk ve libc maliyetini bu
oranlardan çıkarmak mümkün değil. Yeni bir ürün kusuru saptamadım.
[İlerleme kaydı](../../otomasyon/chatgpt/codex286_ilerleme.md)
kapıları ve tam takım kısıtını içeriyor.
