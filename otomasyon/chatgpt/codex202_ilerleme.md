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

## 4. Matris ve karşılaştırma

02.11 · Genel vektör yükü metin ve karakter için V001 verdiğinden
16 öğelik genel karşılaştırma döngüleri kullanıldı. 8 KiB'de eşitlik
yaklaşık 5×, sıralama 18,7×. 45×45 transpoz 1,39×. Dizi ve sayı
grupları ayrı ayrı 100000 tur ve 1 MiB geçti, dört panikte SIGABRT
ve iki çıktı aynı. İlk eşlik makrosu rastgele çarpanı iki kez
üretti. Çarpanı çağrı önüne alınca iki kola aynı girdi gitti.
hiz175, hiz180, stdlib_check ve stdlib_ithal geçti. Seçici test_tumu.
hiz172 birlestir ve tarama sürelerinde kırmızı. Bu iki şablon
değişen kitaplıkları kullanmıyor. Kapanışta yeniden ölçülecek.

Ek deneylerde öbekte kökü elde tutma 1,60×, dar aralıkta en sık
öğeyi sayma qsort kullanan eski C karşısında değil, eski kitaplığa
göre 47× kazandırdı. Sıralı birleştirmede iki adayı birlikte alma
0,83×, tek ekleme noktasına indirme 0,75× verdi. İkisi geri alındı.

## 5. Dosya satırları

02.14 · İlk düzenlemede yardımcı dışındaki değişikliklerin diske
yazılmadığını üretilen uzanti kodundan gördüm. Düzeltirken eksik
yardımcı T002 verdi. Son biçimde dosya_baytlari tanımı ve iki çağrı
doğrulandı. 100000 dosya + 1 MiB, dosya119 (62 × 2), hiz175 yeşil.
Noktasız yolda kopyayı kaldırınca 7,45×, satır listesinde 1,85×,
tek satırda 1,13×. Seçim yine test_tumu. Dosya akışı ile satır
metni arasında işaretli bayta dönüşüm için ek kopya kalıyor.

## 6. Eşlik ve ölçücü denetimi

02.17 · tests/lig202/eslik.py dört grupta ayrı ayrı 100000 tur ve
1 MiB geçti. 65535–65537 baytlar, bozuk UTF-8, boş metin, kısa ve
eksik dosya, NUL, işaretli uçlar ve dört ayrı panik dahil. Salt
çıktı eşliği karşılaştırılıyor. Seçim test_tumu. calistir_lig202
23 sn, 30 komut tavanı, 4 × 1024 tur ve 20 çıktı bozması geçti.

Üç bozma ilk denemede sessizdi. Çift uçlu aramada eşleşme skaler
kuyruktaydı, 33 bayt geriye taşındı. Transpozda 45 mod 11 = 1
olduğu için yanlış şerit aynı değeri taşıyordu, her konuma ayrı
değer kondu. Öbekte yerinde sonuç yerel dizi başlığının adresiydi,
çağrı bitince geçersizdi. Başlık süre dışında kendi bölgesine
kopyalandı. Üçü de artık yalnız beklenen işte fark kodu 3 veriyor.
C tarafında da dar aralık sayımı ve noktasız yol denetimi etkin.

## 7. Üretici ve çalışma zamanı

02.19 · tests/lig202/incele.py ile iki yerel girişte aynı LLVM
doğrulandı. C202-001 geniş maske, C202-002 birleştirme, C202-003
satır okuma, C202-004 bayt kopyası. İki çalışma zamanı taslağı
git apply --check ile denetlendi, uygulanmadı. Seçim test_tumu.
