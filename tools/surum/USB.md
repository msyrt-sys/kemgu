# x86_64 UEFI için USB belleği hazırlama

Bu aday yalnız QEMU'da denendi. Önce Kurulum belgesindeki sanal açılışı
ve SHA256SUMS denetimini tamamla. Fiziksel deneme için sahibinin ayırdığı
boş bir USB bellek ve imzalı, doğrulanmış bir sürüm bekle.

**Yazma işlemi seçilen diskin tamamını siler.** Yedeği doğrula.
Diskler uygulamasında belleği çıkarıp takarak modelini, seri numarasını
ve kapasitesini karşılaştır. Hedef belirsizse dur. İç diski seçme.

1. Ayrılmış belleğin bölümlerini ayır. Diskler menüsünden “Disk Kalıbını
   Geri Yükle” işlemini seç.
2. Kaynak olarak kem_os_usb.img dosyasını seç. ARM dizinindeki çekirdek
   bu işlem için uygun değildir. Hedefin seri numarasını tekrar kontrol et.
3. Yalnız ayrılmış belleğe yaz. İşlem bitince güvenle çıkar. Deneme
   bilgisayarının tek seferlik UEFI menüsünde USB girdisini seç.

Bu imaj seri kabuk içindir. Kalıcı kurulum yapmaz. Önceki açılış düzenine
dönmek için bilgisayarı kapat ve belleği çıkar.
