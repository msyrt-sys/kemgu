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
  ağacındaki `build/codex40-taban/` altında. Yerel ve bölünmüş ölçümler sürüyor.
