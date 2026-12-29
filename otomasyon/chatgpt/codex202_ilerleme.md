# Dalga 202 ilerleme notu

Başlangıç 30 Aralık 01.58 TRT. Dal codex/dalga202, görev dca568407,
ebeveyn 98d247269. ARM64, en çok iki make işi. Her bölümde
`python3 -B tools/kapi/kapi_secici.py --taban dca568407` önizlemesi
kullanılıyor. Eşlenmeyen yollar test_tumu seçtiği için kullanıcı eki
gereğince test_secili yerine doğrudan kapılar çalıştırılıyor.

## 1. Kıyas

02.02 · Taban hiz175 (17 modül) ve hiz180 geçti. 26 iş × 3 boy × 3 süreçte
C, görev tabanı ve çalışma ağacı çıktı eşliği geçti. İlk C denemesinde
kod noktaları ve JSON'un yalnız skaler olması oranı şişirdi. ASCII hızlı
yolları eklendi. 8 KiB taban oranları %27,30 ve %48,41 oldu. Desen
komutlarını paketleyen ölçüm dizisine iki yanda da baştan yer ayrıldı.

## 2. Düzenli ifade

02.04 · 8 KiB ara/eslesir/tum_bul 1,24/1,18/1,20×, ara_gruplar
5,50×. İlk komut dizilerini desen boyuna göre ayırmak yavaşlattı,
geri alındı. Düz desen doğrulama için 1 MiB'de 1,29×. regex-kahin
6000 desen, hiz187, hiz195 ve lig198 geçti. Üst yarı maskesi, blok
sınırı ve grup adayı bozmaları kırmızı. Görev tabanıyla 100000 metin
ve 1 MiB eşliği geçti. Seçici tam takımı önerdi.

## 3. Metin

02.07 · 100000 tur ve 1 MiB eşliği, hiz187, hiz195, lig198 ve mevcut
aramayı, UTF-8'i, blok sınırını bozan denemeler geçti. Seçim test_tumu.
Geniş maskeyi bölen deneme indekste 0,56× verdi. Baytı önce bölünce
indeks 1,23×, son_indeks 1,85×, bul_tum 1,27×, degistir_ilk 2,88×,
kod_noktalari 1,82×, tekrarla 1,54×. Üçlü biriktirme (0,86×)
ve JSON işaret biti çevirme (13 süreçte 0,57×) geri alındı. Tek
tahsis mevcut metin yerleşikleriyle bütün boylarda garanti edilemiyor.
