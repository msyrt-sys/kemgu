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
