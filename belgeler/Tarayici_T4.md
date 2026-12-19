# Okuyucu T4

Masaüstünde **Okuyucu** uygulamasını açın ve Ctrl+L ile adres girin.
[Genel kullanım](KEMGU_OS_Kullanici_Kilavuzu.md) ile masaüstü yardımının
kaynağı aynıdır. [T1](Tarayici_T1.md), [T2](Tarayici_T2.md) ve
[T3](Tarayici_T3.md) ortak sınırları ve önceki sürümlerin davranışını anlatır.

## Metinden piksele

T1 belirteçleri yorum ve betik içindeki sözde etiketleri eler. HTTP
charset değeri varsa meta bildiriminden önce gelir. Aksi halde ilk
meta charset kullanılır. Varsayılan UTF-8'dir. ISO-8859-9 dönüşümü
Latin-1'den ayrılan altı harfi eşler. Geçersiz UTF-8 için U+FFFD üretilir.
Bilinmeyen kodlamada durum satırı uyarır ve ASCII dışındaki her bayt
U+FFFD olur. İndir, ekleri dönüştürülmüş DOM üzerinde bulur. Borudaki
ilk tanı alanının üst iki biti dönüşümü bildirir. Masaüstü özgün HTML
baytlarını saklar ve ayrı bir UTF-8 kopyası üzerinde çalışır.

![Latin-5 Türkçe](../docs/drivers/dalga56_ekranlar/40_kodlama.png)

Göreli Location her adımda son URL üzerinden çözülür. Sorgu korunur,
parça ağ isteğinden çıkar. Beş yönlendirmeden sonra yeni bir geçiş veya
HTTPS'ten HTTP'ye geçiş reddedilir. Test sunucuları 127.0.0.1 üzerindedir.

![Yönlendirme sonucu](../docs/drivers/dalga56_ekranlar/41_yon.png)

## Yerleşim

Okuyucu ilk geçişte görünür hücrelerin dolu sütunlarını, en uzun sözcük
ve tek satır genişliklerini ölçer. Yayılımlı hücrenin isteği sütunlara
paylaştırılır. İkinci geçişte önce asgari genişlik, sonra tercih edilen
genişlik karşılanır. Artan pikseller eşit dağıtılır. Çok dar sütunda
sözcük bölünebilir. Tek harf bile sığmazsa veya hücre dışında metin
kalırsa tanılı düz akış kullanılır. Satır yüksekliğini o satırda biten hücreler belirler.
Başlık üstte, th varsayılan olarak kalındır. Kenarlıksız hücreye bir
piksel çizgi eklenir. T2'nin yalın yerles girişi eşit sütunları korur.

![Yayılımlı tablo](../docs/drivers/dalga56_ekranlar/28_tablo.png)
![İç içe tablo](../docs/drivers/dalga56_ekranlar/29_kat.png)

Çakışma, geçersiz yayılım veya sınır aşımında “Tablo: düz akış” satırı
görünür. Ağaç kurucu açık kalan tablo ve liste köklerini sayar. Yanlış
ebeveynli hücre en yakın satıra veya tabloya bağlanır. Varsayılan kapalı
li ve td desteklenir. Çizimde görünmeyen alt ağaçların zeminleri atlanır.
Glifler T3'ün bant dizininden seçilir. Tüm belge planı bellekte kalır.

![Kurtarılan liste](../docs/drivers/dalga56_ekranlar/39_onar.png)

ol için start, reversed ve 1, a, A, i, I türleri desteklenir. Roma
aralığı dışında ondalık sayı kullanılır. ul derinliğe göre im değiştirir.
Dış ul soldan başlar. Alt liste ve dd bir yazı yüksekliği kadar girer. pre ve code içinde boşluklar korunur.
Sekme sonraki sekizli durağa gider. Sol ve Sağ yatay kaydırır.
white-space için normal, nowrap, pre, pre-line ve pre-wrap geçerlidir.
display için none, block, inline, inline-block, list-item, table,
table-caption, table-row, table-cell ve satır grupları desteklenir.
Sütun tanımları metin kutusu üretmez. Tanınmayan değer tanı sayısını
artırır ve önceki geçerli değer korunur.

![Türkçe liste](../docs/drivers/dalga56_ekranlar/30_liste.png)
![Sekmeler](../docs/drivers/dalga56_ekranlar/31_kod.png)
![Görünüm](../docs/drivers/dalga56_ekranlar/32_gorunum.png)

## Seçim ve kayıt

Sürükleyin veya Shift ile ok tuşlarına basın. Seçim sınırları iki glif
arasındadır. Ctrl+C metni ortak masaüstü panosuna ve pano geçmişine
aktarır. Son karakter sığmazsa UTF-8 dizisi kesilmeden durulur. Ctrl+K
bağlantı hedefini kopyalar. Uzun URL kısaltılmadan reddedilir. Önce
odak, sonra seçim, bunlar yoksa sayfadaki ilk bağlantı kullanılır.
Ctrl+Enter geçmişte yeni bir kayıt açar. Okuyucu tek sekmelidir.

![Seçim](../docs/drivers/dalga56_ekranlar/33_secim.png)
![Hedefi yapıştırma](../docs/drivers/dalga56_ekranlar/35_hedef.png)

Ctrl+S ardından .txt veya .html uzantılı bir ad yazın. Dosya /ev altında
oluşturulur. Yol ayırıcıları, çift nokta dizisi, iki nokta işareti ve
C0, DEL ve C1 denetim karakterleri reddedilir. Yeni dosya özel oluşturma ile açılır.
Var olan ad için yalnız Enter onaylar. Esc veya tıklama iptal eder. Düz metin tüm görünür
planın metnidir. Gizli öğeler ve resim pikselleri alınmaz. Parola alanı
plandaki maskesiyle yazılır. HTML kaydı özgün yanıt gövdesidir. Ekler,
oturum çerezleri ve sonradan girilen form değerleri kaynağa eklenmez.

![Kayıt onayı](../docs/drivers/dalga56_ekranlar/34_kayit.png)

## Okuma ve erişilebilirlik

Ctrl+=, Ctrl+- ve Ctrl+0 yazıyı 1×, 2× ve 3× arasında değiştirir.
Plan yeniden hesaplanır. İlk görünen metin düğümünün başlangıcı aranır.
Ctrl+R dar sütunda nav, aside ve footer öğelerini gizler. Kip geçmişin
halka yuvasında saklanır. Yeni bir adres aynı yuvayı devralınca sıfırlanır.
Tab ve Shift+Tab görünür bağlantı ve form alanlarında dolaşır.
Bağlantı çerçevelenir, bağlı resmin alt metni durum satırına gelir.
Enter izler. Esc odağı kaldırır.

![Üç kat](../docs/drivers/dalga56_ekranlar/36_olcek.png)
![Okuma kipi](../docs/drivers/dalga56_ekranlar/37_sade.png)
![Klavye odağı](../docs/drivers/dalga56_ekranlar/42_odak.png)

## Sınırlar

[butce.kem](../test/kullanici/tarayici/butce.kem) ile aşağıdaki tablo
otomatik karşılaştırılır. Masaüstü için 4096 ham bayt ve 96 etiket
işareti sınırı geçerlidir. BUYUK_ önekli satırlar yalnız konak deneyine aittir.

| Sabit | Sınır | Birim |
|---|---:|---|
| SUTUN | 16 | Tablo başına sütun |
| SATIR | 128 | Tablo başına satır |
| YAYILIM | 8 | Hücre başına satır veya sütun |
| TABLO_KAT | 3 | İç içe tablo |
| LISTE_SAYI | 999999 | Başlangıç sayısının mutlak değeri |
| ROMA | 3999 | Roma rakamı üst sınırı |
| SEKME | 8 | Glif |
| PANO_BAYT | 1023 | Pano baytı |
| KAYIT_AD | 128 | Dosya adı baytı |
| KAYIT_BAYT | 16384 | Kayıt baytı |
| YAKIN | 3 | Yazı ölçeği |
| OKUMA_EN | 400 | Okuma sütunu pikseli |
| BUYUK_BAYT | 1048576 | Deneydeki HTML baytı |
| BUYUK_DUGUM | 20000 | Deneydeki DOM düğümü |
| BUYUK_MS | 5000 | Birikimli aşama ortancası, ms |
| BUYUK_KIB | 524288 | Süreç tepe RSS, KiB |
| AYRINTI | 16 | Açılıp kapatılabilen ayrıntı sayısı |

## Ölçüm ve doğrulama

Spark üzerinde üç ayrı süreçten alınan ortanca süreler girdi üretiminden
belirtilen aşamanın sonuna kadardır. RSS sütunları üç koşunun en yüksek
değeridir. Derleme hariçtir. 9.998 span, metinleri, bir br ve üç kök
20.000 düğüm oluşturur. Yorum dolgusu HTML'yi 1 MiB'a tamamlar.
İlk görünümde 1.072 glif ve PSF'den hesaplanan 21.440 mavi piksel aranır.

| Son aşama | C ms | Self ms | C KiB | Self KiB |
|---|---:|---:|---:|---:|
| Ayrıştırma | 161,79 | 158,80 | 75008 | 75236 |
| Yerleşim | 446,93 | 451,48 | 173200 | 175104 |
| İlk çizim | 472,19 | 450,81 | 173500 | 175584 |

```sh
make -j8 build/kemgu build/codegen build/kdl_runtime.o build/kdl_runtime_mmio.o
make -f tests/drivers/Makefile.drivers test-dalga62
```

Konak, ölçüm ve QEMU ayrı ayrı dalga62-konak, dalga62-olcum ve
dalga62-qemu ile çalışır. PNG'ler yalnız örnektir. Python kâhini PSF
ve geometriyle pikselleri üretir. Konuk kapandıktan sonra FAT imajı
okunur. İki lexer tarayıcı modülleri ve T4 testleri için sıfır tavanı
doğrular.

Tam HTML ve CSS, JavaScript, sekmeler ve ekran okuyucusu yoktur.
Satır kırılması düz metne de yansır. Tek düğüm içinde yakınlaştırma
aynı sözcüğe dönmeyi garanti etmez. Tablo ölçümü iç içe kutuların
tüm CSS kenarlarını hesaba katmaz.

### Yük altında sınama

Spark'ta `python3 -B tests/qemu/dalga62_yuk.py` iki TCG yük konuğu açar.
T4 için konak ve ölçüm kapılarına ek olarak düzen, etkileşim ve belge
gruplarını iki derleyiciyle çalıştırır. Ardından önceki tarayıcı
kapılarını tarar. Tek grubu seçmek için örneğin `--kapi dalga62-duzen`
kullanın. `--denetle` seçeneğine eksiksiz test-dalga62 günlüğü verilirse
eksik, yinelenen ve atlanan sonuçları denetler.

### Kayan resim

Satır başındaki bir img için float left veya right kullanılabilir.
Metin sonraki satırlarda resmin yanında akar ve altına gelince tam
genişliğe döner. Aynı anda ikinci kayan resim veya metne 32 pikselden
az yer kalması tanılı satır içi yerleşime neden olur. Blok sınırı
resmin altına iner.

### Geçmiş ve ayrıntılar

Ctrl+H son ziyaretleri gösterir. F3 bulunan metni seçer, Ctrl+F seçimi
arama alanına taşır. Ctrl+C ile aynı seçim panoya alınabilir.

İlk doğrudan summary öğesine tıklayın veya Tab ile odağa getirip
Enter ya da Boşluk tuşuna basın. Açılış durumunu details üzerindeki
open belirler. Sayfa değişince açma ve kapama tercihleri sıfırlanır.
Özeti olmayan ve sınır dışında kalan ayrıntılar açık gösterilir.

![Resim çevresinde akış](../docs/drivers/dalga56_ekranlar/43_yuzer.png)

![Son ziyaretler](../docs/drivers/dalga56_ekranlar/44_gecmis.png)

![Açık ayrıntı](../docs/drivers/dalga56_ekranlar/45_ayrinti.png)
