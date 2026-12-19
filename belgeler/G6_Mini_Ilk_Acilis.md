# HP EliteDesk 800 G6 Desktop Mini ilk açılış

Önce [donanım tablosuna](G6_Mini_Donanim.md) bakın. Bu yönerge G6
için hazırlanmıştır. 18 Aralık 2026 G6 ölçümü AMT adımlarına
yansıtıldı. Yeni Python istemcisi yerel taklitle sınandı.
Denenen masaüstü [QEMU üzerindedir](../docs/drivers/dalga54_ekranlar/04_g6.png).

[M900 ve G6 ortak kontrol listesini](KEMGU_OS_Gercek_Donanim_Kilavuzu.md#mini-masaüstünde-ilk-deneme) izleyin.

## USB ile deneme

1. `make -f tests/drivers/Makefile.drivers m900-tiny.img` ile ortak
   x86_64 UEFI imajını oluşturun. Hedefin adı tarihsel. İmajı
   [USB hazırlama adımlarına](M900_Tiny_Ilk_Acilis.md#usb-imajı) göre
   yalnız yedeklenmiş, boş bir dağıtım belleğine aktarın. Üretim için
   sudo gerekmez. Ham aygıta erişim izniniz yoksa USB
   belleğe yazmak ve belleği bağlamak için **sudo gerekir**.
2. DisplayPort ekran, USB klavye ve dağıtım belleği bağlıyken **Esc**
   ile başlangıç menüsünü açın. **F10** ile BIOS'a girin. Mevcut
   değerleri kaydedin. Şifreli sistemin kurtarma bilgilerini önceden
   erişilebilir tutun. UEFI USB açılışına izin verin. İmzasız test
   yükleyicisi için politika izin veriyorsa Secure Boot'u geçici olarak
   kapatın. Sure Start korumasını açık bırakın. TPM'yi temizlemeyin.
3. **Esc → F9** altında USB belleğin UEFI girdisini seçin. İç NVMe
   disklerine kurulum yapmadan deneme masaüstünü açın. Kabukta
   `donanim rapor` ile SMBIOS, PCI ve eksik aygıtları inceleyin.
   Deneme bitince önceki açılış ayarlarını geri yükleyin.

## AMT ve SOL

1. Makine ve BIOS sürümü destekliyorsa F10 içindeki Intel yönetim
   seçeneklerinde AMT'yi etkinleştirin. HP Startup Menu → ME Setup (F6)
   ile MEBx'e girin. MEBx ABD klavye düzeni kullanır.
2. Yönetici parolasını ve kablolu yönetim ağını cihaz sahibi MEBx'te
   yapılandırır. SOL yönlendirmesini etkinleştirin. Yönetim adresini
   MEBx üzerinden doğrulayın. Testi yalıtılmış,
   güvenilir yönetim ağıyla sınırlayın. KEMGU'nun IP adresi farklı olabilir.
3. G6 AMT 14 için amtterm 1.4 doğrulaması başarısız olur. Tür 4
   Digest ve düzenli nabız gerekir. Düz sıfırlama BIOS çıktısını SOL'a
   aktarmayabilir. [SOL kaydındaki](G6_Ag_Acilis.md#sol-kaydı)
   UseSOL ve SetBootConfigRole adımlarını izleyin. TLS zorunluysa
   kurumunuzun TLS uyumlu istemcisini kullanın.

4. Oturumu açık tutup USB'den başlatın. PCI 16550 bağlandığında
   `KEMGU-OS UEFI` ve `KABUK_HAZIR` satırlarını arayın. Yerel ekranda
   `donanim rapor` ile PCI seri bağını kontrol edin. Güvenli kip ve
   `surucu_kapali=sol` PCI seri yolunu kapatır. Sanal port görünmüyorsa
   AMT sağlama durumunu ve SOL iznini cihaz sahibine doğrulatın.

5. [Seri konsol ayarında](KEMGU_OS_Kullanici_Kilavuzu.md#seri-konsol)
   **5** ile otomatik veya PCI seri seçin. İlk denemede otomatik seçimi
   yerel COM bağlantısını korur. `acilis_menu=1` ile yeniden başlatın.
   Python kayıt aracı salt okunurdur. Tuş göndermek için yerel klavye
   veya etkileşimli bir SOL terminali gerekir.
   `KEMGU ACILIS MENUSU` görünürse üç saniye içinde
   **3** tuşuna basın. `KEMGU EFI KIP AYRINTILI` yanıtını bekleyin.
   **2** güvenli kipe geçirir ve çekirdek PCI seri konsolunu kapatır.
   Bu durumda yerel ekrandan izleyin. Firmware'in PCI I/O protokolünde
   seri aygıtı göstermediği sistemlerde menüyü yerel klavyeden kullanın.

## Spark ile ağdan deneme

1. USB ile dönüşü doğruladıktan sonra yalnız doğrudan kablo kullanın.
   Spark enP7s7 için 10.57.0.1 ve G6 AMT için 10.57.0.2 ayrılmıştır.
   PXE istemcisi farklı bir DHCP adresi alır. AMT'yi ev ağına açmayın.
2. [Ağdan açılış kılavuzundaki](G6_Ag_Acilis.md) yerel testlerle başlayın.
   **sudo gerekir** işaretli Spark ağ ve hizmet işlemlerini yalnız
   yalıtılmış kurulumda uygulayın. İmaj üretimi, testler, SOL kaydı
   ve güç istemcisi normal kullanıcıyla çalışır.
3. Kablolu UEFI IPv4 PXE girdisinin ardından USB'yi seçin. Ağ girişi
   ayrı yükleyici kullanır. USB ayar menüsünün ağda görünmesini
   beklemeyin. Tek döngüyü başlatmadan önce açık dosyaları kaydedin.
4. SOL günlüğünde sırayla `KEMGU ACILIS`, `KEMGU DONANIM 1` ile satır
   sayısı, `KEMGU DONANIM SON` ve `KABUK_HAZIR` arayın. İlk EFI
   mesajları yalnız yerel seri hatta görülebilir. İmza reddinde
   paketi değiştirmeden önce yayıncıyı ve sürümü denetleyin.
5. **sudo gerekir.** Denemeye özel Spark hizmetlerini ve geçici ağ
   adresini kaldırın. Firmware ayarlarını geri yükleyin.

![Seri konsol tercihi](../docs/drivers/dalga54_ekranlar/07_menu.png)

<a id="g6-guncelleme"></a>

## İki yuvalı güncelleme ve dönüş

ESP ve ev verisini yedekleyin. [Dalga 51 hazırlığı](../docs/drivers/dalga51_yuvalar.md#m900-için-ilk-esp-hazırlığı)
için G6'da açıldığı bilinen çekirdeği kullanın. İki yuva aynı KEMGU
ESP'sinde bulunur. İkinci M.2 diski gerekmez. İlk açılışta
`KEMGU EFI ESP A IMI` kaydını doğrulayın.

[Yerel imzalı paketi](../docs/drivers/dalga51_yuvalar.md#paketi-yerel-ağda-sunma)
hazırlayın. Yönetici oturumunda `guncelle <url>` komutundan sonra
`GUNCELLE ESP HAZIR` iletisini bekleyip yeniden açın. Masaüstünde
`GUNCELLE ESP SAGLIKLI` kaydını arayın. İki yarım denemeden sonra
önceki iyi yuva seçilir. Elle dönüş için USB ESP'sindeki
`EFI/KEMGU/AYAR.TXT` içinde bilinen iyi `cekirdek_yuvasi=A` veya
`cekirdek_yuvasi=B` değerini seçin. Sonraki güncellemeden önce
`cekirdek_yuvasi=otomatik` ile bir kez açın.

<a id="m2-hedef"></a>

## İkinci M.2 diskini seçme

USB denemesi bittikten sonra kurulum yapacaksanız önce verilerinizi
yedekleyin. Yönetici olarak `kur --liste` çalıştırın. Bağlanmış bir
bölümü olmayan diskler de görünür. Sağdaki sayı 512 baytlık sektör
sayısıdır. Liste diskin boş olduğunu garanti etmez.

İki NVMe tanındığında adlar `nvme0` ve `nvme1` olur. Sıra fiziksel
yuva numarasından farklı olabilir. Hedefi ayırt edemiyorsanız durun.
Yalnız boş olduğu doğrulanan ikinci aygıt için `kur nvme1 --evet` kullanın.
Kurulumdan sonra USB'yi çıkarın ve F9 menüsünde kurulu sistemi seçin.
[Kurulum ve kesinti sonrası devam](KEMGU_OS_Kullanici_Kilavuzu.md#diske-kurulum)
adımlarında da her açılışta hedef adını yeniden kontrol edin.
