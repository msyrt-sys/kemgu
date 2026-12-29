# Dalga 158 · yerel ilerleme

Taban 2d5dcf25a, başlangıç 29.12.2026 08.09 TSİ. Tekil ölçümler için make -j1, QEMU tek tek. Tam takım, geniş takım ve dayanıklılık takımı başlatılmadı.

1. İlk taramada 469 kayıt çıktı. 127'nin üretilen işlev gövdesi iki tüketici için aynı yordamdan geliyor. Üretilen TSV kapanışta ayrı commit'e giriyor.
2. İlk statik denetimde 17 hata çıktı. Eski kodu sıfır kez gören 16 kalıp ve birden çok gören bir kalıp. Dört dinamik kayıt gerekçeli. Seçici önizlemesi test_tumu döndürdü, paralel koşum kuralı gereği çalıştırılmadı.
3. 15 kalıp onarıldı. 108'de iç değişimin iki eşleşmesi de sayılıyor. 36'nın iki eski sarmalayıcı kalıbı C158-001 olarak ayrı sayıldı. 142 için yerel Git nesnesi varsa iki gövde de karşılaştırılıyor. Çalışma anında seçilen üç değerin kaynak tarafı da denetleniyor.
4. build altında sürücü kopyalarıyla dogrula.sh A/B karşılaştırması yapıldı. Üç temiz koşu geçti. Bozuk fare senkron 1 ve BASARISIZ senkron, yönlendirme ve FADT kendi dosyalarında 2 verdi. Üç istisna kipinin ayrı kanıt koşulları eklendi. Üretim kaynaklarına yazan eski betikler yerinde koşturulmadı.
1–3 ek tarama. 49'un FAT yazma kancası artık başarılı bd_ham_yaz kolunda, önbellek güncellemesi korunuyor. 46'nın gömülü Python'u, 101'in FP makroları ve masaüstü sondaları dahil 567 kalıp bulundu. Araç ayrıca eşlenmemiş betiklerdeki aday satırlarını gerekçeli sayıyor. Envanterin değişmesi kapıyı düşürüyor.
5. calistir_sabotaj158 ilk koşu 4,97 s, 115640 KiB, 9 sınama geçti. calistir_kapi_kayit, calistir_kapi_kapsam, calistir_kapi_butcesi geçti. 391 tam takım kapısı kayıtlı. Seçici 2d5dcf25a için hâlâ test_tumu öneriyor, takım başlatılmadı.
7. Tekil ölçümler sürerken yaş aracı eklendi. Kayıt defterinde yalnız başlık var. Boş kayıt, zaman dilimi, bozuk kayıt ve izlenen/yeni kaynak değişiklikleriyle toplam 13 sınama geçti. Seçici yine test_tumu önerdi.
8. G302 tabanda bbd49adb0 ile düzeltilmiş. tools/belge/ornek_test.py Belge.test_tani_sikligi geçti. Yeniden sıralama, 25/24 sınırı, yinelenen başlık ve yanlış ret kodu ayrıca sınandı.
6. Make veritabanı 431 bağımsız hedef ve 8 ek kapı önkoşulu gösterdi. Bunların 5'i ortak. 22 birim hedefinin girdileri de köprüde. Tekil ölçümler sürüyor. Eski D120 verisi kendi sütunlarında tutuluyor. İlk calistir_uretilenler iki bayat harita bildirdi. 49 eşlemesiyle test_secili 9 kapıya düştü.
1–5 ek doğrulama. Dalga 4'ün elle çağrılan betiği yedinci argv alanında beklenen sınama dönüş kodunu arıyor. Kısa kapıda 20 sınama geçti. strace -f -e trace=execve ile QEMU başlatma sayısı sıfır, izli süre 16,98 s. Dalga 127'nin konak kapısı 16 onarım bozmasını yakaladı. Kitabın 13 sınaması da geçti. Tekil 44 kılavuz koşusu iki harita bekliyor.
