# Dalga 60 · Spark · codex/dalga60

19 Aralık, 06.09 TSİ. Dokuz ana madde 17 bölüme ayrıldı.
1–5 kutular, döküm, bloklar, satırlar, sınır taraması.
6–10 zemin, yazı, piksel karşılaştırma, kaydırma, URL.
11–15 HTTP, HTTPS, masaüstü, etkileşim, envanter.
16–17 belge ve yük. Üç ek ve son iki teslim koşusu.
Tüm ara takımlar Spark üzerinde sırayla, koşucusuz
`make -k -j10 --output-sync=target test_tumu_olcum` ile ölçülür.

## 1 · Kutu ağacı · 06.15

T1 görünürlük çıktısından anonim bloklar, liste imi ve inline-block. 13 kutu ve gizli gövde iki derleyicide geçti. Anonim blok koşulu kaldırılınca test çıkışı 1.

## 2 · Kutu dökümü · 06.15

Python ile üç kardeşin 5³ görünümünün tümü üretildi. dalga60-kutu iki araçta 125/125. İm koşulunu ters çevirmek ilk list-item örneğinde çıkış 3 verdi.

## 3 · Blok ölçüleri · 06.16

İç ve dış x,y,w,h dökümleri iki araçta 72/72. Yüzde, taşma, 2 ve 4 kenar, otomatik pay ve dikey birleşme. Merkezde 2 yerine 3 böleni çıkış 3. Sıfır tavan kaydı eklendi.

## 4 · Satır yerleşimi · 06.18

54 satır dökümü iki derleyicide geçti. normal, pre, nowrap, üç hizalama, üç punto ve iki ağırlık. Kalın satıra fazladan piksel mutasyonu çıkış 3. İlk karşılaştırmada nowrap taşmasında yarım boşluk ölçüldü, düzeltildi.

## 5 · Sınırlar · 06.19

60003 tohumu ile 5.000 sayfa ve dört uç durum, C ve self-host geçti. Font sınırını 20 piksel aşan mutasyon çıkış 7 verdi. test-dalga60 beş program geçti.

## Ara tam takım 5

c9ed0933, 06.19–06.43 TSİ. Spark yerel, 24 dk 13 sn, 265 kapı,
çıkış 0. Köprüde 254 test, beş T2 satırı. 18 ATLANDI satırı içinde
12 artımlı derleme, beş düşük RAM ve bir Lean açıklaması var.
Geçici dizin 0 → 0. ARM ağ ve x86 boru süre uyarıları sürdü.

## 6 · Zemin ve kenarlık · 06.45

192×112 GOP alanı iki x86_64 QEMU konuğunda Python ile piksel eşit. Gizli alt ağaç çizilmedi. Sağ kenarı 1 piksel kaydırma farkı (182,8)–(185,36) bulundu.

## 7 · Metin · 06.46

PSF 8×16, Türkçe, iki kat kalın başlık, madde imi ve mavi bağlantı. Her iki QMP görüntüsü Python ile aynı. Alt çizgiyi yukarı taşıma farkı (36,18)–(60,20).

## 8 · Eşdeğer belge karşılaştırması · 06.46

Farklı HTML ve CSS ile aynı görünüm, iki QEMU ve Python aynı 21.504 pikseli üretti. Yüzde boyu 200 → 150 yapmak (0,41)–(192,73) farkı verdi.

## 9 · Kaydırma · 06.47

İki QEMU konuğunda son yedi satır ve yalnız yedi çizilen harf doğrulandı. Beş uç durum iki derleyicide geçti. Büyük adımı sıfıra indirme çıkış 2.

## 10 · İstek URL ve yönlendirme · 06.47

İndir sayfa yolunda mutlak URL ve Location normalleştirmesi. İki araçta 17 URL, iki x86_64 ELF ve 14 kayıt sıfır tavan geçti. HTTPS düşüş denetimi kaldırılınca çıkış 7.

## Ara tam takım 10

0e11424a, 06.47–07.10 TSİ, 22 dk 37 sn, 264 kapı, çıkış 2.
Köprü 256 test, 18 ATLANDI satırı. Tek hata calistir_kapi_yuzey.
QEMU dışında boya.kem tüketicisi yoktu ve indir bağımlılıkları
haritayı değiştirdi. Köprüye görünür glif sayısı ve renk testi eklendi.
Yüzey sınırı mutasyonu çıkış 4. Harita yenilendi, 2011 dosya geçti.

5bb610a9, düzeltme sonrası 07.10–07.33 TSİ, 22 dk 46 sn,
264 kapı, çıkış 0. 257 köprü testi, sekiz T2 satırı,
18 ATLANDI, geçici dizin 0 → 0.

## 11 · HTTP ve içerik türü · 07.35

Mevcut HTTP/1.1 GET, Content-Length, gzip ve chunked yolu kullanıldı. İki QEMU konuğunda 9/9 yerel senaryo ve istek sırası geçti. 5 yönlendirme kabul, 6 ret. 2050 bayt alan, bitmeyen parçalar, desteklenmeyen charset ve ASCII ihlali reddedildi. Çift charset kabulü mutasyonu çıkış 5.

## 12 · Sertifika zinciri · 07.37

Yerel test CA ve iki TLS 1.3 sunucusu. İki derleyicide 4/4. Yanlış ad ve yabancı kök, GET gönderilmeden hata ekranı verdi. Yabancı sunucuya geçerli test zinciri verildiğinde olumsuz ekran beklentisi kırıldı.

## 13 · Masaüstü Okuyucu · 07.39

Okuyucu menüsü, gömülü style, pencere, URL girişi, tıklama, gezinme ve kaydırma. İki QEMU ekranı aynı. Sağ uç sınırı dahil edildiğinde test çıkışı 3. 111 konu ve yardım yenilendi. Pencere bütçesi 4096 bayt, 96 açılı ayraç ve 512 CSS baytı.

## 14 · Pencere etkileşimi · 07.42

İki konukta gömülü stil ve 536×256 piksel, kaydırma, tıklama, geri ve ileri, 4097 bayt, 97 ayraç ve TLS ret ekranı geçti. İlk satırı beklemek yarım kareye yol açıyordu. Tam kare kâhini arka planın tek kanallık farkını (0,0) konumunda yakaladı.

## 15 · Envanter ve ortak sınırlar · 07.44

İki derleyici 16 tarayıcı kaynağında sıfır güvensiz blok gördü. Okuma kaydını 1 yapan mutasyon reddedildi. T2 bütçeleri butce.kem, ortak T1 değerleri sinir.kem. test-dalga60, lint ve yüzey haritası geçti. Görev dosyası 7db0b063 ile karşılaştırıldı.

## Ara tam takım 15

637920d3, 07.44–08.07 TSİ, Spark yerel. 23 dk 06 sn, 264 kapı,
çıkış 0. Köprü 259 test ve 10 T2 programı. 18 ATLANDI satırı,
geçici dizin 0 → 0. ARM ağ, x86 boru süre bütçesi uyarıları ve
SMP, MSI, aktarım geçmiş medyanı uyarıları var. Tavanlar korunuyor.

## 16 · Mimari ve bütçe tablosu · 08.09

T2 akışı, kullanım, bellek sahipliği, ağ ve çizim sınırları yazıldı. 16 ortak ve 11 T2 sabiti denetlendi. Yönlendirme sınırını belgede 6 gösterme mutasyonu reddedildi.

## 17 · Yük taraması · 08.19

`python3 -B tests/qemu/dalga60_yuk.py`, iki TCG konuğu, CPU 0 ve 1,
%100 doluluk. 11/11 çıkış 0 ve başarı işaretleri tam. Sekiz kapının
her birinden tek başarı satırı silinince denetim reddetti.

| Kapı | Saniye |
|---|---:|
| dalga60-kutu | 2,25 |
| dalga60-yerlesim | 18,86 |
| dalga60-ag | 2,88 |
| dalga60-envanter | 1,61 |
| dalga60-ekran | 26,90 |
| dalga60-getir | 173,20 |
| dalga60-masa | 130,66 |
| dalga43-tarayici | 144,59 |
| dalga59-html | 3,84 |
| dalga59-css | 10,77 |
| dalga59-ek | 3,72 |

## Ek 1 · Tablolar · 08.20

En geniş satırdan sabit sütun sayısı, kalan pikseller, taşan hücre ve gizli hücre iki araçta geçti. İki QEMU ekranında 3+1 hücreli tablo Python ile eşleşti. Böleni bir artırmak çıkış 2.

## Ek 2 · Görsel alternatifi ve kod · 08.20

İki araçta alt içindeki karakter başvurusu, bağlantı, gizli ve eksik alternatif, pre/code genişlikleri. İki QEMU görüntüsü Python ile eşleşti. src metnini gösteren mutasyon çıkış 1.

## Ek 3 · Büyük belge · 08.22

CPU 10, beş tekrar, 50.000 bayt, 30.000 glif. Çizim dahil C/self 71,34/72,80 ms, en yüksek RSS 17.632/17.636 KiB. 390 görünür glif, mavi → yeşil mutasyonu 9282 yerine 0 mavi piksel verdi.

## Ek doğrulama · Bağlantı ve sınır · 08.24

4.096 bayt + 96 ayraç kabul edildi. İki QEMU konuğunda doğrudan iki sözcüğün arasına tıklamak hedefe ulaştı. Bağlantı karşılaştırmasını ters çevirme çıkış 7 verdi.

## Eklerden sonra yük

d3619ce9, 08.24–08.33, CPU 0 ve 1, iki TCG konuğu,
%100 doluluk, 11/11 eksiksiz ve çıkış 0. Saniye cinsinden
kutu 2,26, yerleşim 21,34, ağ 2,88, envanter 1,63, ekran 35,78,
getir 178,96, masa 149,65, eski tarayıcı 145,41, T1 HTML 3,84,
CSS 10,81, T1 ekler 3,73. Üç TSV yeniden üretildi ve birebir eşleşti.
Lint, 2017 kaynaklı kapı haritası ve 61 yolun kapsam denetimi geçti.

## Ardışık teslim takımları

Spark, 67ee4c16. Her iki koşu öncesinde geçici dizin ve Python
önbellekleri temizlendi. Yerel komut
`make -k -j10 --output-sync=target test_tumu_olcum`.

| Koşu | TSİ | Süre | Kapı | Çıkış | Geçici dizin |
|---|---|---|---:|---:|---|
| son1 | 08.33–08.56 | 22 dk 43 sn | 264 | 0 | 0 → 0 |
| son2 | 08.56–09.19 | 22 dk 41 sn | 264 | 0 | 0 → 0 |

Her günlükte 261 köprü testi ve 12 T2 programının her biri tam
bir kez görüldü. Tablo testinin başarı satırı kaldırılınca teslim
denetimi iki günlüğü de reddetti. 18 ATLANDI satırı ara takım 5
ile aynı dağılımda. ARM ağ, x86 boru, çekirdek önbelleği ve toplu
APIC ile çok süreç süre bütçesi uyarıları görüldü. Tavan değiştirilmedi.

19 Aralık 06.09–09.19 TSİ, yaklaşık 3 saat 10 dakika. 17 ana bölüm
ve üç ek tamamlandı. Her birinde en az bir olumsuz denetim var.
Üç zorunlu ara takım geçti, 10. bölümde ilk hata düzeltilip tekrarlandı.
İki teslim takımı geçti. Sonrasında yalnız bu sonuç notu eklendi.
[Bulgu ve sınırlar](codex60_bulgular.md) · [T2 belgesi](../../belgeler/Tarayici_T2.md)
