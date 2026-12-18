# G6 ağdan açılış

Bu şablonlar konakta uygulanmadı. Yalnız yalıtılmış iki makine için
hazırlandı. Fiziksel G6 ve AMT doğrulaması bekliyor.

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
5. Yayına yalnız KEMGU.EFI ve KEMGU.KGU koyun. İmzalı paket tek x86_64
   çekirdeği taşır. UEFI'de önce kablolu IPv4 PXE, ardından USB seçin.
   Paket bozuksa EFI HATA AG IMZA veya EFI HATA AG PAKET ile ağ girişi
   sonlanır. Açılış sunucusu yanıt vermezse firmware sıradaki girdiye
   geçer. Süre firmware'e ve etkin diğer ağ girişlerine bağlıdır.
6. Deneme bitince ağ hizmetini durdurup geçici ağ ayarlarını kaldırın
   (**sudo gerekir**). Firmware açılış sırasını geri yükleyin.

## Güven sınırı

KEMGU.EFI içindeki açık anahtar KEMUPD2 başlığını, SHA-256 hem gövdeyi
hem ELF'i doğrular. TFTP'nin sunduğu ilk EFI'nin kaynağını bu denetim
doğrulayamaz. Güvenilen bir EFI kopyası veya firmware'in doğruladığı bir
yükleyici gerekir. Depodaki üretici Secure Boot imzası eklemez. Daha
önce imzalanmış sürümün yeniden sunulmasını önleyen kalıcı sayaç yoktur.
Üretim anahtarını QEMU denemesinde kullanmayın.

## Yerel sınama

`make -f tests/drivers/Makefile.drivers dalga58-pxe` geçici yayıncı
anahtarıyla iki derleyicide OVMF'yi çalıştırır. QEMU kullanıcı ağı
yalıtılmıştır. İmajlar build altında kalır.

## Güç denetimi

Yalnız cihaz sahibi, izole kablo kurulduktan sonra
`python3 tools/g6/guc.py ac --parola /korumali/g6` kullanabilir.
Diğer komutlar `kapat` ve `yeniden-baslat`. Bunlar donanım gücünü
değiştirir, açık dosyaları önce kaydedin. Araç 10.57.0.2:16992 üzerinde
HTTP Digest kullanır. Trafik şifrelenmez. TLS zorunluysa kullanmayın.

## SOL kaydı

`python3 tools/g6/sol.py --parola /korumali/g6 build/g6-sol.jsonl`
yeni bir günlük açar. Standart amtterm portu kullanılır. Parola
yalnız alt sürecin AMT_PASSWORD ortam değişkenine aktarılır. Aynı
hesapta güvenilmeyen süreçler çalıştırmayın. Günlük, tam satır
KEMGU ACILIS ardından KABUK_HAZIR gelince kapanır.

## Tek döngü

1. Depo kökünde `make -f tests/drivers/Makefile.drivers dalga58-g6`
   ile derleme önkoşullarını ve sahte sunucuları doğrulayın.
2. Yeni bir sonuç dizini adı seçin. Aşağıdaki komut dosyaları değiştirir
   ve G6'yı yeniden başlatır. Yalnız sahibi, ayarlar hazırken çalıştırır.

   ```sh
   python3 tools/g6/dongu.py --yayin /srv/kemgu/g6 --surum 2 \
     --anahtar /korumali/yayinci.key --parola /korumali/g6 --cikti build/g6-2
   ```

3. Sonuç dizininde sol.jsonl ile DONANIM.TXT dosyalarını karşılaştırın.
   Yeni koşuda sürümü ve sonuç yolunu değiştirin. Eşzamanlı yayın yapmayın.

`python3 tools/donanim/rapor_oku.py --sol build/g6-2/sol.jsonl` ile
son açılışın özetini okuyun. İmzalı PXE veya PCI SOL seçiliyse
KEMGU ACILIS sonrasında KEMGU DONANIM 1 ve satır sayısı gelir.
KEMGU DONANIM SON ile blok biter. KABUK_HAZIR bulunamazsa ya da satır
sayısı tutmazsa okuyucu önceki açılışa dönmeden hata verir. ESP günlük
sayacı ve panik dosyası bu akışta taşınmaz.
