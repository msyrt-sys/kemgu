# Dalga 233 · yerel ilerleme

30.12.2026 12.39 TSİ · `codex/dalga233`, taban `h0/k119-onar` (`699d706f7`), görev `d9dddc847`. Ağsız çalışma. Paralel koşum ekine göre tam, geniş ve dayanıklılık takımları başlatılmadı. Tekil kapılar en çok iki konukla, üretilen programlar sınırlı kapsamda çalıştırıldı.

- 12.45 · C233-001 yeniden üretildi. Eksik `kem_nul_ara` ile T002 17 9 ve çıkış 1. Metin parçası tamamlanınca 87 koşu başarılı (31,030 sn). Hız tabanı için hata veren kısa koşu kullanılmadı.
- 1 · Ağırlık dosyasını sayısal sıralayan Linux örnekleyici ve ilk üç sınama geçti. Kayıt 1.038 kapı, 94 gerekçeli istisna. Seçici 15 hedef gösterdi. Paralel ekteki dar kapı kümesi uygulandı. Süre tablosu tekil koşular bittikten sonra eklenecek.
- 2 · ARM LLVM aynı ELF'i art arda üç kez bağladı. Tekrar başına alt komut 8 → 4, en az süre 0,751 → 0,495 sn (CPU 18). Soğuk üretim 92,142 → 99,337 sn, bu örnek için kazanç iddiası yok. İki işçi, başlık, bayrak, IR ve bozuk nesne örnekleri geçti. COFF nesnesinde 5. bayt değiştiği için EFI paylaşılmadı.
- 3 · On gecikmeli seri istem, üç tekrar, CPU 18. Okuma 90 → 20, en az süre 0,830 → 0,767 sn. Bölünmüş istem, erken çıkış ve eş hatası geçti. Eşin ayrı durum bildirdiği yolda yoklama korundu.
- 4 · Kanal çiftinde CPU 16,17 ile tek işçi 26,480 ve 26,573 sn, iki işçi 14,564 sn. İlk denemede make değişkeni erken değerlendiğinden -j2 de tek işçi seçti. Gecikmeli değerlendirmeyle iki işçi doğrulandı. Üçünde de 87 koşu, 16 kanal komutu. İkinci çalıştırıcının 41. iletisini yanlışlıkla kabul eden bozma kırmızı.
- 5 · İki kök, iki düzey alt make, tam dolu gerçek havuz. Düz ve ağırlıklı kipte iki başarılı grafik, iki çıkış 17 ve iki kilitlenme bozması geçti. Pay kayıtları boşaldı. Dalga kapısında 12 test 4,737 sn. D-1703 üretim kuralı değişmedi.
- Ek ölçüm · PVH ve UEFI kabukları aynı ekran kâhinini çağırıyor. Üç çözünürlükte 12 kareyi üçer kez karşılaştırdım. Piksel kümesi, ilk farklı konum, kanal ve yüksek bayt denetimi korundu. Üç turda da RGB özetleri birebir eşit.
