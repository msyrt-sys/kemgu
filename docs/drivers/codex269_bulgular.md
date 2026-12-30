# Dalga 269 · Ret tanılarının okunabilirliği
264 örneğin toplam puanı 1472/1584'ten 1579/1584'e çıktı. 64 örnek iyileşti, hiçbiri gerilemedi.
Tam puan alan örnek sayısı 195'ten 259'a çıktı. İlk kırk onarımın tamamı denetimden geçti.
5.789 kaynakta kabul veya ret değişmedi. İki derleyicinin ürettiği 3.496 IR çıktısı birebir aynıydı.
Beş örnekte hâlâ eksik varyantın, yöntemin veya alanın adı gerekiyor.

## 1 · Ölçüm

[239 sonuçlarının](codex239_sonuc.tsv) ret satırlarını, kendi modüllerini de yazarak yeniden çalıştırdım.
[Önce](codex269_once.tsv) ve [sonra](codex269_sonra.tsv) aynı 264 örneği aynı sırada verir.
Her boyutta 0 bilgi yok, 1 genel bilgi, 2 somut bilgi anlamına gelir.
Bu, ilk tanıdaki bilgiye dayanan bir okuma ölçüsüdür. Kullanıcılarla süre veya başarı deneyi yapılmadı.

| İlk tanının verdiği bilgi | Önce | Sonra | Üst sınır |
|---|---:|---:|---:|
| Ne yanlış | 460 | 523 | 528 |
| Nerede | 528 | 528 | 528 |
| Nasıl düzeltilir | 484 | 528 | 528 |
| Toplam | 1472 | 1579 | 1584 |

[Ölçüm aracı](../../tests/tani269/puan.py) ret kodunu, dosyayı, satırı, UTF-8 bayt sütununu, basılan kaynak satırını ve işaretçiyi denetler.
Konum hatası ölçümü durdurur. Gömülü NUL bulunan satırda çizim NUL öncesinde biter.
Sorun ve düzeltme için yalnız ilk başlığı ve yardımını okur. Kaynak çizimindeki adlar ipucu sayılmaz.
[200 sabit ileti](../../tests/tani269/okuma.tsv) için okuma kararı tam metne bağlıdır. T051'de geçici dizin adı çıkarılır.
Diğerlerinde [40 düzenleme](../../tests/tani269/onarim.tsv) ve [24 ayrıntı çifti](../../tests/tani269/ayrinti.tsv) gerekli sözcükleri belirler.
Bu yöntemde eş anlamlı bir yeniden yazım da inceleme gerektirir. Kısa kapı ilk 40 onarımı ve ek çiftleri çalıştırır.
[Ayrı eşlik deneyi](../../tests/tani269/eslik.py) [24 ek düzenlemeyi](../../tests/tani269/ek_onarim.tsv) de uygular.
İki ikilide 264 ret dökümü ve LLVM reddi eşleşti. Düzeltilen 64 örneğin tamamı kabul edildi ve aynı IR'ı üretti.

## 2 · En düşük puanlar

Başlangıçta 43 örnek 4, 26 örnek 5 ve 195 örnek 6 puan aldı.
Eşit puanlı üç T001'i tip bölümüne ayırdım. İlk kırkın dağılımı aşağıda.

| Tanı | Sayı | Okurun artık görebildiği bilgi |
|---|---:|---|
| T022 | 10 | Yazılamayan hedefin türü ve atama veya güncelleme yolu |
| T024 | 8 | Çakışan ad ve yeniden bildirim, yöntem veya takma ad ayrımı |
| T043 | 7 | Sınırı aşılan hedef tip |
| T041 | 5 | Kapalı yol ve genel bildirim gereği |
| T007 | 4 | Alıcıyı açma veya vektör öğesi seçme yolu |
| T002, T016 | 5 | Çözülmeyen yol, modül ve üye ayrımı |
| T026 | 1 | Yerleşik tiple çakışan ad |

Sorun ve öneri birlikte 0/40'tan 40/40'a çıktı. Aynı düzenlemeler her iki derleyicide de 40/40 kabul edildi.
Bu kontrol dil kuralının değişmediğini de sınar. Örneğin salt okunur diziye yazarken okur artık yeniden bir dizi öğesi seçmeye yönlendirilmiyor.

## 3 · Tip ve bildirim

[Altı ek çiftte](../../tests/tani269/cift.py) beklenen ve bulunan tip ile doğru bildirim yeri birlikte 0/6'dan 6/6'ya çıktı.
Parametre, dönüş, atama, yapı alanı, seçimlik yükü ve sarmal sınandı.
239 kümesinde bildirim içeren örnek sayısı 0'dan 17'ye çıktı. Konum aynı kaynaktaki tip düğümünü gösterir.
Başka dosyadan kopyalanan ve yerleşik bildirimlerde yanlış konum vermemek için ikinci yer yazılmaz.
Adaşı olan çeşitlerde modül öneki, vektörde şerit sayısı korunur. Yükü bilinmeyen `hiç` için `seçimlik (hiç)` gösterilir.
Dizi öğesi ve varyant yükündeki T013 ve M004 çiftleri yardım satırında yer alır.

## 4 · Yakın adlar

Kullanıcı işlevi, yerleşik işlev, alan erişimi, yapı kurma, modül, yapı tipi ve çeşit tipinde doğru öneri 0/7'den 7/7'ye çıktı.
Komşu harflerin yer değiştirmesi de aranır. Türkçe harfler sadeleştirilir.
Dört belirsiz ad ve bir kısa ad önerisiz kaldı. Yapı kurulurken zaten verilen bir alan yeniden önerilmedi.
Altı tip ve yedi ad çifti için insan çıktısı, makine dökümü ve LLVM reddi sınandı. Düzeltilen 13 kaynak IR üretti.

## 5 · İkincil tanılar

Yüklenemeyen modülün iki kullanımı ve bağımsız bir çağrı hatası dört tam başlıktan ikiye indi.
T016 kayıtları kod, yol ve konumla listelendi. Bağımsız T002 başlık olarak kaldı.
Yanlış yazılan alan tek eksik alanla eşleştiğinde iki başlık bire indi. T012 konumlu not oldu.
Başka alan da eksikse ikinci başlık korundu. İki örneğin makine dökümlerinde sırasıyla dört ve iki tanı kaldı.
[Yedi küçük tanık ve uygulanan yamalar](codex269_yamalar/tanilar.md) C269-001 ile C269-007 arasındaki bulguları gösterir.

## 6 · Kapı ve ek turlar

`make -j2 -f Makefile -f tests/drivers/Makefile.drivers calistir_tani269` kurulu derleyiciyle iki çalıştırmada 6 ve 8 saniye sürdü.
Sınır 60 saniye. [Kapı](../../tests/tani269/kapi.py) taban ikilisinde B32'de durdu.
Tek geçici kaynak kopyasında 39 noktayı birlikte bozup gerçek bir derleyici kurar.
Her hedef tanığın beklenen yönde bozulmasını ayrıca ister. Kurulum hatası deneyi düşürür.
Bir bozukluğun diğerini maskelemesi olasılığına karşı ayrıca 39 noktayı tek tek sınadım.
Her defasında yalnız bir değişiklikle derleyici kuruldu. Normal denetim 39 derlemenin tamamında beklenen tanıkta durdu.

İlk turda 239 tam puan görüldü. En çok kaybı L001 (9), E004 (5) ve T003 (3) verdi.
İkinci turda altı lineer değer adı, beş daraltma çifti ve üç işlemde tarafların tipleriyle sayı 253'e çıktı.
Üçüncü turda atılan alan, geçici değer ve varyant yüküyle 256'ya ulaştı.
Ayrıca üç dönüşümde sarmal korundu ve üç işlemde somut öneri verildi. Bu altı ayrıntı aynı örneğe tekrar puan kazandırmadı.
İki dizi ve bir varyant yüküyle son sayı 259 oldu.

## Eşlik ve kalanlar

Eski tohumdan kurulumda iki kuşak 376.548 satır aynı IR ve 754 dosyada aynı tanıları verdi.
İzlenen 5.789 dosyada 3.503 kabul ve 2.286 ret ölçüldü. Kabul edilen yedi kaynakta iki üretici de aynı hatayla durdu.
İnsan çıktısı değişen 461 dosyanın tamamında `--checkdump` bayt bayt aynıydı.
Konak, arm64 ve x86_64-none hedeflerinin her birinde cg_korpus için 568 aynı IR ve 12 aynı ret, örnekler için 160 aynı IR ve 40 aynı ret görüldü.
Tip denetimi atlanan ayrı cg_korpus ölçümünde her hedefte 570 aynı IR ve 10 aynı ret vardı.

| 5/6 kalan örnekler | Eksik bilgi ve sonraki düzeltme |
|---|---|
| DT-TIP-007#2, ic-desen-ret | M001 için karşılanmayan varyantı, iç desende de doğru yolu göster. |
| DT-TIP-010#5, k1651312622-ret | T049 için yöntem adını ve imzanın ayrışan bölümünü göster. |
| alan-ret | T012 için yapı deseninde bağlanmayan alanın adını göster. |

[İlerleme notunda](../../otomasyon/chatgpt/codex269_ilerleme.md) komutlar ve kapı sonuçları var.
[Belge envanterinde](codex269_belgeler.tsv) yeni satır yok. Kök veya belgeler dizininde yeni bir okur belgesi eklenmedi.
