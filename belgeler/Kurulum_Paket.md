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

## Düzenleyiciyi bağla

Dil arşivindeki `editor/kemgu.vsix` dosyasını VS Code ile yerel olarak
kurabilirsin. Dil paketindeki `belgeler/Duzenleyici.md`
tanıları, komutları ve diğer düzenleyicilerin ayarlarını anlatır.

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

## İşlem yarıda kalırsa

Aynı hedefle komutu yeniden çalıştır. Yazma izni hatası aldıysan önce
iletiye konu olan dizinin iznini düzelt. Kurucu yarım kopyayı temizler,
hazır kopyayı tekrar doğrular ve bekleyen silmeyi tamamlar. Gizli
`.kemgu-islem-*` dizinini elle silme. Bu yöntem süreç kesintilerini
kapsar. Elektrik kesintisinde diske yazılmış verilerin sağlamlığını
garanti etmez.

Hedef adının başında `-` veya yolun içinde `..` kullanma. Hedefin kendisi
simgesel bağ olamaz. Üst dizin bağsa kurucu gerçek hedefi gösterir.
Aynı hedefte ikinci komut kilidi bekler. Kurucu bozuk paketi hedefi
açmadan reddeder. Hiç kurulmamış bir hedefte kaldırma isteği
“Kurulum bulunamadı” ile sonuçlanır.

Eski bir sürüme döndüğünde kurucu uyarı verir. O sürümün dizininde
kendi dosyaların kalmışsa iletide gösterilen dizini kurulum dışına taşı,
sonra yeniden dene. Kaldırma, senin oluşturduğun hedef dizinini korur.
Kurucunun oluşturduğu hedef boşalınca kaldırılır. Dosya sistemi kullanıcı
özniteliklerini desteklemiyorsa son iki dizin silme adımı arasındaki
kesintide boş hedef kalabilir.

## Davranışlar nasıl sınanıyor?

Depodaki `calistir_surum143` provası aşağıdaki denemeleri çalıştırır.
Paket denemelerini `tests/surum143/` altındaki `prova.py`, `oturum.py` ve
`konuk.py` yürütür. Aynı dizindeki `kurtarma.py`, `Kurucu` sınıfının
denemelerini hem dash hem bash ile çalıştırır.

| Davranış | Deneme |
| --- | --- |
| İki arşivde dosya listesi, özetler ve kurulum belgesi eşleşir | `prova.denetle`, `oturum.belge` |
| Geçici evde sürüm, denetim ve iki kez 42, kurulu kitap ve kütüphane belgeleri | `oturum.belge` |
| Yan yana modüller, standart kütüphane, derleme hatasında eski programın korunması ve eksik araç tanıları | `oturum.programlar` |
| İki konukta istem, paket143 yanıtı ve kapanış, sonrasında değişmeyen imajlar ve USB uyarısı | `konuk.konuk`, `oturum.belge` |
| Doğrulama öncesi etkin sürüm korunur. Değişmiş dosya, kullanıcı dosyası ve yabancı bağ ezilmez | `oturum.guncelle`, `Kurucu.test_a3_etkin_degisti` |
| Kaldırma kaynak, program ve arşivleri bırakır. Önceden açılmış hedef korunur | `oturum.guncelle` |
| Yazma izni ve yarım kopya düzeltilebilir. Bozuk paket dizin açmaz | `Kurucu.test_a1_salt_okunur`, `Kurucu.test_a1_kopya`, `Kurucu.test_a2_bozuk` |
| Hazır sürüm yeniden doğrulanır ve kopyalanmaz | `Kurucu.test_a3_yeniden_dogrula`, `Kurucu.test_a3_yeniden_kopyalama`, `Kurucu.test_a3_kayitsiz_hazir` |
| Sürüm içindeki kullanıcı dosyası korunur. Geri dönüş uyarı verir | `Kurucu.test_a4_kullanici`, `Kurucu.test_a4_notu_geri_tasi`, `Kurucu.test_c9_donus` |
| Kilidi beklerken hedef silinir veya yeniden açılır | `Kurucu.test_b5_kilit`, `Kurucu.test_b5_yeni_dizin` |
| Hedef yolu, Python ortamı, UTF-8 özet, bulunmayan kurulum ve çıktı dizini | `Kurucu.test_c6_ust`, `Kurucu.test_c7_ortam`, `Kurucu.test_c7_tani` |
| QEMU başlatıcısının çalışma dizini, bağ, CDPATH, argüman ve eksik paket tanıları | `Kurucu.test_c8_qemu` |
| Kurma, güncelleme ve kaldırmada her taşıma ve silme sonrası iki yeniden deneme sırası | `Kurucu.test_d10_kesintiler` |
