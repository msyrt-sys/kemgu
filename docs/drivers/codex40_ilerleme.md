# Dalga 40 ilerleme

## 1. Ölçüm tabanı

- Ölçümlü yerel make ile bölünmüş takımın işçileri kaynak bilgilerini ve
  beş saniye aralıklı CPU örneklerini saklıyor. Rapor, her makinenin ölçülen
  önkoşul zincirini kendi günlüklerinden hesaplıyor.
- Kapılar: koşucu birim ve taşıma testlerinde 24 geçti, ShellCheck aracı
  bulunmadığı için 1 test atlandı. Sınıf denetimi 252 kapı buldu. İki
  işbirlikçi tarif, ölçüm sarmalayıcısı üzerinden aynı make iş sunucusuna bağlandı.
- Mutasyon: CPU boşta hesabından I/O bekleme sayacı çıkarıldığında test,
  beklenen %50 yerine %75 doluluk gördü ve kırmızıya düştü.
- Taban koşumları 11 Aralık 2026 saat 20:44'te başladı. Ham veriler çalışma
  ağacındaki `build/codex40-taban/` altında. İlk yerel koşum 31 dk 41 sn,
  rc=2, 242 tarifli kapı (240 yeşil, 2 kırmızı) ve 10 şemsiye. İki
  kırmızı kapı için üçer bağımsız tekrar ayrıldı. İlk bölünmüş koşumda
  x86 işçisi 12 CPU ve 23.037 MiB görmesine rağmen `-j1` seçti.

## 2. Çalışma anında bellek kabulü

- İşçi sayısı CPU kotasından seçiliyor. Ölçümlü yerel ve bölünmüş takım
  tarifleri QEMU başlatmadan önce kendi konak havuzlarından
  `bellek.tsv` payını alıyor. Canlı paylar kilit altında toplanıyor.
  Süreç ve payı devralan alt süreçler kapanınca işletim sistemi kilidi bırakıyor.
- Kapılar: süreçler arası kapasite, paralellik ve süreç ölümü testleri
  geçti. İki işlik gerçek make sarmalayıcısı sahte konuklar için tek
  paya sırayla erişti. Bellek tablosu denetimi karma ARM/x86 kapısı dahil
  147 kayıt buldu.
- Mutasyon: etkin payların toplamını kabulden çıkarınca 12 MiB havuzda
  8 + 6 MiB eşzamanlı kabul edildi ve kapasite testi kırmızıya düştü.
