Kitaplıkta 45 modül ve 464 genel ad var. Hepsinin imzası ve açıklaması yayımlandı.
Kripto dışındaki 410 işlev ile 12 tip için 52 çalışan örnek var.
Her örneği derledim, çıktısını karşılaştırdım ve 410 işlevin çalıştığını ayrıca ölçtüm.
37 modüle yalnız yorum eklendi. LLVM çıktılarının tümü tabanla bayt bayt aynı.
Altı modüldeki 12 değişikliği yakalama sayısı üç turda 3, 9 ve 12 oldu.

# Dalga 260 · Kitaplık başvurusu

[Başvuruyu aç](../../belgeler/kitaplik/index.html) ·
[Ad ve örnek dizini](codex260_adlar.tsv) ·
[Koşum günlüğü](../../otomasyon/chatgpt/codex260_ilerleme.md)

## Önce ve sonra

Taban e85821019. 49 kaynakta 451 işlev, 12 yapı ve 1 çeşit bulundu.
Dışa açık adı olmayan dört kaynak için boş bölüm üretilmedi.
[Sözleşme tablosu](../../tools/belge/sozlesme.tsv) zaten 464 adı
ve [eski başvuru](../../belgeler/stdlib/README.md) bunların test
bağlarını içeriyordu. Kaynak yorumlarındaki bir kullanım parçasını,
beklenen çıktısıyla tek başına çalışabilen programdan ayrı saydım.

| Ölçüm | Taban | Teslim |
|---|---:|---:|
| Hemen önce sözcük içeren yorum bulunan ad | 372 | 372 |
| Modül sonunda yapılandırılmış açıklaması olan ad | 0 | 422 |
| Kaynak yorumundan çıkarılan program | 0 | 52 |
| Böyle bir programa bağlı ad | 0 | 422 |
| Salt başvurudaki kripto adı | 42 | 42 |

İlk satır yalnız komşuluğu ölçer. 92 adın hemen üstünde böyle bir
yorum yoktu. Özgün satır konumlarını korumak için bütün yeni yorumlar
modül sonunda. Her işlev için parametre adı ve tipi imzadan, davranış
ve hata koşulu ilgili `@ad` kaydından gelir. Kripto ağacındaki 41
işlev ve bir yapı için mevcut sözleşme ile imza kullanıldı.
Bu dalgada kripto örneği üretilmedi.

## Okuma ve yeniden üretme

Dizinde örneğin `dizi ilk` yazınca `ilk` ve `al_ilk_n` kalır.
[Arama bölümünde](../../belgeler/kitaplik/arama.html) bir hedefin
bulunamaması ile sıfırıncı indiste bulunması arasındaki farkı görebilirsin.
Aynı adın başka modüllerdeki karşılığına, kullanılan tiplere ve o adı
kullanan tam programlara bağlantı var. HTML ve arama yerel dosyalarla çalışır.

```sh
python3 -B tools/belge/basvuru260.py
python3 -B tools/belge/sayfa260.py --yaz
make -j2 -f Makefile -f tests/drivers/mk/260-basvuru.mk calistir_basvuru260
python3 -B tests/basvuru260/turlar.py
```

[Üretici](../../tools/belge/sayfa260.py) yazma seçeneği verilmezse
dosyaları karşılaştırır. [Ortak belge envanteri](codex260_belgeler.tsv)
yalnız kökteki ve belgeler altındaki Markdown dosyalarını kabul ediyor.
Bu yüzden şema başlığı var, yeni Markdown satırı yok.
[HTML envanteri](codex260_adlar.tsv) 464 ayrı başvuru adresi
ile 430 ad–program bağlantısını içeriyor.

## Programların kanıtı

[Kapı](../../tests/basvuru260/kapi.py) HTML içindeki kodu ve çıktıyı
kaynak yorumundan çıkarılan metinle karşılaştırır. Her program ayrı bir
geçici dizinde tip denetimi, LLVM üretimi ve Clang ile bağlamadan geçer.
51 program çıkış 0 ve boş standart hata verir. `panikle` için SIGABRT,
boş standart çıktı ve standart hatanın iki satırı birlikte aranır.
Dosya yazan iki örnek boş dizinlerde çalışır. TCP örneğinde 127.0.0.1
üzerinde geçici port açılır, sunucu tek X alır, Y gönderir ve kapanışı görür.

İkinci koşumda [izleyici](../../tests/basvuru260/iz.py) geçici modül
kopyasında işlev girişlerini işaretler. İşaretler ayrıldıktan sonra
çıkış ve iki akış aynı beklentiyi sağlamalı. Boş metin örneğindeki
`uzunluk` çağrısı yalnız çalışmayan kolda geçtiğinden o örnekten
çıkarıldı. Çalışan bayt uzunluğu örneği korundu. Bu hatayı geri koymak
dahil 16 ayrı [bozma](../../tests/basvuru260/boz.py) kırmızı verdi.

## Ek havuz

Altı modülde ikişer koşulu [geçici kopyalarda](../../tests/basvuru260/turlar.py)
değiştirdim. Önce aynı adla içe aktarılan sağlam kopya geçti. Derleme
hatası, beklenmeyen çıkış veya zaman aşımı yakalama sayılmadı.
Her turda en az değişikliği yakalayan üç modüle birer program eklendi.

| Modül | İlk | İkinci | Üçüncü | Ayırt edici girdi |
|---|---:|---:|---:|---|
| bit | 0 | 2 | 2 | −1 ve 0 |
| dizi | 0 | 2 | 2 | İki öğeli dizide −1 ile 3 arası |
| zaman | 0 | 2 | 2 | 1900 ve 2000 |
| arama | 1 | 1 | 2 | [2, 4] içinde 3 |
| metin | 1 | 1 | 2 | Boş metin |
| sayisal | 1 | 1 | 2 | Boş dizi ile [−1, 1] |
| **Toplam** | **3** | **9** | **12** | **Altı yeni program** |

Sonuçlar bu 12 değişiklikle sınırlı. İşlev girişinin görülmesi
işlevdeki her dalın çalıştığını göstermez.

## Bulgular ve kalanlar

- [C260-001](codex260_yamalar/C260-001.md) · İki sıfırda `ekok` panik verirken `ikili_ekok` sıfır veriyor. Ortak bölen adları da farklı.
- [C260-002](codex260_yamalar/C260-002.md) · `k_dene_tam` hatayı koruyor. Eski sözleşme alternatif denediğini söylüyor.
- [C260-003](codex260_yamalar/C260-003.md) · Geçerli kesirlerin bileşenleri sadeleştirilmediyse eşitlik şaşırtabiliyor.
- [C260-004](codex260_yamalar/C260-004.md) · Tabandaki FAT bağımlılığı altın özette eksikti. Üreticiyle yenilendi.

İlk üç bulguda davranış aynı kaldı. Yeni başvuru gözlenen davranışı
açıklıyor. Eski tablonun değiştirilmesi ve olası davranış değişiklikleri
ayrı değerlendirme gerektiriyor. Denemeler Linux ARM64 üzerinde yapıldı.

## Kapanış

13 hedef de geçti. Son başvuru koşumu 60 saniyelik bütçe içinde
12,33 saniye sürdü. Altın tabloda 4632 satırda 0 fark var. Sabotaj158
1164 kayıt için 0 hata bildirdi, 435 dolaylı adayı çözemedi. Bu dalgadan
beş aday var. Geniş koşum kaydı bulunmadığı için yerleşim, yaş ve
kaynak farkı doğrulanmadı. Paralel koşum kuralı gereği tam, geniş ve
dayanıklılık takımları çalıştırılmadı.
