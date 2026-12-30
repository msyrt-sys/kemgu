# Dalga 205 ilerleme

Görev commit’i `77ed9cb49`, kod tabanı `ba6571a7a`. Başlangıç 30 Aralık 02.48 TSİ. Yerel dal sabit. Her make çağrısı -j1. Paralel koşum eki uyarınca en çok iki QEMU, tam takım yok.

1. 02.51 · Beş betikte ortak kullanıcı bayrağı ve önbellek anahtarı. `python3 -B test/kullanici_onbellek_test.py` 11/11 (bayrak bozması dahil). ARM KVM açılışı ve PC UEFI üretimi geçti. Eski bayrakla ARM sunucu, bul ve grep LLVM 18 seçim aşamasında durdu. `make -j1 test_secili TABAN=77ed9cb49` başlatıldı.
   İlk seçim 4 dk 44 sn sonra 132 JSON'da durdu. Ortak runtime/kem_dizi_genis.kem içinde tanımlı kdl_metin_tam_gecerli kullanıcı simge listesinde eksikti. Yalnız bu simge eklendi.
2. 02.57 · `make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_vektor205` 38,0 sn. ARM KVM 1 ve 2, PC TCG 2 vCPU, her açılışta 10 çocuk geçti. EL1 istisna girişinde FPCR/FPSR temizlendi. Üç ARM bozması 31/32/33, kirli olumlu örnek 0. İlk denemede bekleme kaydının iki alanını ters yorumlayan ebeveyn 91 döndürdü, düzeltildi. Bu bölümden itibaren seçici `boot/*` nedeniyle test_tumu veriyor. Paralel koşum eki gereği yalnız kendi kapıları ve kapanış listesi çalıştırılıyor.
3. 02.59 · ARMv8-A SIMD ve x86-64 SSE2 açıldı. Yerleşik LFENCE ile sekiz x86 ELF'inin çit sayısı birebir aynı. `calistir_kesirli132_qemu` ve durum kapısı geçti. Eski bayraktaki LLVM hatası bitti. `calistir_uyg192` şimdi çalışıyor fakat 197 önbelleğinden gelen dört sıcak girdide haklı olarak eksik disk izi bildiriyor. Eşikler gevşetilmeden soğuk örnekler ayrılacak.
   03.00 · Soğuk yollar farklı dosya ve dizinlerden okundu. Dalga 192'nin 24 penceresi geçti. 1.000 adın tek okuması 13, iki soğuk okuma 26 istek. Eski 389 tavanı 20'ye indirildi. Çift yürüyüş istek, sayfa tekrarı komut sınırına takıldı.
4. 03.03 · ARM Model B token, LLVM ve IR yerleşimleri geçti. Kök tarifler ve gömülü örnekler değişmedi. Çekirdek ve kullanıcı kapsamı bulgu belgesinde.
5. 03.16 · `olc205.py arm` ve `olc205.py pc` son seri 1 dk 42 sn. `ag205.py` ARM 30 sn, PC 1 dk 42 sn. Her mimaride 13 işlem, üçer tekrar. Eski ARM ara, regex, JSON ve PC JSON derlenemedi. Karşılaştırılabilen işler arasında süre hedefini ARM matris geçti (175.088 → 74.400 ns). Diğerlerinde iki kat kanıtı yok. Son görüntü girdileri 128×128. Tüm değerler, ELF farkları ve tekrar komutları bulgu belgesinde.
6. 03.14 · `boru205.py` yedi işaretli ve yedi özgün ARM açılışı, iki TCG sayımı. İşaretsiz süreye göre ARM net payı %0,59. TCG komut payı ARM %2,49, PC %0,17. Tembel saklama eklenmedi.
7. 03.13 · `boz205.py` ile ARM ve `--pc` ile PC. İki kirli olumlu kontrol ve altı olumsuz çekirdek geçti. Her iki mimaride çıkışlar 0, 31, 32, 33. PC en az dört işlemci seçimi doğruluyor. Yalnız build altında geçici imajlar.

## Kapanış

- Ortak çağrı `make -j1 -f Makefile -f tests/drivers/Makefile.drivers`. İlk 5 dk 20 sn'lik -k koşusunda calistir_vektor205, calistir_cekirdek200 (iki mimaride on ikişer pencere ve dörder ekran), calistir_ag199, calistir_onbellek197, calistir_kem_os_arm, calistir_arm_http111 ve calistir_hiz176 geçti. Görevdeki calistir_masa176 adı depoda yok. tests/drivers/hiz176/masa176.py doğrudan calistir_hiz176 içinde çalıştı.
- calistir_kem_os_arm_ag önce T043, sonra konuk kesirli32 IR'ında yuvarlama farkı, ardından cg_kesirli_metin çıkışında 7 verdi. İki C sınırının double imzası ve konuk IR paketinin ayrı tamsayı bağını düzelttim. Dalga 53 konak denetimi 10.205 ondalık, 4.096 mantis, 14 dizgi geçti. PC QEMU'da cg_kesirli_metin ve 0.1 yazdırma zinciri konakla birebir. İlk PC denemesi iki sessiz programla çıktılı örnek önkoşulunu sağlayamadı, ikinci örnek 0.1 yazdıracak şekilde seçildi.
- `make -j1 -f Makefile -f tests/drivers/mk/192-uyg.mk calistir_uyg192` bağımsız tekrarında da 24 pencere ve iki bozma geçti. Bölüm 2–7 için `python3 -B tools/kapi/kapi_secici.py --taban 77ed9cb49` tam takımı seçiyor. Paralel koşum eki nedeniyle o seçim yürütülmedi.
- 03.19 · İki mimaride son ABI bağı ile calistir_kesirli132_qemu ve calistir_vektor205 geçti. ARM iki açılış 1,65 sn, PC 6,89 sn. Önbellek anahtarı ve bozulma denetimleri son tekrar 11/11.
- 03.18 · 77,1 sn içinde calistir_chatgpt_kopru (kart + 323 test), calistir_altin_cikti, calistir_belge_baglari, calistir_belge154, calistir_tarif_tasinabilir, calistir_kapi_kayit, calistir_kapi178, calistir_kapi_kapsam, calistir_kapi_butcesi geçti. Koşucu birim denetiminde 58 örnekten biri shellcheck kurulu olmadığı için atlandı.
- 03.19 · ARM 56'da cg_kesirli_metin düzeldi. Konak panik5 örneğinde 5 sn zaman aşımı görüldü. Aynı örnek ayrı koşumda 134 ile bitti. Makinenin apport ayarına dokunmadan yalnız kapı sürecinde mevcut test/dilkural129/panik.c yardımcısı ile döküm kapatıldı. Komutlar aşağıda.
- 03.20 · `python3 -B tools/sabotaj/denetle.py --yaz` ve `python3 -B tools/kapi/uretilenler.py --derleyici build/kemgu --yaz` tek tur. calistir_sabotaj158, calistir_kapi_kayit, calistir_uretilenler, calistir_belge_baglari, calistir_belge154 ve lint geçti (22,5 sn). 65 türev güncel. Sabotaj envanteri 928 kayıt, 203 otomatik çözülemeyen, 0 hata. Geniş koşum kaydı olmadığı için yerleşim uyarısı var. Geniş koşumu paralel ek yasaklıyor.

```sh
cc -shared -fPIC test/dilkural129/panik.c -o build/d205/dokumsuz.so
LD_PRELOAD="$PWD/build/d205/dokumsuz.so" make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_kem_os_arm_ag
```

- 03.22 · Son bağımsız `make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_vektor205` toplam 54,687 sn. Ortak ARM derlemesi dahil, PC çekirdeği önbellekte. ARM bölümü 1,72 sn, PC bölümü 7,92 sn. Konak soğuk önbellek süresi için garanti yok.
- 03.24 · calistir_kem_os_arm_ag yukarıdaki dökümsüz koşumda 4 dk 27,257 sn, çıkış 0. Dalga 52 token, 53 LLVM, 56 ARM 123/123 ve 15 biçim reddi geçti. Son panik43 dahil. Konak ve konuk sonuçları aynı.

## Son durum

Yedi bölüm işlendi. İki kat genel hız hedefi karşılanmadı. C205-001 örneği ve eksik taban satırları bulgu belgesinde. Üç açılışta toplam 30 başarılı çocuk süreci, iki olumlu kirli yuva kontrolü ve altı gerçek çekirdek bozması var. Dosyada ayrıca tanımlı ek havuz yok. Ek olarak PC bozmaları, bağımsız boru paydası, iki mimaride C imza denetimi ve 128×128 çözme denendi. Tam, geniş ve dayanıklılık takımları çalıştırılmadı. Başlangıçtan kapanışa yaklaşık 36 dakika. Taban commit'ine göre 32 dosyanın kapsam, UTF-8 ve git diff --check denetimi geçti. Yalnız yerel commit.
