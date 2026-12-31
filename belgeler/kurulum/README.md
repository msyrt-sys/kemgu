# KEMGU'yu derle

Depoyu Git ile indir veya açtığın kaynak kopyasında `Makefile` ile
`tohum` dizininin yan yana olduğu klasöre gir. Boş bir çalışma kopyası
kullan. Python 3.11 veya üstünü seç. Aşağıda yalnız kendi sisteminin
adımlarını izle, sonra [ilk programı çalıştır](#ilk-program).

Linux'ta tüm sanal adımları aynı sırayla sınamak için kaynak kopyasında
`make kurulum_komutlari` çalıştırabilirsin. Araç son commit'i
`git clone --no-hardlinks` ile yerel olarak kopyalar. Boş bir ev dizini
kullanır. Yönetici yetkisi ve gerçek aygıt gerektiren blokları sayıp
atlar. Paketleri önceden kur. LSP denemesi açılış ve kapanış iletilerini
standart girdiden gönderir.

## Linux x86_64 ve Linux ARM64

Ubuntu terminalini aç. İşlemcin x86_64 ise x86_64, ARM64 ise aarch64
tohumu otomatik seçilir. İki sistemde de paketler ve komutlar aynıdır.
Paketlerin kurulması yönetici yetkisi ister. Derleme normal kullanıcıyla yapılır.

<!-- kurulum linux paket -->
```bash
sudo apt-get install bash coreutils diffutils grep sed git make python3 clang gcc binutils libc6-dev file llvm lld ovmf
```

<!-- kurulum linux derle -->
```bash
make all build/kdl_runtime.o
```

`build/kemgu` ve `build/kdl_runtime.o` oluşmalı. İlk kurulumda Clang
depodaki LLVM kodunu bağlar. Ortaya çıkan derleyici kendi kaynağını derler.

## Windows x86_64

MSYS2'nin **UCRT64** terminalini aç. Depo köküne geç. Paketleri kur.

<!-- kurulum windows paket -->
```bash
pacman -S --needed bash coreutils diffutils grep sed git file mingw-w64-ucrt-x86_64-make mingw-w64-ucrt-x86_64-gcc mingw-w64-clang-x86_64-clang mingw-w64-clang-x86_64-compiler-rt mingw-w64-ucrt-x86_64-python
```

Aynı terminalde devam et. Yeni terminal açarsan iki `export` satırını tekrarla.

<!-- kurulum windows derle -->
```bash
export PATH=/clang64/bin:/ucrt64/bin:$PATH
export PYTHONUTF8=1
mingw32-make all build/kdl_runtime.o
```

`build/kemgu.exe` ve `build/kdl_runtime.o` oluşmalı. Aşağıdaki örnekte
MSYS2 çalıştırılabilir dosyanın uzantısını kendisi bulur.

<a id="ilk-program"></a>

## İlk program

Depo kökünde kal. [İlk programın kaynağını ve üç komutu](../../README.md#ilk-program)
sırayla uygula. `ilk.kem` adında bir dosyan varsa önce yedekle.
`--llvm` ara kodu üretir. Son komut önce `42`, örnekteki değişiklikten
sonra `21` yazmalı. Ardından [dil kitabına](../kitap/01-baslangic.md)
geçebilir veya Linux'ta [işletim sistemini açabilirsin](qemu.md).

## Linux'ta derleme kipini seç

İlk programı değiştirdikten sonra depo kökünde
`python3 -B tools/derleme/derle188.py ilk.kem --kip gelistir -o build/ilk`
çalıştır. Sonra `./build/ilk` ile sonucu dene. Geliştirme kipi Clang'a
`-O0` verir. Tip denetimi, sıfıra bölme, kaydırma, dizi ve vektör
sınır denetimleri korunur. [Linux paketini](../Kurulum_Paket.md) kurduysan
`"$HOME/.local/kemgu/kemgu" --gelistir derle ilk.kem -o ilk` veya
`"$HOME/.local/kemgu/kemgu" --gelistir calistir ilk.kem` kullan.
Bu seçenek paket başlatıcısına aittir. İki yolun denetimlerini
[aynı sınama](../../tests/derleme188/kapi.py) karşılaştırır.

Çalışma hızını ölçerken veya dağıtım için paketlerken olağan
`-O2` yolunu kullan. Depo aracı varsayılan olarak `--kip tek` kullanır.
Büyük dosyalarda `--kip parca -j4` dört bağımsız nesne üretir.
`--kip thin -j4` bağlarken parçalar arasında satır içi almayı da dener.
Bu iki deneysel kip aynı sürümden clang, llvm-split ve ThinLTO için
ld.lld gerektirir. En fazla sekiz işçi seçebilirsin. Küçük dosyalarda
bölme maliyeti kazancı aşabilir. Kök yapımın ayarları değişmez.

Araç nesneleri `build/ir188` altında saklar. `--temiz` o çağrıda
önbelleği okumaz ve yazmaz. Kapılarda da aynı davranış için
`KEMGU_IR_ONBELLEK=0` kullan. Her çağrıda kaynak yeniden denetlenir,
IR üretilir ve program yeniden bağlanır. ThinLTO'da tüm nesneler
hazır olsa bile bağlama zaman alabilir.

## VS Code ve dil sunucusu

1. [Uzantı klasörünü](../../tools/editor/vscode-kemgu) Linux'ta
   `~/.vscode/extensions/` veya Windows'ta `%USERPROFILE%\.vscode\extensions\`
   altına `vscode-kemgu` adıyla kopyala. İçinde `extension.js` olmalı.
2. VS Code'u yeniden başlat. Güvendiğin depo klasörünü aç. Kullanıcı ayarlarında
   `kemgu.serverPath` değerini ürettiğin ikilinin **mutlak** yoluna ayarla.
   Örneğin Linux'ta `/home/ada/kemgu/build/kemgu`, Windows'ta
   `C:\kemgu\build\kemgu.exe`. Yalnız dosya yolunu gir.
3. Pencereyi yeniden yükle. `ilk.kem` dosyasını aç. Bir parantezi silip
   Sorunlar paneline bak, ardından değişikliği geri al. Ayar boşsa sunucu
   kapalı kalır. Uzantı sunucuyu kendisi başlatır.

Başka bir LSP istemcisinde dosya uzantısını `.kem`, dili `kemgu`, aktarımı
standart girdi ve çıktı olarak ayarla. Depo kökünden çalışan istemci için
başlatma komutu aşağıda. Elle başlatırsan istemci iletisi bekler.

<!-- kurulum ortak sunucu -->
```bash
./build/kemgu --lsp
```

## İlk hatayı bul

| Gördüğün belirti | Yapılacak işlem |
|---|---|
| Make hedef bulamıyor | Kaynak köküne dön. Windows'ta UCRT64 terminalini ve `mingw32-make` adını kullan. |
| Clang bulunamadı | Paket satırını kontrol et. MSYS2'de Clang64 yolunu öne al. |
| Tohum bulunamadı veya özeti uyuşmuyor | İşlemciyi ve işletim sistemini kontrol et. Güvendiğin aynı sürümün tam kopyasını edin. Özet kontrolünü atlama. |
| Bağlama sırasında `kdl_runtime.o` bulunamadı | Sistemine ait derleme satırını sonuna kadar çalıştır. Önceki hatayı giderip yeniden dene. |
| Türkçe adlar bozuk | Dosyayı UTF-8 kaydet. Windows'ta terminalin iki ortam ayarını yinele. |
