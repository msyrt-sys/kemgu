# Dalga 62 · Okuyucu T4

Spark üzerinde her bölümün seçicisi kendi commit'inin geçici, dalsız
çalışma ağacında çalışır. İlk taban 681a5f59, sonrası önceki bölüm.
Seçimden önce test_tumu denetimi yapılır. Sonuç tablosu aşağıdadır.

## 1 · Tablo
İçerik ölçümü, açıklama, kalın başlık ve yayılım. 5.000 girdi iki
derleyicide geçti. Çakışma denetiminde eşitliği kaldırınca çıkış 3.
QMP örneği [tablo](dalga56_ekranlar/28_tablo.png).

## 2 · İç içe tablolar
Üç kat ve görünüm dışındaki alt ağacı atlama. Dördüncü katı kabul eden mutasyon çıkış 2 verdi.

## 3 · Listeler
Başlangıç, ters sıra, harf ve Roma, alt liste ve tanım örnekleri geçti. Ters başlangıç 1 olunca çıkış 1.

## 4 · Kod ve boşluk
Sekme, satır sonu, normal kip ve yatay genişlik geçti. Sabit sekiz boşluk mutasyonu çıkış 1.

## 5 · CSS display
Başlık, satır, hücre, gizleme, bilinmeyen değer, liste ve satır içi blok. table-caption kaldırılınca çıkış 1.

## 6 · Seçim ve pano
Fare, Shift+ok, Ctrl+C ve pano boyu sınaması. Tam sığan harfi dışlayınca çıkış 5. Yardım dizini yeniden üretildi.

## 7 · Kaydetme
Ad, uzantı ve görünür metin testi. Çift noktayı kabul eden mutasyon çıkış 2. QEMU sonrası FAT okuması eklendi.

## 8 · Bağlantı hedefi
Ctrl+K ve Ctrl+Enter. Son harfi atlayan mutasyon çıkış 2. Bölüm 7 QEMU koşusunda Esc masaüstünü kapattı. Bekleyen kayıt onayını genel Esc denetimine ekledim.

## 9 · Yakınlaştırma
Üç ölçek, satır kırılması ve DOM dayanağı geçti. Dördüncü ölçeğe izin verilince çıkış 2.

## 10 · Okuma kipi
400 piksel, nav/aside/footer ve geçmiş. footer görünür kalınca test çıkış 1. FAT kâhiniyle bulunan LF hatası da düzeltildi.

## 11 · Büyük belge
1 MiB ve 20.000 düğüm. İlk çizime kadar ortanca C 472,19 ms ve self 450,81 ms. Tepe 173.500 / 175.584 KiB. 1.072 glif ve 21.440 mavi piksel. T1 tavanına indirince çıkış 1.

## 12 · Bozuk HTML
Örtük li/td kapanışları geçerli. Eksik kapsayıcı ve yanlış ebeveyn tanılı. ol tanısını kaldırınca çıkış 1. Bölüm 7 FAT doğrulaması iki derleyicide geçti.

## 13 · Kodlama
ISO-8859-9, meta, HTTP önceliği, bozuk UTF-8 ve bilinmeyen kod. Ğ eşlemesini değiştirince çıkış 1.

## 14 · Yönlendirme
Göreli yol ve sorgu, boş Location, beş ve altı geçiş ile HTTPS düşüşü. Düşürmeyi kabul ettiren değişiklik çıkış 4.

## 15 · Erişilebilirlik
Tab, Shift+Tab, alternatif metin, çerçeve ve Enter. Geri dolaşım mutasyonu çıkış 2. U+FFFD ekran beklentisi fontun kendi eşlemesine bağlandı.

## 16 · Envanter ve belgeler
25 tarayıcı kaynağı ve 16 deney dosyası iki lexer'da sıfır. Belgede TABLO_KAT değişince denetim rc 1. Lint için görev dosyası a7372aee ile sabitlendi ve kapı haritası eklendi. Kodlama ekranı iki derleyicide geçti.

## 17 · Yük taraması ve teslim
Dalga 59–61 taraması bölüm 16 kopyasında başladı. T4 ayrı çalışır. Bölüm günlüklerindeki 5 grup doğrulandı. Self yönlendirme satırını silince belge grubu reddedildi. Ek havuz sonrasında birleştirme ve son takım sonuçları aşağıda.

## 18 · Ek 1 · Kayan resim
Sol, sağ, yetersiz genişlik ve bilinmeyen değer. Sağ konumu sıfırlayınca çıkış 2. T1/T3 stil dökümleri geçti.

## 19 · Ek 2 · Geçmiş ve seçim
Ters seçim normalleştirmesi kaldırılınca çıkış 1.

## 20 · Ek 3 · Açılır ayrıntılar
İç içe özetlerde open ve kullanıcı tercihinin karşılaştırması ters çevrilince çıkış 1.

## 21 · Ek denetim · Dar tablo ve kayıt onayı
Önceki sütun hesabı çıkış 7, C1 süzgeci devreden çıkınca kayıt testi çıkış 2 verdi. Fareyle iptal QMP akışına eklendi. Üç ek ekran T4 belgesine bağlandı.

## 22 · Yük düzeltmesi · Araç çubuğu
Okuyucu adının kaldırılması eski QMP kâhinini kırdı. Ad geri kondu. İki düğmenin tıklama alanlarını ve tüm araç satırını denetleyen T4 sınaması eklendi.

## 23 · Yük düzeltmesi · Liste girintisi
Dış ul içeriğini tekrar bir em sağa öteleyen mutasyon çıkış 5 verdi. T2 tam kare kâhini değiştirilmedi.
