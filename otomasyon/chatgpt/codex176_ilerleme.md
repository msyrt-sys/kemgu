# Dalga 176 · H6

Taban `be86745f8`. Başlangıç 29 Aralık 18.26 TSİ. Paralel koşum eki gereği tam, geniş ve dayanıklılık takımları yok. Seçicinin tam takıma düştüğü durumlarda yalnız bölüm kapıları çalışır. Üretilen haritalar kapanışta yenilenir.

## 1. Terminal · 18.41

- Olay listesindeki borular, 4 × 4096 bayt okuma bütçesi, kısa yazı ve sarma. Web 512 baytlık parça kullanıyor. x86 borusu yazıyı bölmüyor. İlk 4096 baytın kanıtlı boşluğu bitince hazır bitinin garanti ettiği tek baytla devam ediliyor.
- QEMU x86 TCG ilk deneyde 1 MiB için toplam okuma 2051 → 260. ARM KVM ve TCG'de düzenleme bölgesini tekrar kullanan deneme klasör istemini bozdu. Taban ve yalnız bu değişikliği geri alan ELF geçti. Bölge denemesi çıkarıldı.
- `calistir_hiz176` geçti. 512 bayt okuma, tek bayt yazma, sekiz okuma ve sıfır bekleme sabotajları sırayla 16, 11, 15 ve 14 ile kırmızı.
- `make -j1 test_secili TABAN=be86745f8` son koşumu 159 sn. ARM64 masaüstü beş kol, köprü 322 test ve kayıt yeşil. Üretilen iki harita bayat olduğu için seçici durdu. `calistir_sabotaj158` ayrıca geçti.
