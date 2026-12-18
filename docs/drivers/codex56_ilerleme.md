# Dalga 56 ilerleme kaydı

18 Aralık 2026 · Spark · yerel QEMU · başlangıç 08.47 TSİ.
Günlükler `build/d56/` altında. Görev metninde 1–16 ve üç ek iş var.

## 1. İlk kabul ölçümü

08.52 · [Tablo](dalga56_kapsam.md). Dalga 55 IR tabanı iki araçta
13 çalışma ve 3 ret geçti. 384 kaynakta 32 ön uç tanısı ve 3 büyük IR
ayrıldı. 349 IR'ın her biri iki ayrı QEMU konuğunda işlendi. İki tablo
aynı, 49 kabul. İlk denemede /ram üzerindeki beşinci çıktı tanısız
çıkış 1 verdi. Kapı sonucu reddetti. Ayrı FAT imajında /ev kullanınca
her ret tanısıyla ölçüldü (1b.log). Self-host satırını silme mutasyonu
raporu AssertionError ile durdurdu (m1.out).

## 2. Metin ve kullanıcı çalışma zamanı

08.55 · Köprü 236 test, qtest ve kapı kapsamı geçti. KEMGU çalışma
zamanının gerekli işlevleri ir.elf içine bağlanıyor. Adres ve imzalar
aynı derlemeden alınır. Dalga 55'in uzunluk reddi artık olumlu
korpusta, olumsuz eşinde desteklenmeyen metin_kirp var. C ve self-host
ile dalga55-ir, dalga55-korpus ve dalga56-korpus geçti (2.log).
Yeni 7 program ve 1 ret var. Satır sonunu boşluğa değiştirmek iki
FAT çıktısında da metin.kem karşılaştırmasını bozdu (m2.log).
Önbelleğe birleşik kaynak ile çalışma zamanı baytları girer.

## 3. Diziler ve panikler

08.59 · KdlDizi düzeni ve denetimli tam, tam64 ve ptr işlevleri
mevcut KEMGU çalışma zamanından geliyor. Sahip bölge ve gizli rho
çağrılarda taşınıyor. C ve self-host ile dalga56-korpus 15 program ve
1 ret, dalga55-ir 13 çalışma ve 3 ret, dalga56-sinir 24 panik geçti
(3final.log). Beş tür × iki uç × okuma/yazma, sıfırla bölüm ve kalan,
negatif ve genişlik kadar kaydırma ölçüldü. Konak SIGABRT sonucu
128 + 6 olarak karşılaştırıldı. İndisi bir fazla yazmak her iki
konukta -1 yerine 0 verdi ve tanı denetimi durdu (m3.log).

## 4. Yapılar

09.04 · Adlandırılmış yapılar, hizalı alanlar, kopya, parametre ve
çağıranın çerçevesine dönüş eklendi. İlk seçimdeki genel Kutu tanımları
float içerdiğinden reddedildi (4.log). Desteklenen iç içe yapıları ve
ayrı bir float alan reddini ölçtüm. İkinci alan yerine ilkini okumak
cg7b_alan_sira sonucunu iki konukta 42 yerine 80 yaptı (m4.log).
Dalga 54 ELF, Dalga 55 IR ve iki derleyicide 31 program, 2 ret,
28 panik geçti (4.log ve 4c.log). Yapı dizisi için dört sınır ihlali
ve geçerli al/yaz aynı değişiklikte.

## 5. Bölge ömrü

09.07 · Dizi adımında bağlanan bölge kurma ve iade işlevlerine doğrudan
ayırma, yerel ve küresel tanıtıcı ayrımı eklendi. Dalga 55 IR ve
korpus, Dalga 56 korpus ve bölge geçti. dalga56-bolge iki ayrı konukta
küresel bölgenin kapatılmasını reddetti. Tur başına iki ayrı 24 KiB
tahsis, toplam 192 MiB. İlk ve 4.096. turda heap tepe değeri
131.232 bayt (5.log). Her ölçümde 16 bayt tahsisi geri vermemek
iki araçta da 262.400 bayta çıkardı, kapı reddetti (m5.log).

## Ara tam takım 5

Spark 537dba2e · 09.07–09.29 · `make -k -j10 --output-sync=target test_tumu_olcum`
yerel, çıkış 0, 265 kapı, 22 dk 28 sn. Geçici dizin 0 → 0.
18 ATLANDI satırının 12'si artımlı yapım sayacı, biri Lean açıklaması,
beşi ≤1 GiB RAM için üst bellek deneyi. Dalga 55 korpusu iki araçta
da geçti. Kayıtlar takım sıra numarasıyla `build/d56/takim-5.{log,txt,tsv}`.

## 6. Seçimlik ve sonuç

09.33 · Adsız yapı türleri, dar etiket karşılaştırmaları, sıfır
başlatma ve null dönüşü. İlk koşuda cg_c008_sonuc_donus için FAT
tanısı zeroinitializer gösterdi. Ekledikten sonra iki konukta 35
program ve 3 ret geçti (6b.log). Dar etiket eşitliğini ters çevirmek
cg_secimlik sonucunu 42 yerine 0 yaptı (m6.log).

## 7. Korpus ve olumsuz örnekler

09.38 · Yeni 31 ayrı kaynak ilk tabloda reddedilmişti. Dört özel
örnekle toplam 35. Dalga 55'in 12 programı da korunuyor. Olumlu
ve olumsuz IR, çıkış ve stdout ile retlerde tanı ve eksik ELF denetimi
eklendi. İki derleyicide dalga55-korpus, dalga56-korpus, dalga55-ir
(8 ret) ve birleşik calistir_bm_x86_boru geçti. Çocuk koduna bir
eklemek iki konukta 42 yerine 43 verdi (7, 7ir, 7boru ve m7 günlükleri).

## 8. ARM64

09.54 · Model B, virt/KVM. Dalga 53 LLVM ve Dalga 56 ARM kapısı iki
derleyicide geçti. Her tur 48 olumlu, 5 ret, 28 panik. Ön uç IR'ı konakla
aynı. QMP ile alınan AArch64 ELF yeni bir konukta çalıştı. Çıkış ve
çıktı clang -O0 ile aynı. 8kemgu.log, 8codegen.log. MiniFS tek sektör
sınırını aşan kaynak ve IR salt okunur girdi bölümünde. Büyük sonuç
örneği ilk pencerede T012 verdi. Test çekirdeğinde yalnız ön uç için
boş son alanın çalıştırılamaz 2 MiB sayfaları kullanıldı. Üretim
tavanları değişmedi. AAPCS64 yığın taşması örneği x86-64'te de geçti
(8y.log). 8x.log önceki iki korpus, IR, sınır ve bölgeyi kapsar.
ARM toplamasını çıkarmaya dönüştürmek Fibonacci'yi 55 yerine 255
yaptı (m8.log).

## 9. Hedef seçimi

09.57 · target triple, komut biçimini ve ELF başlığını belirliyor.
Yerel çalışma paketiyle uyuşmazlık ve geçersiz başlık ayrı tanılar.
İki araçta x86-64 13 çalışma ve 12 ret, ARM64 dört çalışma ve dört
hedef reddi. Yabancı, bilinmeyen, eksik ve sonuna ek yapılmış hedefler
çıktı bırakmadı (9x, 9kemgu, 9codegen). Uyuşmazlık denetimi çıkarılınca
her iki x86-64 konuğunda beklenen hedef tanısı yerine genel IR hatası
geldi, test reddetti (m9).

## 10. Son kabul ölçümü

10.05 · [Önce ve sonra](dalga56_kapsam.md). İki derleyici aynı
384 satırı verdi. 49 → 192 kabul, 143 yeni, kayıp yok. İlk denemede
iki araç da uzun FAT dizininde 12'li komutun 15 sn sınırına takıldı.
Her 72 programda yeni imaj, komutta sekiz işlemle aynı süre sınırı
korundu (10ilk, 10). İlk ve son günlükler birlikte işlendi. Bir
araçta Fibonacci kararını bozmak eşitlik denetimine, ikisinde birden
bozmak gerileme denetimine takıldı (m10.py).

## Ara tam takım 10

10.05–10.27 · İlk yerel koşum 22 dk 41 sn, çıkış 2. Tek kırmızı
calistir_kapi_yuzey. Yeni ARM64 çalışma zamanı dosyasıyla harita
eskidi. `python3 -B tools/kapi/yuzey_haritasi.py --yaz` ve
`make calistir_kapi_yuzey` geçti. 1974 izlenen .kem dosyası. Her
iki ARM konuğunda 81 vaka ve dört hedef reddi geçti. Süre uyarıları
ARM ağ ve x86 boru kapılarında, bütçeler değiştirilmedi (takim-10).

10.28–10.49 · Harita düzeltmesiyle Spark'ta `make -k -j10 --output-sync=target test_tumu_olcum`
yeniden koşuldu. Yerel çıkış 0, 264 kapı, 21 dk 43 sn, geçici dizin
0 → 0, 18 ATLANDI satırı. Harita geçti. ARM ağ 332,877 sn ve x86 boru
250,250 sn süre uyarısı verdi (takim-10b).

## 11. F5 örnekleri

10.57 · İki araçta sekiz örnek kuruldu, kurulum ikinci kez çalıştırıldı.
FAT içeriği ve PSF glifleriyle QMP'den çıktı ve çıkış 0 kontrol edildi
(11f, 11g). [Ülke](dalga56_ekranlar/11_ulke.png),
[yazı](dalga56_ekranlar/11_yazi.png) ve [zaman](dalga56_ekranlar/11_zaman.png).
Dalga 52 token kapısında eksik yol reddi ve aynı adlı kullanıcı dosyasının
korunması geçti (11token). 15 → 16 mutasyonunda ekranda 46 dk vardı,
45 dk hücre denetimi reddetti (m11). Kılavuz, dizin ve yardım kontrolleri
geçti. İlk denemelerdeki tırnak sorunu [bulgularda](codex56_bulgular.md).

## 12. Performans

11.03 · [Ölçüm](dalga56_olcum.md). Üç tur Dalga 55 ve 56 korpusu,
her turda C ve self-host. Ortak 12 programda medyan boy 4.421,5
bayttan 11.855 / 11.491 bayta, derleme 180 / 180 ms'den 200 / 190
ms'ye çıktı. Çalışma 20 / 20 ms kaldı. 36 yeni programda derleme
240 / 250 ms. Her programda konak clang -O0 ile 11 çalıştırma.
Tek turda yığın örneği boyunu bozmak, Fibonacci satırını ya da son
başarı kaydını silmek ayrı ayrı reddedildi (p1–p3, m12.py).

## 13. Devreden bulgular

11.06 · İki derleyicide dalga51-acpi ve dalga54-olcum yeşil.
Altı ACPI açılışı ve on karşılaştırma çifti. MWAIT doğrulanamadı.
Eksik tur, %1,01 ve sıfır pay mutasyonlarının altısı da reddedildi
(13.log, m13.py). [Sayısal sonuçlar](codex56_bulgular.md).

## 14. Yük taraması

11.07–11.21 · Spark, seçili kapı başına bir tur, ikişer TCG yük
konuğu. `yuk-taramasi` ile düzenleyici (7–8, 20 QEMU, %100),
ARM ağ ve IR (9–10, 516 QEMU, %99,3) geçti. Boruda her iki derleyici
son dört örneğin birleşik 15 sn komut sınırına takıldı. Dalga 56
grubu ikiye inince boru da geçti (5–6, 20 QEMU, %100). Süre
sınırı değişmedi. Üç geçerli kayıtta da QEMU izini kaldırma ve %60
doluluk mutasyonları reddedildi (14-5b, 14-7, 14-9, m14.py).

Aynı `dalga48_yuk.yuk_konuklari` ve `kapi_kos` ile ek kapılar iki
derleyicide de yeşil. CPU 11–12 IR ve bölge, 13–14 sınır, 15–16
F5, 17–18 örnekler. 17–18 ilk açılışta yük eşiği sağlanmadan
durduruldu, tekrar geçerli. Tüm ek ölçümlerde doluluk ≥%99,9
(14-11, 14-13, 14-15, 14-17b).

## 15. Öz barındırmaya kalan mesafe

11.23 · [Ölçüm ve sınırlar](dalga56_oz_barindirma.md).
Tek parça T002. Tam birimde C ve self-host 262 işlev, sırasıyla
480.721 ve 492.413 bayt IR. İki araçta IR kapısı 13 çalışma ve
12 ret geçti (15.log). Sayıcının sahte dizgi içindeki komut adını
saymadığı, and → or ve main → alt değişimlerini gördüğü doğrulandı
(m15.py).

## Ara tam takım 15

11.23–11.47 · Spark, 41a990ce, `make -k -j10 --output-sync=target test_tumu_olcum`.
Yerel çıkış 0, 264 kapı, 23 dk 41 sn, geçici dizin 0 → 0.
18 ATLANDI satırı. ARM ağ 335,500 sn, x86 boru 258,168 sn
ile bütçe uyarıları sürdü (takim-15).

## Ek 1. Tek kullanımlı yazmaç

11.53 · [Ölçüm](dalga56_yazmac.md). RAX ile toplama zincirinde medyan
süre C'de %36,07, self-host'ta %34,43 azaldı. IR 14 çalışma ve 12
ret, 48 program, bölge ve 28 panik iki araçta geçti. Görünüm sayacı
üç yerine ikide doyurulduğunda çift kullanımlı örnek iki konukta da
42 yerine 21 döndürdü (me1). 384 satırın tamamı yeniden tarandı,
10. bölüm tablosuyla bayt bayt aynı (e1red, e1test, e1speed, e1son).

## Ek 2. F5 ile ilk tanıya atlama

11.55 · F5 artık ilk kaynak hatasına kendiliğinden gider. Türkçe
ü karakterinin yer aldığı yorumdan sonra T020 2:14 için imleç
[QMP ekranında](dalga56_ekranlar/17_tani.png) tıklamadan doğrulandı.
F7 tıklaması, temiz dosya, kaydedilmemiş dosya, desteklenmeyen IR,
çıktı ve kalıcı simge iki araçta geçti. Önceki masaüstü kaynağını
kullanmak F5 imleç sınamasını kırdı (e2*, me2). Kılavuz, dizin ve
yerleşik yardım doğrulandı.

## Ek 3. Gerçek konukta öz derleme denemesi

11.58 · [Öz derleme](dalga56_oz_barindirma.md). İki araçta tek
parça T002, bağımlılığı kurulan tam kaynakta ön uç tahsis paniği,
konakta üretilen IR'da açık 64 KiB reddi. Alt işlev gerçek konukta
42 döndü. Tam sınırdaki geçerli girdi bayt bayt aynı ELF'i verdi.
Üst sınırı bir bayt daraltma mutasyonu ikisinde de reddedildi
(e3a, e3b, e3c, me3). Dalga 43 envanterindeki görev listesine
dc0fedd4 eklendi ve lint geçti. Görev dosyası değişmedi.

## 16. Son doğrulama

18 Aralık 2026 · Spark · `make -k -j10 --output-sync=target test_tumu_olcum`.
İki koşum da aynı 0441b4c6 üzerinde. Arada kod değişmedi. Her
başlatmadan önce geçici dizinler temizlendi.

| Günlük | TSİ | Duvar saati | Kapı | Çıkış | Geçici dizin |
|---|---|---|---:|---:|---|
| takim-16a | 11.58–12.20 | 22 dk 04 sn | 264 | 0 | 0 → 0 |
| takim-16b | 12.20–12.42 | 21 dk 47 sn | 264 | 0 | 0 → 0 |

Beş yeşil ölçüm için sıra, yerellik, çıkış, kapı dökümü ve korpus
sonuçları kontrol edildi. Her günlükten self-host Dalga 55 başarı
kaydı silinince denetim reddetti (son.py). Son iki günlükte C ve
self-host için x86-64 üzerinde 12 + 36 olumlu, 2 + 5 ret, ARM64
üzerinde 81 vaka ve dört hedef reddi var. [Uyarılar ve açık
konular](codex56_bulgular.md). Lint ve kapsam denetimleri yeşil.
Görev gereği SSH kimliği üreten eski hedefleri de kapsayan toplu
`test-drivers` yerine bu dalganın seçili kapıları kullanıldı.

## Dalga 57 devam kaydı

Bu dosyadaki ölçümler Dalga 56'ya aittir. Dalga 57'nin bölüm, kapı,
mutasyon ve ek havuz notları [yeni ilerleme kaydında](codex57_ilerleme.md).
Zorunlu ara takımlar aynı kayıtta 5, 10 ve 15 başlıkları altında.
