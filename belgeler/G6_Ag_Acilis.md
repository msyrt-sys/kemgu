# G6 ağdan açılış

Bu şablonlar konakta uygulanmadı. Yalnız yalıtılmış iki makine için
hazırlandı. Yeni istemci yalnız yerel taklitle sınandı.
18 Aralık 2026 G6 ölçümünde HP Startup Menu → ME Setup (F6)
MEBx girişidir. MEBx ABD klavye düzeni kullanır.

## Önce yerel sınama

1. Spark'ta depo kökünden, normal kullanıcı olarak aşağıdaki iki
   deneyi çalıştırın. QEMU kullanıcı ağı yalıtılmıştır. OVMF testi
   geçici yayıncı anahtarı ve yalnız build altındaki imajları kullanır.

   ```sh
   make -f tests/drivers/Makefile.drivers dalga58-pxe
   make -f tests/drivers/Makefile.drivers dalga59-g6
   ```

2. Her iki derleyicide sağlam imajın kabuğa ulaştığını, bozuk gövde
   ve imzanın reddedildiğini ve sunucu yokken USB'nin açıldığını
   doğrulayın. İkinci deney WS-Man ve SOL için yerel taklitler kullanır.

## Hazırlık

1. Spark'ın boş **enP7s7** portunu doğrudan G6'ya bağlayın. Anahtar,
   ev ağı, köprü, yönlendirme ve internet paylaşımı kullanmayın.
   AMT'yi ev ağına açmayın. [USB dönüş yolunu](G6_Mini_Ilk_Acilis.md#usb-ile-deneme)
   önce sınayın. Var olan BIOS ayarlarını kaydedin.
2. **sudo gerekir.** Yalnız bu porta 10.57.0.1/24 verin. Ağ geçidi ve
   DNS tanımlamayın. G6 sahibi MEBx'te AMT için 10.57.0.2 ayırır.
   İşletim sistemi ve PXE, .10–.20 aralığından adres alır.
3. **sudo gerekir.** /srv/kemgu/g6 dizinini yayıncıya yazılabilir,
   sunucuya salt okunur hazırlayın. [dnsmasq örneğini](../tools/g6/g6.dnsmasq.conf.ornek)
   yalnız bu doğrudan bağlantı için ayrı bir yapılandırmada inceleyin.
   Başka arayüzleri kapsayan genel bir hizmete eklemeyin. DHCP ve TFTP
   yalnız enP7s7 üzerinde çalışmalı. DNS kapalı kalır. İsteğe bağlı HTTP
   sunumu için de yalnız bu dizini 10.57.0.1 üzerinde salt okunur sunun.
   G6 girişi IPv4 TFTP kullanır, HTTP hizmeti gerektirmez.
4. Dalga 51 imzalama anahtarını ve AMT parola dosyasını ayrı tutun.
   İkisi de sunum dizini ve depo dışında, sahibine özel bir dizinde
   (0700) ve yalnız sahibi okuyabilecek biçimde (0600) tutulmalı.
   Parolayı komut satırında veya günlükte kullanmayın.
5. **sudo gerekir** (paket kurulumu ve hizmet başlatma). Eksikse
   dnsmasq kurun. Ayrı yapılandırmayı doğrulayıp
   yalnız yalıtılmış portta hizmeti başlatın. Ev ağına DHCP vermeyin.
6. Yayına yalnız KEMGU.EFI ve KEMGU.KGU koyun. İmzalı paket tek x86_64
   çekirdeği taşır. UEFI'de önce kablolu IPv4 PXE, ardından USB seçin.
   Paket bozuksa EFI HATA AG IMZA veya EFI HATA AG PAKET ile ağ girişi
   sonlanır. Açılış sunucusu yanıt vermezse firmware sıradaki girdiye
   geçer. Süre firmware'e ve etkin diğer ağ girişlerine bağlıdır.
7. Aşağıdaki tek döngüyü çalıştırın. Sonra **sudo gerekir** işaretli
   temizlik adımlarını uygulayın.

## Güven sınırı

KEMGU.EFI içindeki açık anahtar KEMUPD2 başlığını, SHA-256 hem gövdeyi
hem ELF'i doğrular. TFTP'nin sunduğu ilk EFI'nin kaynağını bu denetim
doğrulayamaz. Güvenilen bir EFI kopyası veya firmware'in doğruladığı bir
yükleyici gerekir. Depodaki üretici Secure Boot imzası eklemez. Daha
önce imzalanmış sürümün yeniden sunulmasını önleyen kalıcı sayaç yoktur.
Üretim anahtarını QEMU denemesinde kullanmayın.

## Yalnız imaj üretme

1. Dalga 51'in ham 32 bayt Ed25519 özel anahtar dosyasını kullanın.
   Güvenilir x86-64 kabuk ELF'ini ilk argüman olarak verin. Örnek
   kullanıcı hesabıyla çalışır ve yönetim aygıtına bağlanmaz.

   ```sh
   python3 tools/g6/imaj.py build/g6/k.elf build/g6/yayin \
     --anahtar /korumali/yayinci.key --surum 2
   ```

2. Çıktıdaki KEMGU.EFI ve KEMGU.KGU aynı sürüme ait olmalı. Çalışan
   bir aktarım sırasında dosya değiştirmeyin. Varsayılan sunucu
   10.57.0.1, varsayılan derleyici kemgu. İkinci araç için
   `--derleyici codegen` kullanın.

## Güç denetimi

Araçlar yalnız `~/.config/kemgu/amt_g6` içindeki tek satırı okur.
Dosya hesabınıza ait, normal ve tam 0600 olmalı. Dosya yoksa getpass
istemi açılır. Parolayı ortama, komuta veya günlüğe yazmayın.

Yalnız cihaz sahibi, izole kablo kurulduktan sonra
`python3 tools/g6/guc.py ac` kullanabilir.
Diğer komutlar `kapat` ve `yeniden-baslat`. Bunlar donanım gücünü
değiştirir, açık dosyaları önce kaydedin. Araç 10.57.0.2:16992 üzerinde
HTTP Digest kullanır. Trafik şifrelenmez. TLS zorunluysa kullanmayın.

## SOL kaydı

`python3 tools/g6/sol.py build/g6-sol.jsonl`
yeni bir günlük açar. G6 AMT 14 yalnız Digest tür 4 (qop=auth)
kabul eder. amtterm 1.4 bu cihazda “session authentication failed”
verir. Python istemcisi 16994 bağlantısında iki saniyede bir nabız
gönderir. Nabız kesilirse RxTimeout oturumu kapatır.

Düz sıfırlamada HP BIOS seri çıktı vermeyebilir. Önce
`python3 tools/g6/guc.py sol` ile AMT_BootSettingData üzerinde
UseSOL=true seçip SetBootConfigRole uygulayın. `bios` komutu ayrıca
BIOSSetup seçer. Bu iki komut gücü değiştirmez. Kaydı başlattıktan
sonra ayrı bir terminalden yeniden başlatın. Döngü bunu otomatik
yapar. Günlük KEMGU ACILIS ardından KABUK_HAZIR gelince kapanır.

## Tek döngü

1. Depo kökünde `make -f tests/drivers/Makefile.drivers dalga59-g6`
   ile derleme önkoşullarını ve sahte sunucuları doğrulayın.
2. Yeni bir sonuç dizini adı seçin. Aşağıdaki komut dosyaları değiştirir
   ve G6'yı yeniden başlatır. Yalnız sahibi, ayarlar hazırken çalıştırır.

   ```sh
   python3 tools/g6/dongu.py --yayin /srv/kemgu/g6 --surum 2 \
     --anahtar /korumali/yayinci.key --cikti build/g6-2
   ```

3. Sonuç dizininde sol.jsonl ile DONANIM.TXT dosyalarını karşılaştırın.
   Yeni koşuda sürümü ve sonuç yolunu değiştirin. Eşzamanlı yayın yapmayın.

`python3 tools/donanim/rapor_oku.py --sol build/g6-2/sol.jsonl` ile
son açılışın özetini okuyun. İmzalı PXE veya PCI SOL seçiliyse
KEMGU ACILIS sonrasında KEMGU DONANIM 1 ve satır sayısı gelir.
KEMGU DONANIM SON ile blok biter. KABUK_HAZIR bulunamazsa ya da satır
sayısı tutmazsa okuyucu önceki açılışa dönmeden hata verir. ESP günlük
sayacı ve panik dosyası bu akışta taşınmaz.

## Sonlandırma

1. **sudo gerekir.** Denemeye özel DHCP ve TFTP hizmetlerini, varsa
   HTTP sunumunu durdurun. Geçici adresi yalnız enP7s7'den kaldırın.
2. Kaydettiğiniz firmware ayarlarına ve önceki açılış sırasına dönün.
   SOL günlüklerini ve donanım seri numaralarını özel tutun. Kayıt
   alınamadıysa önce yerel ekran ve USB yoluyla durumu kontrol edin.
   Güç komutunu otomatik tekrarlamayın.

## İsteğe bağlı QEMU önbelleği

1. Normal yayın ve USB yolunda önbellek kapalıdır. Deneyi çalıştırmak
   için `python3 -B tests/drivers/uart/dalga58_pxe.py onbellek` kullanın.
   İki sanal makineye ayrı FAT imajı hazırlanır. Bu kip fiziksel G6'da
   sınanmadı.
2. Deney `imaj.py --onbellek` seçeneğiyle imzalı 128 baytlık başlığı
   EFI'ye de koyar. Önbellek yalnız kökteki 16 MiB boyunda, ilk sekiz
   baytı `K58CACHE` olan `K58CACHE.BIN` dosyasına yazabilir. Yükleyici
   dosya oluşturmaz. Bu özel imajı gerçek disklerle kullanmayın.
3. İlk açılışta `TFTP BASLA` ve `TFTP BITTI` arasındaki seri kayıt
   süresini milisaniye cinsinden okuyun. KGU imzası ve özetleri
   doğrulanınca paket kaydedilir. Sonraki açılışta EFI yine ağdan gelir.
   Sürüm, imza ve SHA-256 dahil başlık eşleşirse gövde yeniden doğrulanır.
   `KEMGU EFI ONBELLEK ISABET` durumunda KGU aktarımı gerekmez.
   Bozuk veya eski kayıt tekrar indirilir. Geçersiz işaretli dosyaya
   yazılmaz. Yarım yazma sonraki doğrulamada yakalanır.

## SOL süreleri

1. Döngü çıktısındaki `sure.json` dosyasını açın. Önceden kaydedilmiş
   bir JSONL için `python3 tools/g6/sure.py build/g6-2/sol.jsonl` kullanın.
2. `seri_ms` anahtarları iki satırın son baytlarının Spark'ta alınması
   arasındaki milisaniyeleri verir. `indirme_bas_indirme_son` KGU
   aktarımıdır. Önbellek isabetinde bu alan yoktur. Aynı okuma içinde
   biten satırlar için sıfır görülebilir. SOL geç bağlanırsa önceki
   EFI aşamaları raporda yer almaz.
3. `konuk_ms` aşamaları komşu ACILIS_TSC değerlerinin farkını
   ACILIS_CEVRIM_MS ile böler. Kalibrasyon yoksa bu bölüm boştur.
   İki saat kaynağını toplamayın. Son açılış yarımsa veya kayıt zamanı
   geriye giderse araç hata verir.
