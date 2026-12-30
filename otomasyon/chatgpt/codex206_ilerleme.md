# Dalga 206 · Yerel koşum

30 Aralık, 02.58 TSİ. Başlangıç ve karşılaştırma tabanı görev commit'i
`522b410ae` (ebeveyn `8247d2023`). Dal `codex/dalga206`. ARM64, Clang 18,
en çok iki yapım işi, lig süreçlerinde 2 GiB sanal bellek sınırı.
Bölüm seçimi `python3 -B tools/kapi/kapi_secici.py --taban 522b410ae`
ile yapıldı. `test_secili` bu betiği `--calistir` ile çağırıyor.
Eşlenmeyen kitaplık kaynağı tam takıma genişlediğinde paralel koşum
kuralı gereği yalnız bölüm kapılarını doğrudan çalıştırdım.

## 1. JSON

03.04 · Seçici tam takım önerdi. 100000 rastgele tur ve 1 MiB,
metin ve iç içe nesne, geçersiz baytlar, en küçük tam64, sonlu olmayan
ondalıklar eşit. Üç derlenebilir bozma kod 3 ile yakalandı. Son blok,
rakam ve kontrol maskesi sırasıyla tur 64, 0 ve 18'de farklı çıktı verdi.
İlk kaçış denemesi hiz195'te 954855 komutla 920000 sınırını aştı.
Temiz soneki yeniden kullanınca 796475 oldu. hiz187 ve hiz175 geçti.
İlk beş süreçte 64 B, 8 KiB, 1 MiB hızlanması 3,73×, 1,36×, 1,37×.
Tekil sayıda sonuç zaten metin. İç sayıların tam kısmı doğrudan yazılıyor.
Genel ondalık biçimi için 32 bayt üst sınır ve eski yuvarlama korunuyor.
hiz195 de 502500 girdi ve dokuz bozmayla geçti.

## 2. Birleştirme, öbek ve iki uçlu arama

03.07 · Seçici tam takım önerdi. hiz175 ve lig202 (30 sınır, 20 bozma)
geçti. Dizi ve metin gruplarında 100000'er tur, 1 MiB ve dört panik
karşılaştırması geçti. Sonuç yuvasını, öbek kökünü ve orta baytı
bozan üç ayrı ikili kod 3 verdi. Birleştirmede ön doldurma büyük boyda
0,93× oldu, atıldı. İki adayın geçerli olduğu turlarda seçim yapan tek
ekleme döngüsü 8 KiB'de 2,51×, 1 MiB'de 1,73× oldu. Öbek zaten aşağıdan
yukarı kuruluyordu. Tek adımlık son düzeyi ayırmak 1,12× kazandırdı.
Z31 için 8 KiB'de 34696 komut 11701'e indi. Yalnız kısa desen dalı
0,77× idi, ilk bayt elemesiyle 1,47× oldu. Tek baytlı indeks süresi
aynı ölçümde uzadı, üçüncü bölümde yeniden ölçülecek. G004 örneği
ve iki derleyici girişinin sonucu C206-001'de.

## 3. Metin arama

03.13 · Seçici tam takım önerdi. hiz185 ve lig202 geçti. 100000 metin
ve 1 MiB eşit. lig202 ilk ve son bayt, tek bayt, değiştirme ve kod noktası
bozmalarını yakaladı. İlk hiz185 matris paniği sistemde beş saniyeyi
aştı. Çekirdek dökümünü kapatınca asıl tarama farkı göründü.
64 bayta kadar tümüyle kopyasız tekil döngü yük/seçim/eşitlik
sayılarını 541/116/381'den 483/116/347'ye indirdi. Kapıyı değiştirmedim.
Kod noktalarında kısa yol 0,22×, blok biriktirme 0,99× olduğundan
geri aldım. Son indeksin yokluk yolu ve kısa tek baytlı ters taraması
kopyasız. İleri arama hâlâ dizi kuruyor. 8 KiB'de indeks, son indeks,
tüm konumlar, ilk değiştirme ve Z31 sırasıyla 1,11×, 1,99×, 1,15×,
1,09× ve 1,98×. İlk değiştirme ve indeks 64 B'de geride kaldı.
Beş aramanın her birinde üç boyda tarihsel C, memmem ve düz döngü
eşliği geçti. 206 ölçümünde ilk çağrı süresine bağlı farklı tekrar
sayıları yerine eşit yük kullanılıyor. 198 ve 202'nin kipi değişmedi.

## 4. Eşitlik ve karşılaştırma

03.16 · Seçici tam takım önerdi. Dizi ve sayı gruplarında 100000'er
tur ve 1 MiB geçti. hiz175, lig202 (iki eşitlik ve sıralama bozmaları
dahil), dizi_uzat 7/7 geçti. Dizi sınır testinin ilk koşumunu durdurdum.
Sıfır katı sınır sistemin döküm yardımcısını başlatıyordu. Depodaki
panik182 tarifinin bir baytlık sınırıyla tekrar 142/142 geçti.
16 öğeye kadar tek döngü, artanlarda örtüşen son blok kullanıldı.
64 B'de eşitlik 1,45× ve 1,35×, karşılaştırma 7,46×. Uzun yolu
bölen deneme 0,15× oldu ve atıldı. Ayrı yardımcıyla 8 KiB 1,02×.

## 5. 64 bayt gideri

03.20 · Seçici tam takım önerdi. 30 iş, iki boy, iki sürümde
yürütülen komutları beş ayrık gruba saydım. Eski simge öneki başlık
sayısını değiştirdiği için sınıflandırma öncesi çıkarıldı. İlk eşleşen
şerit seçilince indeks 836 → 384, ilk değiştirme 876 → 435, tüm konumlar
935 → 568 komut. Kod noktalarında yinelenen uzunluk taraması kalktı,
kısa ASCII öneki tek geçişte genişletildi. 2176 → 1850 komut ve 1,17×.
En sık değerin aralığı 16 öğeyle taranıyor, 1618 → 1279. Düz desen
derlemede dörderli doldurma 8 KiB'de 0,69× oldu ve atıldı. İkişerli
doldurma 64 B'de 1,29×, komut sayısı 6441 → 6582. Çalışma zamanına
ayrılan satırlarda yalnız ölçüm yaptım.

hiz185, hiz195, lig202 geçti. lig198'in beklenen varyans paniğinde
sıfır döküm sınırı yeniden zaman aşımı üretti. 198 ve 202 eşlik
süreçlerinde panik182 sınırını uyguladım. Beş saniyelik süre ve çıkış,
ileti karşılaştırmaları aynı. lig198 196 iş ve bozmalarla geçti.
regex-kahin 6000 desende fark bulmadı.

## 6. Eşlik

03.22 · Seçici tam takım önerdi. `python3 -B tests/lig206/esle.py`
JSON, kesirli dizi, rastgele desen, metin, tamsayı dizisi ve sayı
gruplarında ayrı ayrı 100000 tur ve 1 MiB geçti. 12 bozma kod 3 ile
yakalandı. Sol eşitlik önceliğini kaldırmak üçüncü turda +0/-0 sırasını
değiştirdi. Dört panikte sinyal, stdout ve stderr eşit. hiz187, hiz180,
stdlib_check, stdlib_ithal 30/30, std110 ve dizi_perf 6/6 geçti.

hiz172 ilk turunda yalnız tarama kırmızı. Üçüncü K/C ve K/G oranları
0,4397 ve 0,4546, tavanlar 0,431852 ve 0,428065. Ölçücünün kendi
kem_derle yoluyla taban ve güncel 22 şablonun tamamı birebir aynı LLVM
üretti. Tarama SHA-256 öneki bdd186dd5664. İlk karşılaştırmada build
içindeki geçici json.py Python modülünü gölgeleyip eski denemeyi yazdı.
Deneme metniyle tam eşleşmeyi doğrulayıp geçici betiği yeniden adlandırdım,
kitaplığı yerel commit'ten geri yükledim. Karşılaştırmayı yineledim.

## 7. Çalışma zamanı sınırı ve C206-001

03.28 · Seçici yine tam takım önerdi. C202-002 ve C202-003 kapsamındaki
dosya, tekrarlama ve birleştirme kodu değişmedi. C206-001'in 11 satırlık
örneğini belgeye taşıdım. Ayrı .kem dosyası kapısız kaynak sayılıyordu.
Kayıt ve kapi178, yeni alt yapım dosyası Git dizinine girince geçti.
Kapsam 631/631, bütçe 58 sınama (biri atlandı), taşınabilirlik 175 dosya,
köprü 323 test, ASan ve UBSan 17/17 geçti. Konak örneğinde ilk tur
eski JSON denemesine denk geldi. Düzeltilmiş turda 4063 ölçüm eşit.
QEMU gerektiren beş x86 programı için yalnız önceki kaynak karması
denetlendi. altin_sonuc kapısının tümü çalıştırılmadı.

std113 kaçış kodunu tirnak ile yaz arasından alıyor. JsonDeger isteyen
boy yardımcısını yaz sonrasına alınca 10018 girdi ve kalan std113
sınamaları geçti. hiz195, hiz187, lig198 ve lig202 yeniden geçti.
Son kitaplıkta altı eşlik grubunu 100000'er kez yineledim. Beklenen
dört panik de eşit. İlk tabloda en az %80 olan satırlar 41 → 48,
en az %90 olanlar 38 → 42 idi. Son ölçümde 39 → 48 ve 39 → 43.
İkisinde de değişen 42 ölçümün 35'i hızlandı. Hedef tüm satırlarda
sağlanmadı. İkinci hiz172 denemesinde yalnız tarama kırmızı kaldı
(son K/C 0,4345, K/G 0,4261). Eşiklere dokunulmadı.

## Teslim denetimi

03.37 TSİ · Yaklaşık 39 dakika. Son tablo CPU 19, yük 14,88. 64 B
karşılaştırma 7,780×, JSON 5,274×, Z31 3,740×. Birleştirme için ayrıca
yalnız build içinde gerçek csel ve cinc üreten seçimi denedim.
8 KiB'de 0,99× ve 1 MiB'de 0,94× oldu. Korunan sürümde b.gt kaldı.
[Sonuçlar ve sınırlamalar](../../docs/drivers/codex206_bulgular.md)
üç boyu ve iki alternatif C aramasını içeriyor.

- calistir_lig206 29 sn. 90 satır, 30 ek C ölçümü, 28 tavan,
  altı örneklem ve 12 bozma geçti. Tam eşlik 600000 tur artı
  altı 1 MiB girdisi. Komut tablosu ikinci üretimde bayt bayt aynı.
- calistir_altin_cikti 4577 satır, sıfır fark. Araç 39 kaynak kaydını
  yeniledi. AST ve sözcük özetleri değişti. Çıkış, tanı ve arayüz
  özeti değişmedi. Bunların yedisi tabanda zaten değişmiş dosya ve
  matris modüllerine ait. Tabanın cg_kapanis201_dongu programına ait
  iki eksik kayıt da geldi. Bu üç kaynağa dokunulmadı. Son konak
  ölçümü yine 4063 satırda eşit. test/altin/sonuc.tsv değişmedi.
- calistir_kapi_kayit, calistir_kapi178, calistir_kapi_kapsam,
  calistir_kapi_butcesi, calistir_tarif_tasinabilir, calistir_sabotaj158,
  calistir_uretilenler, calistir_belge_baglari, calistir_belge154,
  calistir_chatgpt_kopru ve lint geçti. Sabotaj aracında 912 kayıt,
  187 çözülemeyen, sıfır hata. Yeni dolaylı çağrı esle.py içinde.
  Geniş koşum kaydı olmadığından yerleşim denetlenemedi. Üretilen
  65 dosyanın yalnız kapı yüzey haritasını yenilemek gerekti.
- calistir_hiz172 geçmedi. CPU 19'a sabitlenmiş son tekrarda tarama
  0,4373 / 0,4369 ve birlestir 1,1056 / 1,0904 ölçüldü. Birleştirme
  tavanları 1,067137 / 1,079147. İki şablon kitaplık içe aktarmıyor.
  Önceki dalgada da bu iki iş sınırı aşmıştı.
- Her bölümde seçici test_tumu döndürdü. Bu yüzden make test_secili
  yürütülmedi. Tam, geniş, dayanıklılık ve QEMU koşulmadı. Erişim
  yalnız yerel. Görev 206'da ayrı ek havuz tanımlı değildi.
- Taban farkında izinli 32 dosya, sekiz kitaplık dosyasında 140
  genel bildirim aynı. dizi.kem yalnız esit_mi gövdesinde değişti.
  git diff --check geçti. Üretilen kayıtlar son ayrı yerel commit'te.
