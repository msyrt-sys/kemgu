# Dalga 275 · Yerel ilerleme

31 Aralık 2026, İstanbul. Dal codex/dalga275, ortak taban fcaaea2be,
görev eacea3122. Paralel koşum ekindeki kısa kapılar kullanılıyor.
Elde başlatılan deneyler /home/msyrt/sinirli.sh altında.

1. 01.21–01.24 · python3 -IB tests/lsp275/kapi.py geçti. İlk koşum
   DT-SOZ-003#2 için bağlantı sayısında durdu. Kurulu VSIX ile 264 ilk
   ileti ve yer, 17 bildirim, 12 yardım geçti. Bağlantıyı kaldırma,
   bayt sütunu, yardımı kesme ve sıfır konum ayrı ayrı kırmızı.

2. 01.24–01.26 · Aynı komutta sekiz yazım, iki bildirim düzeltmesi
   uygulandı ve tanılar temizlendi. Beş olumsuz örnek geçti. İlk sürüm
   bozması sessizdi, testte metin de değiştiğinden ayrı bir koruma
   çalışıyordu. Yalnız sürümü ilerletince yedi yeni bozma kırmızı.
   fcaaea2be ile seçici önizlemesi calistir_surucu_konak üzerinden
   43 ayrı mk dosyasının deneylerini de çekiyor. Paralel ek gereği
   bölüm kapılarıyla sınırlı kalındı.
