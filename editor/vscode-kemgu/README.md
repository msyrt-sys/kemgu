# KEMGU

Bir `.kem` dosyası açın. Eklenti Türkçe anahtar sözcükleri renklendirir,
ayraçları kapatır ve girintiyi ayarlar. Güvenilen çalışma alanında
dil sunucusu tanıları Sorunlar paneline gönderir. Aynı belgedeki üst düzey
bir ad için F12 ile tanıma gidin veya F2 ile adı değiştirin.

Linux sürüm paketini varsayılan konuma kurduysanız eklenti
`~/.local/kemgu/kemgu` programını kullanır. Başka bir konum için kullanıcı
ayarlarında `kemgu.serverPath` değerine kurulu başlatıcının mutlak yolunu
yazın ve pencereyi yeniden yükleyin.

Komut paletinde **KEMGU: Bu dosyayı denetle** ve **KEMGU: Bu dosyayı
çalıştır** bulunur. İkisi de dosyayı kaydeder. Çalıştırma için sürüm
paketindeki başlatıcı, clang ve lld gerekir. Yalnızca güvendiğiniz
programları çalıştırın.

Ctrl+Boşluk ile aynı belgedeki adları ve anahtar sözcükleri tamamlayın.
Örneğin işlev parçasında Tab ile adı, parametreleri ve dönüş tipini girip
gövdeye geçebilirsiniz. Etkin belge açılışta önceliklidir.
