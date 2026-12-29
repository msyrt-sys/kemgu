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

## 3. Parça önbelleği

- calistir_derleme188 sekiz sınama 2,50 sn, calistir_kapi_kayit 993 kapı, 94 gerekçeli istisna. Özel depoda eşzamanlı iki istemci toplam dört parça derledi. Boş, kesik ve başka anahtardan taşınmış üç nesne ayrı ayrı reddedildi. Dört parçadan biri değişince yalnız bir clang çağrısı.
- Geçici kopyalarda sağlama denetimini kaldırmak bağlamayı düşürdü. Bayrakları anahtardan çıkarmak aynı anahtarı verdi, adet sınırını kaldırmak 2 yerine 4 kayıt bıraktı, temiz koşumu kaldırmak 4 yerine 0 parça derledi. Dördü de kırmızı. Seçici yine tam takım istedi.
- calistir_codegen_bootstrap 374835 satır, 754 dosya, 624 hatalı örnek. calistir_derleme_olcum 67,21 sn ve calistir_hiz172 22 iş yeşil. Üçünde de atlama yok.

## 4. Geliştirme

- Depo aracı ve Linux paketi -O0 ile çalışıyor. Yüz satırda üç temiz çağrı dış saatle 0,13 / 0,15 / 0,11 sn, sonuç 496. Her iki yolda beş hatalı programın her biri SIGABRT ve beklenen panik tanısıyla durdu. calistir_derleme188 dokuz sınama 22,62 sn, atlama yok.
- calistir_surum143 (143 ve 153 mk dosyaları) 182,15 sn, iki dil arşivi ve iki OS arşivi eş, yalıtılmış kurulum ve iki konuk geçti. Seçici tam takım istedi. Kurulum kılavuzuna seçim ve temiz koşum eklendi.

## 5. Kapılar arasında paylaşım

- calistir_anotasyon 722 kaynak, 2296 varyant, 0 hata, 87,97 sn. calistir_esdeger 722 kaynak, 3886 varyant, 18002 yer, 0 hata, 155,13 sn. İki kapının ortak kos işlevi aynı nesneyi kullanıyor. test_ortak gerçek çağrıları saydı, iki IR üretimi, bir nesne derlemesi ve iki bağlama. Her iki çıktı da 496.
- Ortak depo 16 bölme, toplam 256 MiB ve en fazla 8192 nesne. Özel test deposu ayrı. Üç kapatma anahtarı da eski kayıtları devre dışı bırakıyor. Harita eklendiğinde seçici 12 hedefe indi. Paralel koşum eki gereği iki büyük şemsiyeyi açmadan doğrudan ilgili kapıları çalıştırıyorum.
