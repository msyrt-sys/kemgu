# Linux paketinden ilk program

Bu yerel provada Linux için hazırlanmış dil arşivini ve iki konuğu
içeren sistem arşivini boş bir dizine koy. Dosya adındaki mimari
bilgisayarınla aynı olmalı. Aday yayımlanmadı. Arşiv içindeki SHA256SUMS
aktarım hatalarını gösterir. Kaynağı doğrulamak için ayrıca güvenilir
bir imza gerekir.

Ubuntu üzerinde Python 3.11 veya yenisi, tar, gzip, coreutils, clang,
lld, libc6-dev ve GCC bağlantı dosyaları gerekir. Sanal makine için
qemu-system-x86, qemu-system-arm ve ovmf paketleri de gerekir.

## Arşivleri aç ve denetle

Komutları aynı terminalde, iki arşivin bulunduğu dizinde sırayla çalıştır.
Her denetimde bütün dosyaların karşısında OK görmelisin. Bir hata varsa dur.

```shell
tar -xzf "kemgu-1.0.0-aday1-$(uname -m)-linux.tar.gz"
tar -xzf kemgu-os-1.0.0-aday1.tar.gz
(cd "kemgu-1.0.0-aday1-$(uname -m)-linux" && sha256sum -c SHA256SUMS)
(cd kemgu-os-1.0.0-aday1 && sha256sum -c SHA256SUMS)
```

## Kur ve dene

Hedef için yönetici yetkisi gerekmez. İlk satırın ardından sürüm numarası
1.0.0-aday1 olmalı. Örnek, altı kutunun her birine yedi kalem koyunca
toplam kaç kalem gerektiğini hesaplar. Denetimden sonra iki kez 42 görürsün.
Son satır derlenmiş programı doğrudan çalıştırır.

```shell
"./kemgu-1.0.0-aday1-$(uname -m)-linux/kur.sh" --hedef "$HOME/.local/kemgu"
"$HOME/.local/kemgu/kemgu" surum
cp "kemgu-1.0.0-aday1-$(uname -m)-linux/ornekler/ilk.kem" ilk.kem
"$HOME/.local/kemgu/kemgu" denetle ilk.kem
"$HOME/.local/kemgu/kemgu" calistir ilk.kem
"$HOME/.local/kemgu/kemgu" derle ilk.kem -o prog
./prog
```

Kendi kaynaklarını kurulum dizininin dışında tut. Yan yana duran modülleri
ana dosyanın yanına koy. Paketteki kitap ve kütüphane başvurusu belgeler
dizininde. Kitabın depo köküne ve geliştirme araçlarına başvuran adımları
kaynak kurulumuna aittir.

## Sistem paketini dene

Bu iki imaj seri kabuk açar. İlk gün kılavuzundaki masaüstü ve ağ
hizmetleri bu pakette yok. Değişiklikler kapanınca kaybolur.
İlk açılışta kemgu> istemini, ikincisinde KABUK_HAZIR satırını bekle.
Her açılıştan sonra aşağıdaki iki konuk satırını tek tek yaz.
Yanıt paket143 olmalı. Sanal makine kapanınca diğerine geç.

```shell
./kemgu-os-1.0.0-aday1/qemu.sh aarch64
./kemgu-os-1.0.0-aday1/qemu.sh x86_64
```

```text
echo paket143
kapat
```

USB bellekle ilgili uyarılar sistem paketindeki USB.md dosyasındadır.
Bu prova fiziksel aygıt kullanmaz.

## Güncelle veya kaldır

Güncellemek için yeni arşivi ayrı dizine aç, özetleri denetle ve yeni
kurucuyu aynı hedefle çalıştır. Etkin sürüm ancak yeni kopya doğrulanınca
değişir. Kurulu dosyayı düzenlediysen önce değişikliklerini yedekle ve
özgün dosyayı geri koy. Kurucu değişmiş dosyayı silmeden durur.

Kaldırmak için açtığın arşivdeki kurucuyu kullan. Örnek kaynağın, derlediğin
program ve açtığın arşivler sende kalır.

```shell
"./kemgu-1.0.0-aday1-$(uname -m)-linux/kur.sh" --hedef "$HOME/.local/kemgu" --kaldir
```
