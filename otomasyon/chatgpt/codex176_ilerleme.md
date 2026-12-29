# Dalga 176 · H6

Taban `be86745f8`. Başlangıç 29 Aralık 18.26 TSİ. Paralel koşum eki gereği tam, geniş ve dayanıklılık takımları yok. Seçicinin tam takıma düştüğü durumlarda yalnız bölüm kapıları çalışır. Üretilen haritalar kapanışta yenilenir.

## 1. Terminal · 18.41

- Olay listesindeki borular, 4 × 4096 bayt okuma bütçesi, kısa yazı ve sarma. Web 512 baytlık parça kullanıyor. x86 borusu yazıyı bölmüyor. İlk 4096 baytın kanıtlı boşluğu bitince hazır bitinin garanti ettiği tek baytla devam ediliyor.
- QEMU x86 TCG ilk deneyde 1 MiB için toplam okuma 2051 → 260. ARM KVM ve TCG'de düzenleme bölgesini tekrar kullanan deneme klasör istemini bozdu. Taban ve yalnız bu değişikliği geri alan ELF geçti. Bölge denemesi çıkarıldı.
- `calistir_hiz176` geçti. 512 bayt okuma, tek bayt yazma, sekiz okuma ve sıfır bekleme sabotajları sırayla 16, 11, 15 ve 14 ile kırmızı.
- `make -j1 test_secili TABAN=be86745f8` son koşumu 159 sn. ARM64 masaüstü beş kol, köprü 322 test ve kayıt yeşil. Üretilen iki harita bayat olduğu için seçici durdu. `calistir_sabotaj158` ayrıca geçti.

## 2. Çizim · 18.55

- Satır önbelleği, başvuru ile gövde, toplu şerit ve glif tablosu. Görev çubuğu hasar tamponunu yalnız çizim çağrısı boyunca ödünç alıyor. Düğmesiz harekette VT izlemesi yoksa ikinci pencere araması kalktı.
- Seçici 223 ekran bağımlılığı ve bekleyen harita güncellemesi nedeniyle tam takım döndürdü. Paralel koşum eki uyarınca çalıştırılmadı. ARM masa103, masa135 ve masa139 geçti. Masa141'in son x86 komutu dışarıdan sonlandırıldı (143). Aynı ekran141 komutu yeniden çalıştırıldığında dört çözünürlükte iki ölçek de geçti.
- Yüzeyin eski gövdesi sayaçta 21 ile kırmızı. Eski masaüstü 104 kopya, 208 glif araması, 24 satır ve 6 hücre çağrısıyla yeni sınırları aşıyor. Düğmesiz harekette eski kod 5 arama yaptı ve denetim düştü.
- Son görüntüdeki tek satır farkı EOF zamanlamasıydı. İstemi bekleyen deneyde 1 MiB sonunda da tam eşleşme var. Taban okuma sayısı EOF dahil 2052. Kayıt geçti. Sabotaj envanterinin yenilenmesi son üretilen dosya commit'ine bırakıldı.

## 3. TCP ve HTTP · 19.02

- 256 örnekte iki parçalı halka, iki uçta kısa Nagle yazısı ve 64 HTTP yanıtı eski ve yeni uygulamada doğrulandı. Kalan hesabı 4381 → 4, kısa ikinci yazı 25 → 0 ms, 1024 baytlık satırın metin maliyeti 524800 → 1024 bayt.
- ARM64 soket başına 2 × 64 KiB, doğrudan 16 KiB alım ve en çok sekiz kesit. Boş VirtIO alımında sayaç okuma 101 → 0 (100 MHz, okuma başına bir çevrim modeli). Geri alma deneyleri 36, 32, 46, 77, 71, 75, 81 kodlarıyla kırmızı.
- ARM64 1 MiB TCP ve 1048459 bayt HTTP, 152 HTTP bağlantısı, yalıtım, fd ve Ctrl+C kolları geçti. x86 temel ve sıfır pencere, kayıp (iki yönde 4 MiB, konuk ve tel 131 tekrar), seçenek ve 64 MiB aktarımları geçti. Seçici yine tam takım istediği için çalıştırılmadı.

## 4. Sınırlar, tablet ve ek havuz · 19.03

- Tek X, Y, düğme ve SYN grubunda dört yerine bir bildirim. İki parça, 16 bit sarma, geçersiz kimlikten önceki iadeler ve kesme onayıyla yarışan olay doğrulandı. Önceki gövde kod 65 ile kırmızı. ARM64 RAMFB, tablet, odak, çift tıklama, sürükleme ve yeniden açılış geçti.
- Ek sınır tablosu boş, tek bayt, tam ve bir fazla yazı, sıfır pencere yoklaması ve yeniden ilan, 12/13/2048/2049 bayt VirtIO, 1024/1025 bayt HTTP, bozuk CRLF ve taşan gövdeyi kapsıyor. HTTP satır tavanını artırınca kod 44. SACK açık ve kapalı 64 MiB eşleşti.
- Yedi sayaç deneyi hem build/kemgu hem build/codegen ile derlendi ve çalıştı. Altı mevcut sürücü testi geçti. Derleyicide doğrulanmış C176 kusuru yok.
