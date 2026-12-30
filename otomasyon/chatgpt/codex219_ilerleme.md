# Dalga 219 ilerleme notu

30 Aralık 2026, TRT. Başlangıç 08.55. Dal codex/dalga219, görev commit'i
b61bb9e94, üstü e19e1e199. Derleyici build/kemgu, ARM64 Linux, Clang 18.
Mevcut konak dosyasını korumak için make çağrılarında -o selfhost/konak.kem.
Üretilen programların üst süreci /home/msyrt/sinirli.sh ile sınırlandı.
Son paralel çalışma eki uygulanıyor. Tam, geniş ve dayanıklılık takımları yok.

## 1. Çarpım

08.58 · 256 döngü biçimi × 10 yol × 10 tip × 2 uç. Python kümesiyle
51.200 farklı gövde sayıldı. İlk kesirli32 denemesinde kesirli64 sabitini
daraltma E004 verdi. Tam temsil edilebilir tamsayıdan dönüşümle düzeldi.
Aynı satırların sırasını değiştirmeden ilk 640 örnekte IR üretildi.

## 2. Eşlik

08.59 · İlk 512 örnekte dört kip ve Python beklentisi geçti. Sonra 256'lık
demetlerle bütün çarpım başlatıldı. Ortak arayüz Lig680'deki gibi dışa
işlev, çıktı dönüş değeriyle dokuz gözenin tamamını içeriyor. Üç panik
alt süreci için çıkış, stdout ve stderr baytları ayrı karşılaştırıldı.

## 3. Kural sayımı

09.01 · İlk 18 hedefli örnekte uyum izi ikide iki, canlı isabet sıfır.
Koşulda iki başlangıçtan daha ileride olanı sınırlayınca iki isabet.
Şerit, maske ağacı, kapalı tur, kalan, koşullu yazma, ilerleme, kısa
kopya, ortak önek ve koşullu adım canlı sayaçta görüldü.

## 4. Küçültme

09.02 · Yalnız açık IR'da toplama çıkarma oldu. Üç satır ikiye indi,
123 ve 99 düştü, kalan n + 1 kapalıda 10, bozuk açıkta 8 verdi.
Derlenmeyen ve zaman aşan adaylar kabul edilmedi.

## 5. Hedefler

09.03 · İlk 18 tanığın aynı işaretli IR'ı iki ELF hedefinde sınandı.
KEMGU'nun ayrı x86_64 üretiminde maske ve tur kaldı. Bütün çarpımın
kaydedilmiş açık ve kapalı IR'ı üstünden ayrıca ölçüm başlatıldı.

İlk beş bölümde seçici ön denetimi (python3 -B tools/kapi/kapi_secici.py
--taban b61bb9e94) eşlenmeyen yeni yollar için test_tumu seçti. Son ek
gereği bu seçim çalıştırılmadı. Harita, tükettiği dosyalar izlendikten
sonra denetlenecek.

## 6. Kısa kapı ve uzun ölçüm

09.06 · Ana çarpımın 200/200 demeti 416,95 saniyede dört kipte geçti.
Ayrı sayaç ve hedef ölçümü ilk 48.128 programdan sonra henüz üretilmemiş
IR'a ulaştı. İkinci koşu 48.128 numaradan kalan 3072 programı bitirdi.
İki parçada da açık IR, canlı ve ayrı hedefte yalnız tur isabeti görüldü
(4813 + 307 = 5120). Deneyler parçalı yürütüldü. Tek çağrıda yeniden
üretim kapi.py --uzun ile mümkün. Uzun hedef yalnız dalga41-uzun altında.

09.07 · İlk kısa kapı 17,94 sn. 09.09'da aynı IR'dan iki ELF nesnesinin
adres düzeltme kayıtları da 51.200 + 49 + 30 + 30 girdide eşleşti.
09.10'da bu denetimle kısa kapı 31,59 sn, 165 program × 4, 3 gerçek
panik, 9 canlı kural. İkinci panik satırını değiştiren bozma kırmızı.
Bozmalar açık derlemedeki işlevlerin gerçek komutlarına uygulandı.
Şerit 55→6, maske 30892→36748, tur 54→72, kalan 347→16036,
koşullu yazma 2→9, ilerleme 14→47, kopya 4→2, ortak önek 2→1,
koşullu adım 8→−4. İlk kopya bozmasını aynı konuma ikinci yazma örttü.
İki yazmayı birlikte bozunca yakalandı. Dokuz iz ayrı ayrı kaldırıldığında
eksik isabet denetimi de her seferinde kırmızı oldu.

## Ek havuz

09.06 · 51.249 programın ardından şerit, koşullu yazma ve koşullu adım
ikişer isabetle en gerideydi. 20–29 tohumlarında onar yeni isabet.
Ardından maske, kısa kopya ve kalan için 30–39 tohumlarıyla onar isabet.
Toplam 51.309 program ve 205.236 kip sonucu. Derleyicide yeni fark yok.
Kural başına tablo [bulgularda](../../docs/drivers/codex219_bulgular.md).

## İlgili kapılar

09.08 · calistir_lig211 (12,13 sn, 100.000 eşlik, 16 panik),
calistir_lig680 (16 işlev, 18 değer, 8 × 2 rastgele demet, 0 derlenmeyen)
ve calistir_uretken geçti. Üretkenin olumlu/olumsuz sayıları 300/3000,
karma 120/1200. Önceden kayıtlı G258 açık kaldı.

09.12 · calistir_chatgpt_kopru kart + 323 test geçti. İlk toplu komutun
tek hatası calistir_sabotaj158 içindeki bayat envanterdi. Araçla iki yeni
aday ve Lig680'in iki eski satır numarası yenilendi. Yeni iki adaydan
biri program üretecinin değiştirme yolu seçimi, diğeri geçici IR'daki
küçültme bozması. Araç bunları statik olarak çözemedi. Yeniden koşum
965 kayıt, 238 çözülemeyen, 0 hata. Geniş takım koşum kaydı yok uyarısı
var. Yerleşim ve kayıt yaşı ölçülmedi. Paralel çalışma eki gereği geniş
takım çalıştırılmadı.

09.13 · Yüzey haritası aracı kısa ve uzun kapı sayılarını birer artırdı.
calistir_uretilenler 65 güncel, lint geçti. calistir_kapi_kayit 1068
canlı satır, 1025 farklı kapı, 94 gerekçeli istisna. calistir_kapi178
10 test ve dört bozma, calistir_kapi_kapsam 631/631, calistir_belge_baglari
150 belge ve calistir_tarif_tasinabilir 187 dosya geçti. Ek olarak
calistir_kapi_secici ve calistir_senaryo167 geçti. Koşum günlüklerinde
ATLANDI satırı yok. Harita sonrası seçici ayrıca genel konak şemsiyesini
ve QEMU belge kapısını seçti. Son paralel koşum ekinin sınırlı listesi
uygulandı, make test_secili topluca çağrılmadı.

Toplam yaklaşık 18 dakika. Derleyici, görev commit'i ve diğer ağaçlar
değiştirilmedi. Son iki türev yalnız kendi araçlarıyla yenilendi.
G6, AMT, dış ağ, gerçek disk ve QEMU kullanılmadı. Push, PR ve birleştirme yok.
