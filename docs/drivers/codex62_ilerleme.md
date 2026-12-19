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

## Seçici ve bölüm sonuçları

Her satırda `make test_secili TABAN=<taban>` çalıştı. Bölüm sütunu konak, ölçüm ve varsa ilgili QEMU kiplerinin dönüş kodudur. Bölüm 7 ve 13 için düzeltme sonrası tekrarlar ayrıca gösterilir.

| Bölüm | Commit | Taban | Kapı | Seçici rc | Bölüm rc |
|---|---|---|---:|---:|---:|
| 1 | 0f77c8bd | 681a5f59 | 5 | 0 | 0 |
| 2 | b92b3b88 | 0f77c8bd | 5 | 0 | 0 |
| 3 | 00b67b9f | b92b3b88 | 5 | 0 | 0 |
| 4 | c2bfb9b9 | 00b67b9f | 5 | 0 | 0 |
| 5 | 0d890e4c | c2bfb9b9 | 5 | 0 | 0 |
| 6 | 03cc5316 | 0d890e4c | 5 | 0 | 0 |
| 7 | 6b2a75fb | 03cc5316 | 5 | 0 | 2 → 0 |
| 8 | 2d410326 | 6b2a75fb | 5 | 0 | 0 |
| 9 | 382a1573 | 2d410326 | 5 | 0 | 0 |
| 10 | 6224fb02 | 382a1573 | 5 | 0 | 0 |
| 11 | d361e822 | 6224fb02 | 4 | 0 | 0 |
| 12 | 0729d645 | d361e822 | 5 | 0 | 0 |
| 13 | 7644825d | 0729d645 | 5 | 0 | 2 → 0 |
| 14 | c28ae94a | 7644825d | 5 | 0 | 0 |
| 15 | 67579a79 | c28ae94a | 5 | 0 | 0 |
| 16 | f0bd5542 | 67579a79 | 4 | 0 | 0 |
| 17 | 09c7ab5b | f0bd5542 | 5 | 0 | 0 |
| 18 | 06ad1154 | 09c7ab5b | 5 | 0 | 0 |
| 19 | 05dc1597 | 06ad1154 | 5 | 0 | 0 |
| 20 | 3cdcae6f | 05dc1597 | 5 | 0 | 0 |
| 21 | 9cb0cfbe | 3cdcae6f | 4 | 0 | 0 |
| 22 | af36df23 | 9cb0cfbe | 4 | 0 | 0 |
| 23 | 7aa5ca02 | af36df23 | 3 | 0 | 0 |

İlk T2 masaüstü geri uyum sınamasının ve düzeltmelerin sonuçları
yük tablosunda ve [bulgularda](codex62_bulgular.md) yer alır.
Kapsamdaki üretilen yardım dosyalarını seçicide belge kapılarına
eşledim. Bölümler arasında test_tumu seçilmedi.

## Ara tam takım 10

Spark, 6224fb02, 19.12.2026 14.26–14.57. Yerel
`make -k -j10 --output-sync=target test_tumu_olcum` rc 0.
265 kapı, 31 dk 07 sn. Köprü 283 test, T3 12/12 ve T4 10/10.
Geçici dizin 0 → 0. Günlükteki 18 ATLANDI ifadesi beş düşük bellekli
konuk, on iki artımlı derleme sayacı ve bir Lean açıklamasından geliyor.
Beş kapı ve dört grup süre uyarısı verdi. Eşikler değiştirilmedi.
İlerleyen bölümlerin seçicileri ve yük taraması ayrı build dizinlerinde
ara takımla kısmen eşzamanlı çalıştı.

## Yük taraması

Spark'ta her gruba aynı iki işlemcide iki TCG yük konuğu eşlik etti.
Önceki dalgalar f0bd5542 ile 25/26 geçti. dalga60-masa ilk denemede
araç çubuğu, af36df23 ile dış liste konumunda rc 2 verdi. 7aa5ca02
ile hem tek başına hem yük altında iki derleyicide geçti. T2 tam kare
beklentisi, süreler ve önceki testler değişmedi.

3cdcae6f ile T4 gruplarının tamamı geçti. 9cb0cfbe ile konak, ölçüm
ve değişen tablo ile kayıt ekranları yük altında tekrar geçti.
af36df23 ile tüm test-dalga62 hedefi rc 0. 18 konak örneği, 17 ekran
senaryosu × 2 derleyici ve altı ölçüm satırı ayrı günlük denetiminden
geçti. 7aa5ca02 ile liste ekranı da yeniden üretildi. Her iki lexer
25 tarayıcı kaynağında ve 19 deney dosyasında sıfır güvensiz blok buldu.

| Kapı | Son süre (sn) | İşlemci doluluğu | rc | Başarı satırları |
|---|---:|---:|---:|---|
| dalga43-tarayici | 150.46 | %100.0 | 0 | Tam |
| dalga59-css | 11.81 | %100.0 | 0 | Tam |
| dalga59-ek | 4.06 | %100.0 | 0 | Tam |
| dalga59-html | 4.3 | %100.0 | 0 | Tam |
| dalga60-ag | 3.54 | %100.0 | 0 | Tam |
| dalga60-ekran | 38.06 | %100.0 | 0 | Tam |
| dalga60-envanter | 1.72 | %100.0 | 0 | Tam |
| dalga60-getir | 184.71 | %100.0 | 0 | Tam |
| dalga60-kutu | 2.68 | %100.0 | 0 | Tam |
| dalga60-masa | 276.17 | %100.0 | 0 | Tam |
| dalga60-yerlesim | 24.23 | %100.0 | 0 | Tam |
| dalga61-alan | 4.36 | %100.0 | 0 | Tam |
| dalga61-bulanik | 10.78 | %100.0 | 0 | Tam |
| dalga61-butce | 1.35 | %100.0 | 0 | Tam |
| dalga61-cerez | 1.54 | %100.0 | 0 | Tam |
| dalga61-dis | 2.72 | %100.0 | 0 | Tam |
| dalga61-ek | 211.82 | %100.0 | 0 | Tam |
| dalga61-envanter | 2.49 | %100.0 | 0 | Tam |
| dalga61-form | 1.03 | %100.0 | 0 | Tam |
| dalga61-genis | 3.1 | %100.0 | 0 | Tam |
| dalga61-gezin | 2.3 | %100.0 | 0 | Tam |
| dalga61-gonder | 2.03 | %100.0 | 0 | Tam |
| dalga61-qemu | 732.09 | %100.0 | 0 | Tam |
| dalga61-resim | 2.7 | %100.0 | 0 | Tam |
| dalga61-resim-bulanik | 1.18 | %100.0 | 0 | Tam |
| dalga61-stil | 1.23 | %100.0 | 0 | Tam |
| dalga62-belge | 486.69 | %100.0 | 0 | Tam |
| dalga62-duzen | 562.91 | %100.0 | 0 | Tam |
| dalga62-etkilesim | 445.17 | %100.0 | 0 | Tam |
| dalga62-konak | 83.57 | %100.0 | 0 | Tam |
| dalga62-olcum | 25.23 | %100.0 | 0 | Tam |

## Son tam takım

9676b364 üzerindeki ekran ve ilerleme güncellemesinde
`make test_secili TABAN=7aa5ca02` iki kapı seçti, rc 0.
Dalga 61 ana dala #488 ile girdi. `git merge origin/main` ile
f8de9f35 çakışmasız birleşti. Birleştirme commit'i a8bc66ed.

Spark, 19.12.2026 15.09–15.37, yerel
`make -k -j10 --output-sync=target test_tumu_olcum` rc 0.
265 kapı, 27 dk 19 sn. Köprü kartı ve 291 test geçti. Günlük
denetiminde T3 12/12, T4 18/18, eksik veya yinelenen sonuç yok.
Geçici dizin 0 → 0. ATLANDI ifadelerinin dağılımı ara takımla aynı.
Tam takım iki kez çalıştırıldı. Sonraki onay entegrasyon betiğine ait.

Süre uyarıları aşağıdadır. Bunlar zaman raporundan alınmıştır.
Derleme belleği ve süre tavanları değişmedi.

| Kapı veya grup | Ölçülen sn | Bütçe sn |
|---|---:|---:|
| calistir_kem_os_arm_ag | 411,603 | 60 |
| calistir_bm_x86_boru | 346,797 | 179 |
| calistir_cekirdek_onbellek | 165,133 | 138 |
| calistir_bm_x86_apic | 1015,870 | 412 |
| calistir_bm_x86_cok_surec_cocuk | 909,510 | 408 |
| calistir_bm_x86_ekran_fare | 683,202 | 667 |
| calistir_bm_x86_kaynak_cocuk | 868,791 | 533 |
| calistir_bm_x86_kaynak_editor | 801,928 | 600 |
| calistir_bm_x86_v1_tam | 567,291 | 566 |

Kapsam denetimi origin/main karşısında 71 yolu kabul etti. Bunlardan
biri a7372aee ile gelen görev dosyasıdır. Bu dosya değiştirilmedi.
Genel test-drivers içinde kapsam dışı eski SSH hedefleri bulunduğundan
doğrudan tarayıcı kapıları kullanıldı.
