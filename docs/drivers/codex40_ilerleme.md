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
- İki kırmızı kapı Spark'ta ayrı ayrı 3/3 geçti. Tek kapı
  medyanları `calistir_arm_smp` için 32,85 sn ve
  `calistir_bm_x86_acilis_suresi` için 37,44 sn.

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

## 3. Yerleşim ve iş sayısı

- Yerleşim ortak kapı önkoşullarını tek konakta tutuyor. Belleğe sığan
  grupları, geçmiş grup süresini ve her makinenin make iş sayısını
  kullanarak en uzun gruptan başlayıp yerleştiriyor.
- Gerçek koşucu denetiminde 12 CPU ve 8.333 MiB konuk havuzu ölçüldü.
  Geçmiş yerel sürelerle Spark'a 182, koşucuya 70 kapı atandı.
  Geniş PC matrisi ve karma ARM/x86 kapısı Spark'ta kaldı.
- Kapılar: 29 koşucu testi geçti, ShellCheck aracı gereken 1 test atlandı.
  Yerleşim denetimi gerçek 252 kapıyı çakışmasız kapsadı.
- Mutasyon: uzak konak bellek süzgeci çıkarıldığında 12.288 MiB'lik
  kapı 8.701 MiB havuza atandı ve yerleşim testi kırmızıya düştü.
- Spark'ta 24 temsilî kapı ile `-j10`, `-j14` ve `-j18` üç döner sırada
  ölçülüyor. ARM SMP, ARM zaman oranı ve x86 açılış süresi kâhinleri
  matrise dahil. Kayıtlar `build/codex40-is-matrisi/` altında.
- İlk sırada üç örnek de geçti. Duvar süreleri sırasıyla 52,19, 96,91 ve
  989,03 sn. Son örnekte Spark'ta başka bir tam takım başladı ve ARM SMP
  sessiz yeniden ölçüm bekledi.

### Ara tam takım 3

`cb1f9b6b` kaynaklı ayrı test ağacında iki zorunlu koşum sırada.
Yerel koşum iş sayısı matrisi bitince, bölünmüş koşum ayrıca ilk
tabanın x86 koşucusu boşalınca başlatılacak. Komutlar ve sonuçlar
`build/codex40-ara3/` altında tutuluyor.
