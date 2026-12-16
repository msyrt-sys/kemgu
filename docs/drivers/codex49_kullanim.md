# Dalga 49 QEMU ve masaüstü kılavuzu

## Konak yükü ve çalışma kayıtları

`make -f tests/drivers/Makefile.drivers yuk-taramasi` x86_64 ve
ARM64 QEMU kapılarının planını açar ve her kapıda iki sabit konak
CPU'suyla on tur çalıştırır. Planı konuğu başlatmadan görmek için
`python3 -B tests/qemu/dalga48_yuk.py tara --listele` komutunu kullanın.
Tek bir kapıyı araştırırken `--kapi <hedef>` geçilebilir.

`build/dalga49/yuk/` altındaki her koşumda `ozet.csv` hedef adını,
gerçekleşen tekrarları, hataları, en yavaş ölçümü ve bütçe oranını
gösterir. Bir kapıda bütçe oranı yüksekse aynı dizindeki konuk seri
işaretlerini ve konak zamanlayıcı ölçümünü karşılaştırın. Örneğin
ARM64 bilet deneyi, artan konuk sayacıyla birlikte uzun konak
çalıştırma beklemesi kaydetti.

## Kurulu x86_64 QEMU masaüstü

1. Yerel Oturum ekranında hesap adını ve parolayı ayrı ayrı girin.
   Super+L ile kilitleyin ve parolanızla açık pencerelere dönün.
2. Alt+F1 menüsündeki Dosyalar'dan bir deneme dosyasını Delete ve E
   ile çöpe taşıyın. F7 çöp kutusunu açar, F8 seçili dosyayı
   özgün konumuna döndürür. Dosyaları kalıcı silmek için F9 ve E
   kullanılır. Esc onayı iptal eder.
3. Bir ZIP veya TAR dosyasını Enter ile açın. Bir üye seçip Enter
   ile arşivin bulunduğu dizine çıkarın. Aynı adlı hedef varsa
   arşiv yöneticisi bunu bildirir. Dosyalar'da Ctrl+F ile dizinde ad
   araması, F2 ile içerik araması yapılabilir.
4. Görev Yöneticisi'nde bir deneme sürecinin CPU payını ve
   ayrılmış 4 KiB çerçeve sayısını izleyin. Delete ve Enter ile
   sonlandırdığınızda fiziksel çerçeveler serbest kalır.
5. Ayarlar'dan tema, yazı ölçeği, klavye düzeni, saat dilimi ve
   boşta ekran süresini değiştirin. Yönetici hesabında F12 ile
   açılış ESP'sindeki `AYAR.TXT` düzenleyicisini açın. Bir
   geçersiz değerle hata iletisini, geçerli değerle yeniden açılış
   sonrasında ayarı kontrol edin.
