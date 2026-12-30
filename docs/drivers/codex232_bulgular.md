# Dalga 232 · Kitaplık hızı

- KEMGU 90 işin 53’ünde C’yi en az %3 geçti. 65 hedefine 12 iş kaldı.
- Dalga 226’da bu sayı 50, son koşuda aynı derleyiciyle yeniden ölçülen tabanda 51 oldu.
- 32 KiB girdide eşlem araması 3,07 kat, genel küme 2,02 kat, satır okuma 1,16 kat hızlandı.
- Küçük girdide en büyük süre artışı %2,34. 32 KiB tablo zincirinde artış %3,28.
- Kit232 geçti. Lig 198 tablosunda tabandan beri eksik 20 işlev için C232-001 önerisi hazırlandı.

## 1. Hangi işler geride kaldı?

[Dalga 226 sıralaması](codex232_sira.tsv) C/son oranı %103’ün altında olan
40 satırı küçükten büyüğe sıralar. Bir işlevin üç boyu ayrı satırlardır.
Yüzde 100 ile 103 arasındaki sonuçlar da bu gruba girer.
[İlk tur](codex232_ilk.tsv) 54, [son ölçüm](codex232_lig.tsv) 53 kazanç verdi.
2 KiB JSON dizgisinin C/son oranı ilk turda %103,70, son ölçümde %102,67 oldu.

## 2. İlk 15 satır

| İş | Küçük | Orta | Büyük | Değişiklik |
|---|---:|---:|---:|---|
| Genel küme | 1,23 | 1,88 | 2,02 | Kısa dizide eşitlikleri say. 512 öğeye kadar aynı öneği üç adayla tara. |
| Tablo kurma | 1,10 | 1,09 | 1,11 | Kapasite ikinin kuvvetiyse negatif anahtarda da kova numarasını maskeyle bul. |
| Tablo büyütme | 1,10 | 1,10 | 1,13 | Her iki kurulum da aynı kova hesabını kullanıyor. |
| Tablo zinciri | 1,04 | 0,99 | 0,97 | Kısa zincire özgü döngü elendi. |
| Tekrar | 1,46 | 1,31 | 1,27 | Küçük çıktıda dörtlü birleştir. Orta çıktıda uzun parçaları tek tampona ekle. |
| Liste birleştirme | 1,01 | 1,13 | 1,24 | 4–64 parça için büyüyen metin tamponu kullan. |
| Metin sıralama | 1,07 | 1,38 | 1,19 | İkinci bayt farklıysa kalan uzunlukları hesaplama. |
| JSON tamsayısı | 1,56 | 1,41 | 1,32 | Okunan ön eki kesre aktar. 19 basamakta son rakama kadar üçlü işle. |

Değerler aynı koşudaki taban süresinin son süreye oranıdır. 1,03 altını
kazanç saymadım. Genel kümede yalnız eşitlik gerekli, ilk görülme sırası
korunuyor. Tablo dışarıdan okunabilen üç tam32 alanı ve silme işaretini
koruyor. C’nin açık adresli kümesi ve tek baytlık tablo işaretleriyle
aradaki fark sürüyor. 32 KiB girdide tekrarın büyük kopya döngüsü aynı kaldı.
Bu yoldaki zaman farkını tek başına bir algoritma kazancı saymıyorum.

## 3. Sonraki 15 satır

- Uzun desen aramasında ilk ve son bayt süzgeci örtüşen son vektörü de
  okuyor. Aday yoksa KMP tablosu kurulmuyor. Üç boyda 1,63 / 1,50 / 1,03 kat.
- Eşlem anahtarlarında ilk konum doğrudan sınanıyor. Diğerlerinde eşleşme
  sayısı ile konumların bit düzeyinde birleşimi tek taramada bulunuyor.
  Tek eşleşmede birleşim konumun kendisi. Tekrarlı anahtarda ilk konumu
  eski arama buluyor. Lig, anahtarın bulunmadığı durumu ölçüyor. Başlara yakın başarılı aramalar
  daha uzun sürebilir. Üç boyda 2,26 / 2,86 / 3,07 kat.
- Satır okurken bir bloktaki bütün LF ve NUL konumları soldan sağa
  işleniyor. Küçük dosyada 3664 → 3616 ns, büyükte 47520 → 41024 ns.
  Dosya boyu sorgusu, okuma ve metin kopyası sürüyor.
- JSON dizgisinde 64 baytlık gruplar ve kalan bölümde örtüşen 16 baytlık
  son blok kullanılıyor. 1,37 / 1,36 / 1,31 kat. Kaçışlar ve yüksek
  baytlar genel ayrıştırıcıda. Kesirli okuma 1,10 / 1,14 / 1,07 kat.
- Türkçe i genişletmesini ASCII denetimiyle birleştirme ve kod noktalarında
  kısa blokları genişletme denemeleri elendi. Sözlük karşılaştırmasında
  ilk baytı farklı sözcüklerin tekil ölçümü %3 eşiğini aşmadı.

## 4. Ölçüm yöntemi ve kalanlar

```sh
/home/msyrt/sinirli.sh taskset -c 18 python3 -B tests/kit232/kiyas.py
/home/msyrt/sinirli.sh make -j2 -f Makefile -f tests/drivers/mk/232-kit.mk calistir_kit232
```

ARM64 Linux üzerinde aynı derleyici, aynı girdiler ve değişmeyen Lig 215
C gövdeleri kullanıldı. Taban 6f1a5b87f. Her süreçte C, taban ve son
sırası beş kez döner. Sonuçlar her turda karşılaştırılır. Sütunlar çağrı
başına iş parçacığı CPU süresinin ns cinsinden en küçük değeridir.
İlk tur Lig 215 gibi üç süreç, son ölçüm zamanlayıcı oynaklığını azaltmak
için 15 süreç kullandı. Sayıda 3/10/19 veya 3/9/16, diğerlerinde
64/2048/32768 bayt var. Veri dağılımı ve kısa sıralamalarda tek çağrının
saat çözünürlüğü sonucu etkiler. 39 satırda taban/son en az 1,03.
Buna değişmeyen gövdeler de dahil.

Dalga 226’ya göre eşiği geçen üç yeni satır eşlem 64 ve 32768 ile
dosya 32768. Aynı derleyiciyle tabanın da geçtiği eşlem 32768 hariç
net iki yeni satır var. Eşik altında kalan 37 satırın 10’u tablo ve
küme, 19’u metin, 6’sı JSON, 2’si dosya. En büyük açık 32 KiB kümede.
Kısa boyların en kötü oranı metin.cift için 15,39 → 15,75 ns.
Tablo zincirinde büyük boy 488 → 504 ns. Bu ölçümde C 936 ns sürdü.

## 5. Bağımsız eşlik

Python sözlüğü ve ilk görülen sıra, bayt dizilerinde find/count/join,
JSON ayrıştırma, CRLF ve NUL için bayt işlemleri kullanıldı. Dört
grubun her birinde 256 tur, tohum 232. Taşan tamsayı, kesir, geçersiz
kontrol baytı, yinelenen anahtar, dolu tablo, silme, boş girdi ve
vektör uçları ayrıca sınanıyor. Altı dosyada 144 genel bildirim aynı.

## 6. Kapı ve ek havuz

Kit232, Clang 18 -O3 ile ARM64 nesne dosyasındaki 22 işlevin
gövde boyunu dörde bölerek statik komut sayısını ölçer. Bu değer
çalışan döngülerin tekrar sayısını içermez. Donanım sayacı bu konakta
kapalı. Kapı yeni zaman ölçümü yapmıyor. Son tablodaki kısa girdilerin sürelerini
tabanla karşılaştırıyor. Tam %3 artış kabul edildi, %4 reddedildi.
19 kaynak bozması ayrı geçici kopyalarda derlendi ve her biri ilgili
kâhinde fark verdi.
Her komut tavanının bir fazlası ve eksik sıralama satırı da reddedildi.
Toplam 43 bozma yakalandı.

[Ek turlar](codex232_ek.tsv) oranı en düşük üç satıra ve büyütmeye odaklandı.
İkinci turdaki bayrak ve ayrık yoklama denemeleri gerileme, üçüncü
turdaki dörtlü tarama ve maske önceliği yetersiz kazanç nedeniyle elendi.
[Ayrıntılı kapı sonuçları](../../otomasyon/chatgpt/codex232_ilerleme.md)
ve [envanter önerisi](codex232_yamalar/README.md) ayrı kayıtlarda.
