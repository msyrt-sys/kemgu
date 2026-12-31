# Dalga 235 · Derleyici iletileri
20 başlangıç hatasının 10'unda ilk ileti daha açık. Diğer 10'u aynı kaldı.
12 komşu çift ve dört tekrar dizisi de sınanıyor. 18 bozmayı 21 tanık ayırt etti.
Her hedefte 779 dosyanın 727'si aynı IR'ı verdi. 52 dosyanın reddi de aynı.
G427'nin ifade iletisi ayrıldı. Tip, sahiplik ve üretim değişiklikleri ile T040 tekrarı açık kaldı.

## 1 · İzin sınırı

[221 incelemesi](codex235_yamalar/221.md) her yamaya karşılık gelen tanığı,
sonucu ve ayrı çalışma önerisini içerir. G423-sonuc hariç 12 dosyanın
her birine `git apply --check` uygulandı. 47 program ve 1667 üreteç
tanığı ile 32 yakın ret aynı kaldı. P010'un ayrıştırma yolu korunarak
`eşleş`in değer üretmediği açıklandı.

## 2 ve 3 · İlk tanının nedeni

[Hata sözlüğünde](../../belgeler/Hata_Sozlugu.md) L011 iç denetim, P000
yedek ileti, T015 ve T023 tablo girdileri olarak ayrıldı. İlk tanılar sırasıyla
L013, P071, P013 ve P001. [C235-013](codex235_yamalar/220.md) için
sözlük testinin de değişmesi gerekiyor.

P046 ayrılmış adı zaten gösteriyordu. Tanımsız `kır;` için yalnız
`iken` gövdesinde devam koşulu öneriliyor. Tanımlı bir ad, çağrı, değer
konumu ve iç kapanış ayrı tutuluyor. Seçili içe aktarmada artık hangi
modülde hangi adın bulunmadığı yazıyor. Adlar 105 baytlık ayrıntı
sınırına sığmazsa önce üye adını koruyan kısa biçim deneniyor. Birbirini
yeniden yayımlayan iki modülde eksik tanımın nedeni ayrıca belirtiliyor.
Önceki bir ayrıştırma hatası bloğu erken bitirirse dosya düzeyindeki
dönüş önerisi gösterilmiyor. C234-004 JSON kitaplığı ve
C234-005 vektör sayacı derleyici tanısı kapsamında değildi.

## 4 · Başlangıç hataları

Kullanım sıklığı verisi yok. [Örneklerdeki](../../tests/kusur235/ornekler.py)
20 durum, 220 ve 234 bulguları ile yaygın yazım ve tip hatalarından seçildi.
Ölçüt, ilk iletide hatayı açıklayan ve düzeltmeye yönelten parçaların
birlikte görünmesi. Eski ikili 10, yenisi 20 örnekte bu koşulu sağladı.

| Kaynak parçası | Önce | Sonra |
|---|---|---|
| `değişken x = eşleş …` | İfade bekleniyor | Atamayı veya dönüşü kollara taşıyın |
| `r#` | Beklenmeyen # | Çift tırnak ve kapanışta eşit sayıda # |
| `\|x\| x` | İki nokta eksik | Tipli kapanış örneği |
| `ver;` | Tanım bekleniyor | Dönüşü işlev içine taşıyın |
| `iken doğru { kır; }` | İçe aktarmaları denetleyin | Devam koşulunu iken satırına taşıyın |
| `stdlib::ag::{dinle}` | Modülde yok | Üye adıyla birlikte modül yolu |
| `x = ;` | İfade bekleniyor | Eşittirden sonra eksik değer |
| `else {}` | Noktalı virgül eksik | değilse yazımı |
| `0x` | Beklenmeyen 0 | Onaltılık rakam ve 0x2A |
| `1e+` | Beklenmeyen 1 | Üs rakamı ve 1e+2 |

Blok sonu, ayrılmış ad, eksik noktalı virgül, değişken tipi, eksik
dönüş, koşul, argüman sayısı, boş dizi, farklı öğeler ve dönüş tipi
örneklerinde var olan ileti yeterliydi. Konum UTF-8 baytlarıyla hesaplandı.

## 5 · Komut bütçesi ve IR

`perf` erişimi kapalıydı. [Sayaç](../../tests/kusur235/say.py) için
kurucunun ürettiği iki LLVM dosyasını şu seçeneklerle ayrı ayrı çevirdim.
Girdi ve çıktı yollarını her ikilinin kendi dosyasına ayarlayın.

```sh
llc -mattr=+reserve-x28 -aarch64-tbz-offset-bits=13 -O2 --relocation-model=pic build/codegen.ll -o build/yeni.s
python3 -B tests/kusur235/say.py build/eski.s build/yeni.s test/ornekler/01_merhaba.kem test/cg_korpus/cg_metin_birikim.kem test/ornekler/kem_os_algoritma.kem selfhost/codegen.kem
```

Koşum bellek sınırı altında, işlemci 6'ya sabitlendi. Sayaç ARM64
derleyici gövdesinde dallar arasında yürütülen komutları toplar.
x28 sayaca ayrıldı. Eklenen ADD komutları, ayrı bağlanan çalışma
zamanı ve sistem kitaplıkları sayıma girmez. Bu ölçüm LTO'lu son ikilinin
duvar saatini veya bütün süreçte emekli edilen komutları ölçmez.

| Aynı girdi | Taban | Teslim |
|---|---:|---:|
| Merhaba | 685913 | 685911 |
| Metin birikimi | 60524615 | 60524613 |
| İşletim sistemi algoritmaları | 135791296 | 135791294 |
| Derleyicinin son kaynağı | 9339322319 | 9339322314 |

Her girdide artış %1 altında. Hız kazancı iddiası yok. Üç tur dönen
küçük sayaç deneyi 14 komut verdi. Bir NOP eklemek 15 komutla
bütçeyi aştı ve denetim 1 döndürdü.

[Karşılaştırma](../../tests/kusur235/karsilastir.py) için iki ikiliyi
argüman olarak verin. Konak, arm64 ve x86_64-none üzerinde her birinde
cg_korpus 567 kabul ve 12 ret, ornekler 160 kabul ve 40 ret verdi.
Ayrıca cg_korpus üzerinde `--tip-atla` ile 569 kabul ve 10 ret aynı.
Dönüş kodu, standart çıktı ve hata akışında fark yok.

## 6 · Kapı ve ek turlar

`make -f Makefile -f tests/drivers/mk/235-kusur.mk calistir_kusur235`
üç kipte tanı kodunu, konumu, ileti parçalarını ve çalışan karşılığı
sınar. Geçici bir derleyicide 14 farklı ileti parçası bozulur. Aynı
ikili tekrar kuralını kapatır. Ayrıca döngü iletisi, uzun ad geri dönüşü
ve hatalı bloktan sonra verilen öneri sınanır. Derlenmeyen bozma geçersiz sayılır.

İlk turda en çok eksik veya yinelenen yönlendirme gördüğüm üç aileyi
üçer komşuyla ölçtüm. Her ailede bir örnek tüm ipuçlarını veriyordu.
İkinci turda her ailede üçü de geçti.

- Eşleş sonucu atama ve dönüşte fazladan noktalı virgül de açıklanır.
  Noktalı virgülsüz yazımda yalnız deyim uyarısı kalır.
- Ham metin başında bir, iki veya üç bitişik kare tek uyarı verir.
  Makine çıktısı her karenin konumunu korur.
- Boş dal, atama ve `else if` için ilk ileti Türkçe karşılığı gösterir.

Üçüncü turda yan yana hatalar, ayrı kareler, ayrı ham metinler ve
bildirimle başlayan dallar sınandı. Sonraki bağımsız hata korunuyor.
Atama ve bildirim içeren yabancı dal sözcüğünden sonra ayrıştırıcı
ikinci bir P001 de verebiliyor. [C235-014](codex235_yamalar/234.md)
bu örneği içeriyor. [C235-015](codex235_yamalar/154.md) görev tabanında
da görülen belge kapısı hatalarını kaydediyor. Kapı sonuçları [ilerleme kaydında](../../otomasyon/chatgpt/codex235_ilerleme.md).
