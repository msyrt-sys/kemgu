# Linux paketinden ilk projeye

Bu yerel adayla ilk programını çalıştırıp iki dosyalı bir projeyi derleyeceksin.
Depo, Git, make, ağ ve yönetici yetkisi gerekmez. Arşivi yalnız güvendiğin
bir kaynaktan al. İçindeki sağlama listesi aktarım hatalarını gösterir.
Paket imzalanmadı.

Arşiv aynı işlemci mimarisi ve uyumlu glibc bulunan Linux içindir.
Python 3.11 veya yenisi, tar, gzip, GNU coreutils, Clang 15 veya yenisi,
LLD, C geliştirme dosyaları ve GCC bağlantı dosyaları gerekir.
Ubuntu'da son üçü için `lld`, `libc6-dev` ve `gcc` paketlerine bak.
Sınanan ortam ARM64 ve Clang 18.1.3.

## x86_64 çapraz arşivi

Bu arşivde derleyici bir ELF nesnesidir. Aşağıdaki kurulum bloğunda
`kur.sh` satırı yerine `python3 -IB "$paket/bagla.py" --hedef "$HOME/.local/kemgu"`
çalıştır. Bu adım çalışma zamanını yerel C başlıklarıyla derler,
derleyiciyi bağlar ve aynı kurucuyu çağırır. Kaldırma komutu değişmez.
ARM64 üzerinde yalnız ELF denetimi yapıldı.

## Arşivi aç ve kur

Yalnız arşivin bulunduğu boş bir klasörde başla. Bütün adımları aynı
terminalde sırayla uygula. Hata görürsen dur. İlk üç komut arşivi açar
ve her dosyayı denetler. Son satırda `1.0.0-aday1` görmelisin.

```shell
paket="kemgu-ilk-1.0.0-aday1-$(uname -m)-linux"
tar -xzf "$paket.tar.gz"
(cd "$paket" && sha256sum -c --quiet SHA256SUMS)
"./$paket/kur.sh" --hedef "$HOME/.local/kemgu"
export PATH="$HOME/.local/kemgu:$PATH"
kemgu surum
```

Komutları hatırlamak için `kemgu --help` yaz.
Yeni terminal açtığında yalnız `export PATH` satırını tekrarla.
Kurucu kabuk ayarlarını değiştirmez. Var olan yabancı dosyayı veya
bağı korur. Başka bir hedef seçersen komut yolunu da ona göre ayarla.

## İlk programı çalıştır

Örneği kurulumun dışında düzenle. Biçimleyici sonucu ekrana yazar.
Denetimde `OK`, ardından iki kez `42` görmelisin. İkinci sonuç,
kaydettiğin programı doğrudan çalıştırınca gelir.

```shell
cp "$paket/ornekler/ilk.kem" ilk.kem
kemgu bicim ilk.kem
kemgu denetle ilk.kem
kemgu calistir ilk.kem
kemgu derle ilk.kem -o ilk
./ilk
```

Altı kutunun her birinde yedi kalem var. `ilk.kem` içindeki `6` yerine
`3` yazarsan `kemgu calistir ilk.kem` bu kez `21` verir.
Biçimi dosyaya uygulamak için `kemgu bicim ilk.kem --yaz` kullan.

## Kitaplığı ve projeyi dene

İlk örnek sıralı dizide 4 değerinin sınırlarını bulur. Çıktısı `1` ve `3`.
Sonra `ana.kem` komşusu `tutar.kem` içinden indirimli toplamı çağırır.
İki ürünün birim fiyatı önce 15, sonra 20. Yüzde on indirimle
`27` ve `36` görmelisin.

```shell
kemgu calistir "$paket/ornekler/sirala.kem"
cp -R "$paket/ornekler/proje" proje
kemgu derle proje/ana.kem -o hesap
./hesap
```

## VS Code ile çalış

Eklentiler menüsünden **VSIX'ten Yükle** komutunu seç.
Açtığın arşivdeki `editor/kemgu.vsix` dosyasını göster.
Eklenti, `.kem` dosyaları için söz dizimi kurallarını ve dil sunucusu
istemcisini içerir. Güvendiğin proje klasörünü aç. Eklentinin
çalışması için çalışma alanına güvenmen gerekir.

`editor/settings.json` içindeki alanları kendi **kullanıcı ayarlarına**
ekleyebilirsin. Mevcut ayar dosyanı koru. Boş `kemgu.serverPath`,
ev dizinindeki `.local/kemgu/kemgu` programını seçer. Başka yere
kurduysan başlatıcının mutlak yolunu yaz. Sonuna `--lsp` ekleme.
Pencereyi yeniden yükle ve `proje/ana.kem` dosyasını aç.
Komut paletinden **KEMGU: Bu dosyayı denetle** komutunu çalıştır.
Kaldırırken eklentiyi ayrıca kaldır ve eklediğin ayarları geri al.

## Bir şey ters giderse

`clang --version` ilk satırında sürümü gösterir. Clang yoksa veya eskiyse
uygun sürümü komut yolunun başına al. Bağlayıcı yoksa `ld.lld` komutunu
kontrol et. Kaynak denetleme, biçimleme ve dil sunucusu bu iki aracı gerektirmez.

## Kaldır

Açtığın arşivin kurucusunu kullan. Kaynakların ve derlediğin programlar kalır.
Kurulu bir dosyayı değiştirdiysen kurucu durur. Değişikliklerini yedekleyip
özgün dosyayı geri koy. Yarım kalan işlemi aynı komutla sürdür.

```shell
"./$paket/kur.sh" --hedef "$HOME/.local/kemgu" --kaldir
```
