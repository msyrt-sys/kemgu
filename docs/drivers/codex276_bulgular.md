# Dalga 276 · Konakta üretilen kod
Dalga 265'in geride kalan 18 işini aynı girdilerle ölçtüm.
Sıcak yolda iki dilde de dinamik ayırma yok.
Özyinelemede başlıklar, iç döngülerde öğe eni seçimi öne çıkıyor.
Kısa, erken dönen aramalarda döngünün geri dönüşü ayrıca ölçülebiliyor.

## 1. On sekiz iş

[Taban](codex276_taban.tsv) 34 işin üç boyunu, [döküm](codex276_dokum.tsv)
önceki ligin gerideki 18 işinin büyük boyunu içeriyor. Aynı programın iki
kurulumu K ve T. Süreler oynasa da her satırda K ve T komut sayıları aynı.
İşleri bu koşumun dalgalanan sürelerine göre yeniden seçmedim.

[Döküm aracı](../../tests/lig276/dokum.py) üç ayrı kopyada erişimdeki sınır
sorusunu, aynı yerdeki en seçimini ve kapıdaki en sorusunu sayıyor.
Bunlar LLVM yardımcılarına dinamik giriş sayıları. Dışarıdaki aralık
soruları ilk sütuna dahil değil. LLVM birden çok soruya tek makine
komutuyla yanıt verebilir. Sağdaki beşer sütun ayrı ARM64 sayaçlarından.
Koşullu dallara algoritmanın kararları da giriyor. Bellek sütunu yükleme
ve saklama komutlarını sayıyor, bayt sayısını vermiyor. Dış yordamların
içi, girdi hazırlama ve sonuç karşılaştırması ölçüm dışında.

## 2. Denetim dışındaki üç neden

1. Özyinelemeli ağaç ve Sudoku'da çağrı sayıları C ile eşit. Bellek
   komutlarındaki fazlalık sırasıyla 6.269.904 ve 1.282.897. Aynı dizi
   üzerinden geri yazma yapılırken çağrılar arasında veri adresi, en
   ve boy yeniden okunuyor. Yığın trafiği de bu toplama dahil.
2. Matris ve uzun çarpımda 507.748 ve 1.049.088 erişimin her biri
   öğe enini yeniden seçiyor. Döngü önündeki en sorusu doğru olsa da
   başka bir koşul hızlı yolu kapatıyor. Çarpımda ayrıca her dış turda
   bir yazma çağrısı var. İşaretli bölüm ve kalanı işaretsize çevirmek
   negatif girdiler için geçerli olmaz.
3. Kısa arama döngülerinde her adım yeni çocuk veya komşu seçiyor.
   Olay kuyruğunda çağrı zaten sıfır. Koşullu dal fazlası 581.988.
   Hepsini döngüye yüklemek mümkün değil. Geri kenarı daha seyrek
   çalıştırma deneyini sınırları değiştirmeden ayrı ölçtüm.

Bu sıralama dinamik iş yükü ve birden fazla işte sınanabilir etkiyi
gözetiyor. Birim maliyetleri ayrı ayrı ölçülmüş süre payları değil.
Örneğin Adler'de belirgin fark işaretli kalan. FFT'de öğe eni seçimi
yok, kelebekte ardışık indisler ve 1.622.016 denetimli erişim var.
