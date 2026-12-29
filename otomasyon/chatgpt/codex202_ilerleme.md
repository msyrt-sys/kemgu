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
öğeyi sayma eski kitaplığa göre 47× kazandırdı. Sıralı birleştirmede iki adayı birlikte alma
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

## Ara ölçüm ve ek işler

02.25 · Kısa desenleri ayrıştırıcı kurulumundan önce işleme, metinde
ilk aday blokta durma ve maske indirgemesini bölme sonrasında eşlik
dört grupta yeniden 100000 tur + 1 MiB geçti. 8 KiB'de C'nin %80'ine
ulaşan iş sayısı aynı ölçücüyle 6/30'dan 13/30'a, üç boyda toplam
26/90'dan 43/90'a yükseldi. Ek işler kare transpoz, çok satırlı
dosya, sınıfla arama ve Z31 alt dizisidir. 64 baytlık gerilemeler,
tek tahsis ve tek kopya sınırları [bulgularda](../../docs/drivers/codex202_bulgular.md).
198 tablosunu koruyarak tarihsel oranı 202 tablosuna aldım.

## Kapanış

- calistir_lig198, calistir_hiz195, calistir_hiz187, calistir_hiz175,
  calistir_hiz180, calistir_stdlib_check, calistir_stdlib_ithal (30/30),
  regex-kahin (6000) ve dosya119 (62 × 2) son kitaplıkta geçti.
  calistir_std110, calistir_ag_kosum (2/2 yerel istemci),
  calistir_kripto_kosum ve 113-basarim.mk ile calistir_std113 geçti.
  calistir_asan_matris 17/17 geçti. ASan gölge alanı nedeniyle sanal
  bellek yerine ASAN_OPTIONS=hard_rss_limit_mb=2048 kullanıldı.
- 02.27 · calistir_hiz172 üç ayrı koşumda kırmızı. 22 işin doğruluk
  denetimi geçti. Son koşumda CPU 8 üzerinde son tekrar oranları
  birlestir için 1,0685 ve 1,1127 (tavanlar 1,067137 ve 1,079147),
  tarama için 0,4373 ve 0,4348 (0,431852 ve 0,428065). İki şablon
  da kitaplık almıyor. dca568407 ve çalışma ağacından ayrı ayrı
  ana.kem.in ile birleştirilip build/kemgu --llvm ile üretildiğinde
  iki sürümün LLVM çıktıları aynı. SHA-256 önekleri sırasıyla
  fd12a3b70927 ve bdd186dd5664. Eşiklere dokunulmadı.
- 02.28 · Altın çıktı aracında 31 eski satırın kaynak karması değişti,
  tabandan eksik 13 program için 26 satır eklendi. Sekiz genel arayüz
  karması, yedi tanı karması ve bütün eski çıkış kodları sabit kaldı.
  Altın sonuç aracında cg_dongu_baslik ve cg_vek194_temel için ikişer
  yapı/bölge kaydı ile iki çalışma kaydı eklendi. İkisi de 42 döndü.
  calistir_altin_sonuc ARM64 üzerinde QEMU çağıracağı için koşulmadı.
  tests/lig202/konak202.py --onay yalnız bu altı ek satırı kabul etti.
  x86 için kaynak karması denetlendi, beş çalışma satırı yeniden
  ölçülmeden korundu.

- Altın sonuç denetimi yazma seçeneği olmadan yinelendi. 4052 yerel
  ölçüm ve beş korunan satırla fark çıkmadı. calistir_altin_cikti
  4571 satırda sıfır fark verdi.
- calistir_kapi_kayit, calistir_kapi178, calistir_kapi_kapsam (631/631),
  calistir_kapi_butcesi (58 sınama, bir atlama), calistir_tarif_tasinabilir
  (172 dosya), calistir_uretilenler (65 dosya) ve lint geçti.
  calistir_sabotaj158 sıfır hatayla geçti. 885 kaydın 160'ı statik
  olarak çözülemedi. Geniş koşum kaydı olmadığı için yerleşim doğrulanmadı.
  calistir_chatgpt_kopru kart ve 323 testi geçti.
- İlk belge denetimi kapsam dışındaki dört envanter satırını reddetti.
  Araç yalnız kök ve belgeler altındaki Markdown belgelerini sayıyor.
  Mevcut kayıtlar 150 dosyanın tamamını kapsadığından 202 envanteri
  başlıktan ibaret. calistir_belge_baglari ve calistir_belge154 geçti.

## Ek kapılar ve teslim ölçümü

02.32 · Ek calistir_hiz185 metin sonuçları doğruyken sayım farkı buldu.
Beklenen yükleme, seçim ve eşitlik sayıları 541, 116, 381, gelenler
394, 116, 405 idi. Görev tabanı beklenen üç sayıyı da verdi.
Kısa girdide geniş yükü kurmamak için 512 bayt altında 16'lık tarama
korundu. Metin eşliğinde 0–1024 boyları döngüye alındı. 100000 tur
ve 1 MiB yeniden geçti. calistir_hiz185 bütün işleriyle geçti.
calistir_dizi_sinir_test 130/130, calistir_dizi_uzat_test 7/7 ve
calistir_dizi_perf_test 6/6 geçti.

02.35 · Beş süreç ve üç boyla 90 ölçümün tamamı yenilendi. Son ölçümde
%80 eşiği 8 KiB'de 6/30'dan 12/30'a, üç boyda 24/90'dan 41/90'a
yükseldi. Değişmeyen uzanti için iki koşumda sırasıyla %81,48 ve
%78,57 ölçüldü. Son tablo her iş için son koşumu kullanıyor.
calistir_lig202 25 saniyede 90 satırı, 30 komut sınırını, dört eşlik
grubunu ve 20 bozmayı doğruladı. Altın çıktı üreticisi metin için
dört kaynak kaydını güncelledi.

02.36 · Yeni taramada calistir_lig198 içindeki son_indeks bozması
görünmez oldu. Yokluk örneğinin tümü 64 baytlık döngüde atlanıyor,
bozulan 16 baytlık kuyruk hiç çalışmıyordu. İlk baytta tek Z olan
ikinci bir 8192 bayt örneği yalnız prova kipine eklendi. Özgün
yokluk ölçümü ve tavanları korunuyor. Ek örneğin sağlam sürümü
geçti, bozma beklenen 0 yerine 63 verdi ve kod 3 ile yakalandı.

02.37 · Son kitaplıkla hiz175, hiz180, hiz185, hiz187, hiz195,
stdlib_check, stdlib_ithal, std110, altin_cikti, belge154,
kapi_kayit ve uretilenler yeniden geçti. calistir_chatgpt_kopru
kart ve 323 testi 62 saniyede tamamladı. Seçici önizlemesi yine
test_tumu önerdi. Tam, geniş ve dayanıklılık takımları ile QEMU
çalıştırılmadı. Uzak erişim, dal değişimi, birleştirme, push ve PR yok.

02.38 · Son prova değişikliğiyle calistir_lig198 26 saniyede,
calistir_lig202 19 saniyede geçti. 20 bozmanın tamamı yakalandı.
calistir_sabotaj158 ve lint yeniden geçti. dca568407 ile karşılaştırmada
31 yol izinli, 160 genel imza ve dizi kapanışları aynı. git diff --check
temiz. Üretilen tablolar ve yüzey haritası ayrı kapanış commit'inde.
