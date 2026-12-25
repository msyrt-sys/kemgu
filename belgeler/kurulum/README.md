# KEMGU'yu derle

Depoyu Git ile indir veya açtığın kaynak kopyasında `Makefile` ile
`tohum` dizininin yan yana olduğu klasöre gir. Boş bir çalışma kopyası
kullan. Python 3.11 veya üstünü seç. Aşağıda yalnız kendi sisteminin
adımlarını izle, sonra [ilk programı çalıştır](#ilk-program).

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

Boş bir dizin yerine depo kökünde kal. [Girişteki beş satırı](../../README.md)
`ilk.kem` adıyla UTF-8 olarak kaydet. Bu ad kullanılıyorsa önce dosyanı yedekle.

<!-- kurulum ortak çalıştır -->
```bash
./build/kemgu --llvm ilk.kem > build/ilk.ll
clang -O2 build/ilk.ll build/kdl_runtime.o -o build/ilk.exe
./build/ilk.exe
```

Son komut `42` yazmalı. Artık [dil kitabına](../kitap/01-baslangic.md)
geçebilir veya Linux'ta [işletim sistemini açabilirsin](qemu.md).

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
