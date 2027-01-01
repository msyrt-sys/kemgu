# Dalga 276 · Konakta üretilen kod
Üç kural altı işte dinamik ARM64 komut sayısını en az %3 düşürdü.
34 işin üç boyunda 18 düşüş ve 84 eşitlik var. Komut artışı yok.
Büyük seyrek matris %51,49 daha kısa sürdü. Çarpımın süre farkı eşik altında.
BFS ve satranç büyük boyda yavaşladı. Sayfa hizalama deneyinde fark kayboldu.
Lig IR üretimi %14,65 uzadı. Derleyicinin kendisinde süre farkı %1 altında.

## 1. On sekiz iş

[Taban](codex276_taban.tsv) 34 işin üç boyunu, [döküm](codex276_dokum.tsv)
önceki ligin gerideki 18 işinin büyük boyunu içeriyor. Aynı programın iki
kurulumu K ve T. Süreler oynasa da her satırda K ve T komut sayıları aynı.
İşleri bu koşumun dalgalanan sürelerine göre yeniden seçmedim.

[Döküm aracı](../../tests/lig276/dokum.py) üç ayrı kopyada erişimdeki sınır
sorusunu, aynı yerdeki en seçimini ve kapıdaki en sorusunu sayıyor.
Bunlar LLVM yardımcılarına dinamik giriş sayıları. Dışarıdaki aralık
soruları ilk sütuna dahil değil. LLVM birden çok soruya tek makine
komutuyla yanıt verebilir. Sağdaki beşer sütun ayrı ARM64 sayaçlarından.
Koşullu dallara algoritmanın kararları da giriyor. Bellek sütunu yükleme
ve saklama komutlarını sayıyor, bayt sayısını vermiyor. Dış yordamların
içi, girdi hazırlama ve sonuç karşılaştırması ölçüm dışında.

## 2. Denetim dışındaki üç neden

1. Özyinelemeli ağaç ve Sudoku'da çağrı sayıları C ile eşit. Bellek
   komutlarındaki fazlalık sırasıyla 6.269.904 ve 1.282.897. Aynı dizi
   üzerinden geri yazma yapılırken çağrılar arasında veri adresi, en
   ve boy yeniden okunuyor. Yığın trafiği de bu toplama dahil.
2. Matris ve uzun çarpımda 507.748 ve 1.049.088 erişimin her biri
   öğe enini yeniden seçiyor. Döngü önündeki en sorusu doğru olsa da
   başka bir koşul hızlı yolu kapatıyor. Çarpımda ayrıca her dış turda
   bir yazma çağrısı var. İşaretli bölüm ve kalanı işaretsize çevirmek
   negatif girdiler için geçerli olmaz.
3. Kısa arama döngülerinde her adım yeni çocuk veya komşu seçiyor.
   Olay kuyruğunda çağrı zaten sıfır. Koşullu dal fazlası 581.988.
   Hepsini döngüye yüklemek mümkün değil. Geri kenarı daha seyrek
   çalıştırma deneyini sınırları değiştirmeden ayrı ölçtüm.

Bu sıralama dinamik iş yükü ve birden fazla işte sınanabilir etkiyi
gözetiyor. Birim maliyetleri ayrı ayrı ölçülmüş süre payları değil.
Örneğin Adler'de belirgin fark işaretli kalan. FFT'de öğe eni seçimi
yok, kelebekte ardışık indisler ve 1.622.016 denetimli erişim var.

## 3. Üç üretim kuralı

Değişiklikler [tek üreticide](../../selfhost/codegen.kem). Üçü de etkin
konak hedefi, açık değerler ve gerçek zaman niteleyicisi bulunmayan birim
istiyor. Yeni taşma varsayımı yok. Sınır, bölme, kaydırma ve sahiplik
kuralları değişmedi.

- **Öğe eni.** En az üç ayrı başlık ve tek iç döngüsü olan küçük,
  dalsız tam32 gövdesinde en sorusunun yanıtı korunuyor. Var olan
  hızlı kol seçilmezse ve bütün enler uygunsa ek gövde her erişimi
  kendi yerinde sınıyor. Aralık tablosu o sırada kapalı. Boş başlık
  denetimi en sorusunu atlayabiliyorsa dönüşüm uygulanmıyor. Diğer
  enler önceki yoldan geçiyor. [C276-001](codex276_yamalar/README.md)
  değişken ofsetli bir örnekte farkı gösteriyor.
- **Özyineleme.** Mevcut başlık taşıyan kopya, öğelerine yazılan
  tam32 dizilerini de kapsıyor. Her dizi kendi parametre sırasıyla
  yeniden geçmeli. Başlık değiştirme, dizi büyütme, başka çağrı, adres
  alma ve gölgeleme dışarıda. En az dört erişimi olan dizilerden
  en sık geçenin veri adresi ve boyu taşınıyor. Gözeler saklanmıyor.
  İki parametre aynı diziye baksa bile arada yazılan değer okunuyor.
- **Erken çıkış.** Tek başlığın kullanıldığı, en fazla 96 gövde
  düğümlü, çağrısız ve iç döngüsüz aramanın kapılı geri kenarında
  LLVM'ye üçlü açma isteği veriliyor. Her döngünün ayrı kimliği var.
  Olayda gömülen ve öncelikte ayrı çağrılan aynı yaprak bu kuralı
  iki farklı bağlamda kullanıyor. Genel açma isteği önceki ligde
  maliyetliydi. Burada da Sobel'de komutları iki kattan fazla artırdı.

## 4. Derleme ve ikili

[Maliyet tablosu](codex276_maliyet.tsv) CPU 18'de aynı güncel girdiden,
bir ısınma ve yedi dönüşümlü ölçümün en kısa süresinden üretildi.
T görev ikilisi, K yeni ikili. Lig için üretim ve Clang adımları ayrıdır.
İkisi de aynı çalışma zamanı nesnesine bağlanır. Metin sütunu GNU size
çıktısının text alanıdır.

| Ölçüm | T | K | Değişim |
|---|---:|---:|---:|
| Lig LLVM üretimi | 8,05 ms | 9,23 ms | +%14,65 |
| Lig Clang ve bağlama | 809,55 ms | 881,18 ms | +%8,85 |
| Derleyicinin kendi kaynağından LLVM üretimi | 448,68 ms | 447,26 ms | −%0,32 |
| Lig dosyası | 519.472 B | 519.544 B | +72 B |
| Lig metni | 161.561 B | 167.521 B | +%3,69 |
| Derleyici dosyası | 3.540.968 B | 3.541.168 B | +200 B |
| Derleyici metni | 3.354.615 B | 3.362.707 B | +%0,24 |

## 5. Son lig ve gerileme kontrolü

[102 karşılaştırma](codex276_lig.tsv) CPU 19, ARM64 Linux, Clang 18,
-O3 ve -ffp-contract=off. Her kolda 7 × 81 tekrarın en küçüğü.
İlk seri sırasında bir dakikalık yük 23,38 idi. Girdiyi hazırlama ve
çıktıyı karşılaştırma saat dışında. Her yürütmede çıktı uzunluğu ve
tüm çıktı baytları sınandı. Süreyi ölçen ikiliye sayaç eklenmedi.

| Büyük boy | T komut | K komut | Düşüş | T ns | K ns | C ns | Süre düşüşü |
|---|---:|---:|---:|---:|---:|---:|---:|
| Seyrek matris | 4.209.447 | 1.769.028 | %57,97 | 119298 | 57873 | 48241 | %51,49 |
| Uzun çarpım | 11.026.474 | 6.561.842 | %40,49 | 549447 | 535351 | 413061 | %2,57 |
| Kırmızı-siyah ağaç | 35.517.279 | 25.606.796 | %27,90 | 3114682 | 2697445 | 2126189 | %13,40 |
| Sudoku | 7.943.819 | 6.788.827 | %14,54 | 276499 | 236595 | 182483 | %14,43 |
| Öncelik kuyruğu | 6.520.213 | 5.902.280 | %9,48 | 421781 | 396661 | 592905 | %5,96 |
| Olay kuyruğu | 3.402.379 | 3.294.224 | %3,18 | 176130 | 155730 | 140562 | %11,58 |

Çarpımda %2,57 süre farkını kazanç saymadım. Kazanç komut sayısında.
Büyük boyda C'ye göre T için 10 önde, 6 eşik içinde, 18 geride. K için
10 önde, 5 eşik içinde, 19 geride. B-ağacında K/C 1,0303, K/T 1,0140.
Eşiğin aşılması yeni bir komut farkından kaynaklanmıyor.

[Yerleşim deneyi](codex276_yerlesim.tsv) için ARM64 işlev gövdelerinde
yorumları ve LLVM'nin yerel etiketlerindeki işlev sıra numaralarını
ayıkladım. Yalnız seyrek, carp, indir, olay, doldur, ekle_kara ile
iki yeni özyineleme kopyası farklı. Geri kalan 28 işin dinamik sayaçları
her boyda aynı. Varsayılan bağlamada büyük BFS 36961 → 38737 ns,
satranç 212947 → 222019 ns. Küçük ve orta B-ağacında da yaklaşık %26
uzama görüldü. Tekrar ölçümünde de görüldükleri için bunları göz ardı
etmedim.

Kontrol deneyinde iki kolda her işlevin sayfa içi başlangıç ofseti
sıfır, sekiz serinin her birinde 81 tekrar var. Büyük BFS 36705 →
36609 ns ve satranç 233763 → 231491 ns oldu. Orta B-ağacında fark %5,3.
Bu kez büyük topo, LU ve kararda %3 üstü uzama var. Dolayısıyla
komut sayısında gerileme kalmadı, her yerleşimde süre eşliği
gösterilemedi. Sıcak işlev işaretiyle dörtlü açma deneyinde B-ağacı
ve BFS düzeldi, büyük LRU %12,27 yavaşladı. Bir bağlama sırasına
özgü ayar eklemedim.

## 6. Kapı ve bozma kanıtı

[Kısa kapı](../../tests/lig276/kapi.py) süreye eşik koymuyor. Kayıtlı
tablonun 102 satırını önceki çıktı kâhiniyle karşılaştırıyor, çalışma
sırasında üç üretim izini ve olumsuz ikizlerini arıyor. [Korpus](../../tests/lig276/ornek.kem.in)
ve [C kâhini](../../tests/lig276/kahin.c) bir, iki ve dört baytlık
gözeleri, boş başlığı, aynı ve ayrı dizileri, sarmayı ve erken dönüşü
sınıyor. -O0 ile -O3'te 12.000'er girdi, ayrıca ilk geçersiz indis,
panik iletisi ve öncesindeki yazmaları denetleyen 40'ar koşum geçti.

[Üç tohum bozması](../../tests/lig276/boz.py) en kopyasını, başlık
taşımayı ve açma ipucunu tek tek engelliyor. Üçü de geçerli IR üretti
ve çıktı testini geçti. Kapı sırayla yalnız birinci, ikinci ve üçüncü
izi kaybettiği için düştü. Aranan sayıyı 7'den 8'e çeviren bağımsız
bozmayı kâhin çıkış 14 ile yakaladı. Eski kapalı kipte de yazk çağrısı
bulunduğundan tek başına bu simgeyi aramak yetersizdi. Son denetim
aynı gövdedeki üç erişim biçimini birlikte arıyor.

## Ek havuz

Son büyük boyda K/C süresi en yüksek üç işle [ikinci](codex276_tur2.tsv)
ve [üçüncü](codex276_tur3.tsv) tur yapıldı. Her turda üç boy, aynı
girdi ve yedi dönüşümlü seri. Tablodaki oran K süresi / deney süresi.

| İş | K/C | İki aç | Dört aç | hot | 64 bayt hizalama |
|---|---:|---:|---:|---:|---:|
| FFT | 1,6470 | 1,0014 | 1,0042 | 1,0000 | 0,9957 |
| BFS | 1,5711 | 0,9857 | 1,1399 | 1,0511 | 1,0438 |
| Karar ağacı | 1,4840 | 1,0300 | 0,9935 | 0,9352 | 0,9893 |

BFS'de dörtlü açma üç boyda da süreyi düşürdü. Büyük boyda komut
farkı %1,4 düzeyinde. FFT'de kazanç yok. Kararda ikili açmanın oranı
yuvarlamayla 1,0300, süre azalması %3'ün altında. Son iki sütunda
komut sayıları tamamen aynı. İki işe birlikte yarayan ek ayar çıkmadı.

## Kapsam ve yineleme

[Depo taraması](../../tests/lig276/karsilastir.py) 5.789 izlenen
kaynağın denetim çıktısını, tanısını ve çıkış kodunu karşılaştırdı.
3.503 kabul ve 2.286 ret aynı. Kabul edilenlerden yedisi iki derleyicide
de üretim sırasında reddedildi. 3.477 aynı konak IR'ı ve 19 değişen
IR var. Değişenler LLVM doğrulamasını geçti. Aynı 19 kaynağın arm64,
x86_64-none ve x86_64 kiplerinde iki ikilinin çıktı, tanı ve çıkış
kodları eşit. Bu karşılaştırma hedef donanımda çalışma ölçümü içermiyor.

Aşağıdaki TABAN, cb439e698 ağacında make ile kurup ayrı sakladığım
build/kemgu kopyasıdır. DIZIN, lig_olc.py tarafından standart hataya
yazılan ölçüm dizinidir. İlk döküm için lig265/olcum.py'ye iki kez
aynı taban ikilisini verip döküm aracına o koşumun dizini ve TSV
yolunu geçin. Son ligdeki K.ll eski kurucunun ürettiği aynı derleyici
IR'ından -O0 ile bağlanmış adayla hazırlandı. LTO yapımı bitince
build/kemgu ile tekrar üretildi ve iki K.ll bayt bayt karşılaştırıldı.

```sh
s=/home/msyrt/sinirli.sh
"$s" make -j2 build/kemgu build/kdl_runtime.o
"$s" taskset -c 18 python3 -B tests/lig276/maliyet.py "$TABAN" build/kemgu
"$s" python3 -B tests/lig276/lig_olc.py "$TABAN" build/kemgu
"$s" python3 -B tests/lig276/yerlesim.py "$DIZIN"
"$s" python3 -B tests/lig276/turlar.py "$DIZIN/K.ll" 2
"$s" python3 -B tests/lig276/turlar.py "$DIZIN/K.ll" 3
"$s" python3 -B tests/lig276/karsilastir.py "$TABAN" build/kemgu
"$s" python3 -B tests/lig276/boz.py
"$s" make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_lig276
```

[Kapı sonuçları](../../otomasyon/chatgpt/codex276_ilerleme.md) ve
[belge envanteri](codex276_belgeler.tsv). Kök veya belgeler altında
yeni bir el yazımı genel belge yok. Envanter bu yüzden yalnız başlık içeriyor.
