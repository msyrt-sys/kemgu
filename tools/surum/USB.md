# x86_64 UEFI için USB belleği hazırlama

Bu aday yalnız QEMU'da denendi. Önce sanal açılışı ve
SHA256SUMS denetimini tamamla. Fiziksel deneme için sahibinin ayırdığı
boş bir USB bellek ve imzalı, doğrulanmış bir sürüm bekle.

## Önce sanal açılışı doğrula

Yerel aday dizininde `sha256sum -c SHA256SUMS` çalıştır. Tek bir satırda
bile hata varsa dur. `./qemu.sh x86_64` ile UEFI açılışını dene.
`KABUK_HAZIR` gelince `echo paket143` yaz. Yanıtta ayrı bir satırda
`paket143` görmeli ve `kapat` ile terminale dönmelisin.

ARM64 için `./qemu.sh aarch64` çalıştır. `kemgu> ` isteminde aynı
komutları dene. Bu yol `arm/kem_os.img` çekirdeği ile `arm/veri.img`
veri diskini birlikte kullanır. İkisi de fiziksel USB için uygun değil.
Sanal değişiklikler kapanışta kaybolur.

## Ayrılmış bir belleğe yazma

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
