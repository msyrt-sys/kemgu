# Dalga 205 ilerleme

Görev commit’i `77ed9cb49`, kod tabanı `ba6571a7a`. Başlangıç 30 Aralık 02.48 TSİ. Yerel dal sabit. Paylaşımlı koşum gereği seri make ve tek QEMU, tam takım yok.

1. 02.51 · Beş betikte ortak kullanıcı bayrağı ve önbellek anahtarı. `python3 -B test/kullanici_onbellek_test.py` 11/11 (bayrak bozması dahil). ARM KVM açılışı ve PC UEFI üretimi geçti. Eski bayrakla ARM sunucu, bul ve grep LLVM 18 seçim aşamasında durdu. `make -j1 test_secili TABAN=77ed9cb49` başlatıldı.
   İlk seçim 4 dk 44 sn sonra 132 JSON'da durdu. Ortak runtime/kem_dizi_genis.kem içinde tanımlı kdl_metin_tam_gecerli kullanıcı simge listesinde eksikti. Yalnız bu simge eklendi.
2. 02.57 · `make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_vektor205` 38,0 sn. ARM KVM 1 ve 2, PC TCG 2 vCPU, her açılışta 10 çocuk geçti. EL1 istisna girişinde FPCR/FPSR temizlendi. Üç ARM bozması 31/32/33, kirli olumlu örnek 0. İlk denemede bekleme kaydının iki alanını ters yorumlayan ebeveyn 91 döndürdü, düzeltildi. Bu bölümden itibaren seçici `boot/*` nedeniyle test_tumu veriyor. Paralel koşum eki gereği yalnız kendi kapıları ve kapanış listesi çalıştırılıyor.
3. 02.59 · ARMv8-A SIMD ve x86-64 SSE2 açıldı. Yerleşik LFENCE ile sekiz x86 ELF'inin çit sayısı birebir aynı. `calistir_kesirli132_qemu` ve durum kapısı geçti. Eski bayraktaki LLVM hatası bitti. `calistir_uyg192` şimdi çalışıyor fakat 197 önbelleğinden gelen dört sıcak girdide haklı olarak eksik disk izi bildiriyor. Eşikler gevşetilmeden soğuk örnekler ayrılacak.
   03.00 · Soğuk yollar farklı dosya ve dizinlerden okundu. Dalga 192'nin 24 penceresi geçti. 1.000 adın tek okuması 13, iki soğuk okuma 26 istek. Eski 389 tavanı 20'ye indirildi. Çift yürüyüş istek, sayfa tekrarı komut sınırına takıldı.
4. 03.03 · ARM Model B token, LLVM ve IR yerleşimleri geçti. Kök tarifler ve gömülü örnekler değişmedi. Çekirdek ve kullanıcı kapsamı bulgu belgesinde.
