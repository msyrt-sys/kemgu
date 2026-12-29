# Ölçümü tekrarlama

Kök dizinde 88c401bf kaynaklarını, clang 18 ve Makefile'ın ürettiği
build/codegen ile build/kdl_runtime_lto.o dosyalarını kullanın.
Aşağıdaki komutlar her deneyde boş bir dizin oluşturur.
MemAvailable 10 GiB altındayken derleme başlatmayın.

    bash tools/derleme/tekrar121.sh

ASan sınaması Linux'ta boruya yazıyor. Panikte abort sonucu −6 ve stderr
tam eşleşmesi aranıyor. Dört erişimin her birinde göze 3 ve boyut 3 bekleniyor.
İki kuşağın karşılaştırması her adayın kendi ikinci ve üçüncü IR çıktısı arasında.
Süreli karşılaştırmada sayaç yok. Dönüşümlü sıra AB, BA diye yedi çift sürer.
Dört döngü önerisi için yama listesi A1 ile başlar, incelenecek adımda kesilir.
İlk üç ara sürümde ikinci kuşak -O1, dördüncüde -O0 ile kuruldu.
Sesin süresi ölçülen ikilileri her iki yolda clang -O3 ile üretilir.

B için tepe bellek ayrı birer /usr/bin/time çalıştırmasının KiB değeridir.
C6 ve C7 için yedi çiftte wait4 tepe değerlerinin ortancası alınır.
D için bildirim ve tanım çakışmaları testteki gibi temizlendikten sonra
opt doğrulaması ve clang -O0 nesne üretimi yapılır. IR baytları temizleme öncesi.
Uyum deneyi A1–A4, B, C6 ve eşik altında kalan C7'yi birleştirir.
D bu kopyanın ürettiği dosyalara ayrıca uygulanır.
Son adımda aynı denetimler C7 dışarıda bırakılarak tekrarlanır.
Varsayılan CPU 16. CEKIRDEK ile hızlı bir çekirdek seçilebilir.
Yeniden koşumda eski deney dizinlerinin üzerine yazılmaması için
kur121.py ve ir121.py var olan aday dizinini reddeder.
