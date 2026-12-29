# Dalga 188 ilerlemesi

29 Aralık 2026, 21.48 TSİ · codex/dalga188 · görev 9ebc4cc98, paket117 54c98b2f8.
Paralel koşum eki uyarınca tam, geniş ve dayanıklılık takımları entegrasyona bırakıldı. Seçiciyi çalıştırmadan önce hedef listesini inceliyorum.

## 1. Ölçüm

- Depo kökünden gerçek kaynaklar ve hedef nesneleriyle clang 18.1.3. Alt dizinden çağrı T040 verdi, o örnek dışarıda. İlk ölçümde masaüstü ve kabuk için clang 22,58 ve 38,19 sn. Derleyici ön yüzü 0,77 sn, tam LTO öncesi 48,08 sn.
- 100 satır sayıldı, programın çıkışı Python toplamıyla doğrulandı. Bozuk JSON reddedildi. Seçici eşlenmeyen yeni araç için tam takım istedi, koşulmadı. Çok çekirdek ve ayrıntılı tablo bölüm 2 ile tamamlanacak.

## 2. Bölme ve satır içi alma

- LLVM 18 ile sekiz işlev kümesi ve sıralı bağlama. İlk parçalı çekirdekte tanımsız calloc, çağrıya nobuiltin eklemek yetmedi. İşlev düzeyinde no-builtin-malloc ve no-builtin-calloc ile bağlama ve gerçek QEMU açılışı geçti. Tek ve beş parçalı ilk ölçüm 36.753.765 ve 46.562.337 konuk komutu.
- Derleyicide tam LTO 241,56 sn, doğrudan sekiz nesne 62,27 sn. İlk ThinLTO ile çıktı birebir ama iki iş yükünde yaklaşık %2,6 gerileme. Büyük Ayr için yalnız geçici IR'da beş işlevin eniyilemesini kapattım. LLVM 18 opt deneyinde bağımsız instcombine sabit nokta hatası verdi. Teslim yolu clang ve lld kullanıyor. Düzeltilmiş sekiz parçalı ThinLTO 24,09 sn.
- Python seçicisi tam takım istedi, paralel koşum eki gereği çalıştırılmadı. 100 satırın tek, parçalı ve ThinLTO çıktısı 496. 11 → 99 gövde değişikliğinde sekiz bit kodundan yalnız biri değişti.
