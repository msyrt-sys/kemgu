# Kabuk komut dizini

Adı sayfada ara. Her başlığın altında önce x86_64 seri kabuğuna
yazacağın yardım sorgusu, sonra konuğun verdiği yanıt var.
Bu sorgular diske yazmaz, bağlantı açmaz ve program başlatmaz.
İmajda bulunmayan bir programın sorgusu `HATA bu imajda yok` yanıtını verir.
İşlem yapan örnekler için [ilk oturumu](README.md) izle.

## Kısa yazımlar

- `gecmis` yerine `geçmiş` de yazabilirsin.
- `yeniden` yerine `yeniden_baslat` de yazabilirsin.

ARM64 üzerinde `ayir` bir paylaşımı ya da `/mnt/<ad>` bağını ayırır.
[ARM64 örneklerinde](arm.md) bağlı paylaşım olmadığında ne olacağını görebilirsin.

## ag

```oturum
> yardim ag
ag adres IPv4 ve IPv6 adreslerini, ag durum kirayı, ag sayac protokol sayaçlarını, ag baglantilar TCP ve UDP uçlarını, ag istatistik arayüz sayaçlarını gösterir. x86 ag phy Intel bağlantı durumunu, hızı ve çift yönlülüğü, RTL8139 için bağlantı durumunu bildirir. ag ntp <ip> saati eşitler. ag dhcp sunucu ve ag dns sunucu yerel ağa hizmet verir. ARM'da ag dhcp istemci kira alır. ag tcp liste x86 ve ARM bağlantı yuvalarını, ag tcp <yuva> Reno pencere ve tekrar değerlerini gösterir. x86 ag tcp nagle ve ag tcp gecikmeli, ac veya kapat ile yeni bağlantıları ayarlar. ag ayarla <adres/önek> <geçit> sabit adres verir. ag arayuzler arayüzleri, ag arp komşu makineleri listeler. ag dns temizle saklanan DNS yanıtını siler. Öteki alt komutlar KEMGU_OS_Ag.md sayfasındadır.
```

## aktar

```oturum
> yardim aktar
aktar al <URL> <dosya> indirir. aktar ver <port> <dizin> HTTP sunar.
```

## alanla

```oturum
> yardim alanla
alanla [-F ayırıcı] -f ifade_dosyasi [dosya] bir alanı yazdırır veya sütunu toplar.
```

## ara

```oturum
> yardim ara
ara [-niv] <desen> [dosya] eşleşen satırları gösterir.
```

## arka

```oturum
> yardim arka
arka N duraklatılan işi arka planda sürdürür.
```

## arsiv

```oturum
> yardim arsiv
arsiv liste ve arsiv ac tar, tar.gz ve ZIP okur. arsiv olustur hedef.tar kaynak... USTAR, hedef.zip ile --sakli veya --deflate ile sabit Huffman ZIP yazar.
```

## ayarla

```oturum
> yardim ayarla
ayarla AD=deger bir kabuk değişkeni tanımlar. $AD değerini, $? son çıkış kodunu verir. x86 ekranında ISTEM kabuk istemini belirler.
```

## ayarlar

```oturum
> yardim ayarlar
ayarlar [pencere veya yaz anahtar=deger ...] kurulum ayarlarını listeler ve geçerli değişiklikleri hemen uygular. ayarlar denetle <dosya> bir .cfg ayar dosyasının veya .dat oturum kaydının geçerli olduğunu sınar, hiçbir şeyi değiştirmez.
```

## ayna

```oturum
> yardim ayna
ayna kur iki PCI VirtIO diskinde ayna kurar. ayna durum etkin üyeleri ve arka plan ilerlemesini gösterir. Üye numarası 0 veya 1 olur. ayna ayir numara üyeyi aynadan çıkarır. ayna esitle numara üyeyi günceller, sona arka eklenirse bunu arka planda yapar. ayna oku sektör o sektördeki metni yazar. ayna yaz sektör metin sektörün eski içeriğini siler, yalnız deneme diskinde kullanın.
```

## bag

```oturum
> yardim bag
bag -s <hedef> <ad> yazılabilir ext2 bölümünde sembolik bağ oluşturur.
```

## bagla

```oturum
> yardim bagla
bagla yaz <bölüm> veya bagla --yazilabilir <bölüm> veri bölümünü yazmaya açar. bagla ext2 <bölüm> /mnt/<ad> salt okunur bağlar. ext2-rw x86 ve ARM’da yazar. x86'da bagla fat32 <bölüm> /mnt/<ad> FAT32'yi salt okunur bağlar. x86 ve ARM'da bagla ext3 iç günlüğü oynatıp salt okunur bağlar. ext3-meta, temiz iç JBD günlüğüne kip ve sahiplik değişikliklerini yazar. bagla ext4 ve FAT12/16 için bagla fat x86’da salt okunur bağlar. bagla iso, ISO9660 ve Joliet'i x86'da ATAPI portundan, ARM'da VirtIO bölümünden okur. bagla 9p <etiket> /paylasim x86 UEFI ve ARM virtio-mmio üzerinde paylaşım bağlar. x86 bagla 9p-ayir /paylasim, ARM ayir /paylasim ile ayırır. Konakta yazma açıksa paylaşımda yaz, mv ve sil çalışır.
```

## bas

```oturum
> yardim bas
bas [-n sayı] [dosya] girdinin başındaki satırları gösterir.
```

## base64

```oturum
> yardim base64
base64 kodla veya base64 coz bir dosyayı Base64 ile dönüştürür. çöz yazımı da geçerlidir.
```

## baslat

```oturum
> yardim baslat
baslat <ad> [argüman] program arar. Sona & eklenirse arka planda çalışır. baslat masaustu pencereleri, baslat masaustu terminal [1–16] terminal oturumlarını (Alt+Tab ile geçiş, başlığı çift tıklayarak büyütme), baslat masaustu terminal [1–8] --tam-ekran 1280×800 masaüstünü açar, baslat masaustu izleyici sistem grafiğini açar. Dosyayı dizin satırına sürüklemek taşır. Pencerenin sağ alt köşesi boyutlandırır. x86 görev çubuğu saat, ağ ve ACPI güç durumunu gösterir. ARM’da baslat masaustu oturum, RAMFB ve virtio-tablet ile masaüstünü açar. baslat masaustu ayarlar, RAMFB üzerinde Ayarlar panelini açar.
```

## bekle

```oturum
> yardim bekle
bekle %N işin çıkış kodunu $? içine koyar. x86 kabuğu bekle <pid> biçimini de kabul eder.
```

## bicimle

```oturum
> yardim bicimle
bicimle fat32 veya ext2, bağlı olmayan veri bölümüne yeni dosya sistemi yazar. 4 KiB bloklu ext2 üst sınırı 128 MiB'dır. baslat bicimle --ham kabuğun biçimlendirme girdisini işler. bicimle --metin <biçim> [değer...] metin ve sayıları biçimler.
```

## bildir

```oturum
> yardim bildir
bildir metin komutu, kabuk betiğinden aynı kullanıcının masaüstüne en çok 96 UTF-8 bayt gönderir.
```

## bilgi

```oturum
> yardim bilgi
bilgi süreyi, boş belleği, süreçleri, diskleri, kesmeleri ve giriş durumunu gösterir.
```

## bolum

```oturum
> yardim bolum
bolum durum doğrulanmış KEMGU bölümünün yolunu, GUID değerini, boş ve dolu küme sayılarını gösterir. İç disklerde yalnız bu bölümün veri alanına yazılır. Kabul ve ret sayaçları tüm iç diskler içindir. Son boşaltma başarılı olduğunda o andaki kabul sayısını, hata durumunda -1 gösterir.
```

## bolumle

```oturum
> yardim bolumle
bolumle listele <aygıt> GPT kopyalarını doğrular. bolumle olustur <aygıt> <ilk LBA> <sektör> çiftleriyle yeni GPT yazar. bolumle buyut <aygıt> <no> <sektör> bağlı olmayan veri bölümünün toplam uzunluğunu artırır.
```

## bul

```oturum
> yardim bul
bul <yol> -ad, -tip, -tur, -boyut ve -yeni ile girdileri süzer. -tip f veya dosya dosyaları, -tip d veya dizin dizinleri seçer. baslat bul [--sinir sayı] [-i veya -E veya --regex] <desen> [dosya...] eşleşen satırları numaralandırır.
```

## cal

```oturum
> yardim cal
cal <dosya.wav> [0..100] bir PCM WAV dosyasını çalar.
```

## calistir

```oturum
> yardim calistir
Programı veya .ks betiğini çalıştırır. -x betik adımlarını ve satır numaralarını yazar. -e betiği ilk hatada durdurur.
```

## cat

```oturum
> yardim cat
cat <dosya> içeriği ekrana yazar.
```

## cd

```oturum
> yardim cd
cd [yol] çalışma dizinini değiştirir.
```

## cevir

```oturum
> yardim cevir
cevir kaynak hedef standart girdideki baytları iki küme arasında eşler.
```

## cikis

```oturum
> yardim cikis
Açık oturumu kilitler ve kabuk geçmişini, ortamını ve panosunu temizler.
```

## ciz

```oturum
> yardim ciz
baslat ciz çizgi, dikdörtgen, daire ve örnek metni çizer. Q ile çıkın.
```

## cokme

```oturum
> yardim cokme
cokme rapor tanı ESP’sinde saklanan son panik nedenini, yazmaçları ve günlük sonunu yöneticiye gösterir.
```

## cozumle

```oturum
> yardim cozumle
cozumle <ad> IPv4 adresini çözer ve yanıtı TTL süresince saklar. ag dns tcp <IPv4> çözümleyiciyi seçer, ag dns tcp kapat DHCP çözümleyicisine döner. cozumle --aaaa <ad> ve cozumle --ters <IP> seçilen TCP çözümleyicisinden AAAA ve PTR kaydı alır.
```

## cozumle6

```oturum
> yardim cozumle6
cozumle6 <ad> <DNS-IPv6> bağlantı-yerel DNS eşinden AAAA kaydı okur.
```

## cp

```oturum
> yardim cp
cp [-r [--ilerleme]] <kaynak> <hedef> dosyayı veya -r ile dizini kopyalar.
```

## daha

```oturum
> yardim daha
daha dosya metni sayfalar. Boşluk ileri, b geri, / arama, n sonraki eşleşme, q çıkış.
```

## dayanim

```oturum
> yardim dayanim
x86 seri sayacını dayanim <sn> ile başlatın (1–86400 saniye), dayanim dur ile durdurun. dayanim disk iç disk ve USB yazma sayaçlarını, dayanim klavye Türkçe Q tablosunun denetim satırını yazar.
```

## degistir

```oturum
> yardim degistir
degistir ifade veya degistir -f ifade_dosyasi [dosya] düzenli ifadeyle satır içi değiştirme yapar. Yedekte yakalama grubu numaralarını açar.
```

## df

```oturum
> yardim df
df [yol] toplam, dolu ve boş küme ile küme bayt boyunu gösterir.
```

## diff

```oturum
> yardim diff
diff [-u] [-r] <ilk> <ikinci> iki dosyadaki satır farklarını gösterir.
```

## disa

```oturum
> yardim disa
dışa komutunun ASCII yazımı.
```

## diskler

```oturum
> yardim diskler
diskler aygıtları ve bölümleri listeler.
```

## dokun

```oturum
> yardim dokun
dokun <unix-saniye> <yol> yazılabilir 9P paylaşımında dosyanın içerik değişikliği zamanını belirtilen saniyeye ayarlar.
```

## don

```oturum
> yardim don
dön komutunun ASCII yazımı.
```

## donanim

```oturum
> yardim donanim
donanim rapor --json NVMe, AHCI, HDA ve I219 durumunu gösterir. donanim rapor ayrıntılı aygıt ve firmware bilgilerini listeler, /ev/donanim.txt dosyasına yazar. donanim rapor usb USB veri bölümüne donanim.txt yazar. donanim kaydet <yol> raporu yazar. donanim gonder <ip> <port> kaydı yollar.
```

## dosyalar

```oturum
> yardim dosyalar
baslat dosyalar --pencere [yol] dosya yöneticisini açar. dosyalar: F5 kopyala, F6 taşı, F7 dizin oluştur, Delete sil, Q çık.
```

## du

```oturum
> yardim du
du [yol] bir ağacın ayrılmış baytlarını gösterir.
```

## durum

```oturum
> yardim durum
durum $x { a|b) komut; *) komut; } ilk eşleşen kolu çalıştırır.
```

## duzen

```oturum
> yardim duzen
duzen tr-q|tr-f|us düzeni seçer. tr, tr-q ile aynıdır. Ctrl+Boşluk düzeni değiştirir.
```

## duzenle

```oturum
> yardim duzenle
duzenle --satir dosya satır numaralarıyla açar. .kem ve .ks sözdizimi renkleri. Ctrl+L satır numaraları, Esc ve n ile satıra git, Ctrl+F/B ara, Ctrl+I harf duyarlılığı, Ctrl+H tek/tümü/onaylı değiştir, Ctrl+G satır, Ctrl+Z/Y geri al/yinele, Esc u/y ile çoklu adım, Ctrl+Insert satırı kopyala, Ctrl+V yapıştır, Ctrl+O belge aç, Ctrl+T belge değiştir, Ctrl+S kaydet, Ctrl+Q çık.
```

## dön

```oturum
> yardim dön
dön N işlevi bitirir ve $? durumunu N olarak ayarlar.
```

## dışa

```oturum
> yardim dışa
dışa AD=değer değişkeni alt süreçlerin ortamına ekler.
```

## echo

```oturum
> yardim echo
echo <metin> satırı yazar.
```

## ekran

```oturum
> yardim ekran
ekran kip geçerli çözünürlüğü yazar. QEMU ekranında ekran kip 1024x768 gibi bir değer çözünürlüğü değiştirir; önce masaüstünü kapatın. ekran ozet komutuyla çalışan masaüstünün GOP bölgelerini seri hatta ölçün, ekran ozet liste etkin pencerede içerik yerine sütun başlığını ölçer. ekran ozet için yönetici gerekir.
```

## ext2_buyut

```oturum
> yardim ext2_buyut
ext2_buyut <aygıt> <no> bağlı olmayan temiz ext2'yi mevcut grup sınırı içinde bölüm boyutuna büyütür.
```

## eşleş

```oturum
> yardim eşleş
durum komutunun diğer yazımı.
```

## fark

```oturum
> yardim fark
fark [-u] [-r] <ilk> <ikinci> birleşik farkı, -r ile alt dizinleri gösterir.
```

## find

```oturum
> yardim find
find [yol] [-name desen] bir ağaçta ada göre arar. -ad, -tip, -tur, -boyut ve -yeni süzgeçlerini de kabul eder. -tip f veya dosya yalnız dosyaları, -tip d veya dizin yalnız dizinleri bulur.
```

## fsck

```oturum
> yardim fsck
fsck [--onar] <bağlama noktası> FAT32 zincirlerini denetler ve istenirse sahipsiz kümeleri boşaltır. ext2 boş blok ve inode sayaçlarını salt okunur denetler.
```

## geri_yukle

```oturum
> yardim geri_yukle
geri_yukle [--degistir] USB-yedek.zip [/ev/dosya ...] seçilen veya tüm arşiv üyelerini yazar.
```

## geçmiş

```oturum
> yardim geçmiş
geçmiş veya gecmis komut geçmişini listeler. geçmiş ara metin eşleşen kayıtları gösterir. !n baştan, !-n sondan n. komutu yürütür.
```

## girdisay

```oturum
> yardim girdisay
girdisay 1..20 PS/2 baytlarını sayar. Bu sürede yazılan giriş tüketilir.
```

## giris

```oturum
> yardim giris
giris <ad> parolayı gizli istemde okuyup x86 veya ARM oturumu açar.
```

## gizli

```oturum
> yardim gizli
gizli kok /ram/gizli geçici diski, gizli kok usb varsayılanı seçer. gizli rastgele rapor ile güçlü kaynağı denetler. x86 üzerinde RDSEED veya RDRAND, ARM üzerinde RNDR veya virtio-rng kullanılır. Kaynak yoksa anahtar üretilmez. x86 üzerinde gizli defter uret <MiB> yeni USB veri dizininde /gizli/A.kgd ve B.kgd oluşturur. 1..63 MiB iki yön toplamıdır. Eksik çifti kullanmayın. gizli guven ekle <ad> <pk-dosya> tek eş kaydını değiştirir ve SHA-256 izini gösterir. gizli --kip hibrit a, gizli sec otp a veya gizli sec psk b ile kip ve taraf seçin. gizli dinle <port>, gizli gonder <ip> <port> <metin>, gizli dosya <ip> <port> <yol> ve gizli durum desteklenir. PSK ile tek sorgu için gizli kabuk dinle <port> durum ve gizli kabuk <ip> <port> durum kullanılır.
```

## goster

```oturum
> yardim goster
goster <BMP, PNG, GIF veya JPEG> x86_64 üzerinde 24/32 bit BMP, PNG, ilk GIF karesi ve temel JPEG gösterir. BMP oklarla kaydırılır. x86 goster --pencere PNG, GIF ve JPEG için boyutlandırılabilir pencere açar. ARM RAMFB PNG, GIF ilk karesi ve temel JPEG gösterir. Q ile çıkılır. `goster --metin` düz metni, `goster --html` etiketleri ayıklanmış HTML metnini bir pencerede açar.
```

## grep

```oturum
> yardim grep
grep [-niv] <desen> düzenli ifadeyle eşleşen satırları gösterir.
```

## guncelle

```oturum
> yardim guncelle
guncelle http://ana_makine/paket imzalı ESP paketini boş yuvaya yazar. HTTPS de kullanılabilir. Ham disk bölümlü kurulumlar HTTPS kullanır. guncelle --denetle https://ana_makine/bildirim kanal ve sürüm bilgisini gösterir.
```

## gunluk

```oturum
> yardim gunluk
gunluk [bilgi|uyari|hata] x86 çekirdek iletilerini belirtilen düzeyden itibaren gösterir. UDP gönderimi için EFI ayarında ag_log_duzey aynı alt sınırı uygular.
```

## guven

```oturum
> yardim guven
guven ekle <ca.pem> kullanıcı güven deposuna CA sertifikası ekler. guven listele güvenilen CA kayıtlarının SHA-256 parmak izlerini yazar.
```

## gzip

```oturum
> yardim gzip
gzip dosya [hedef] sabit Huffman ile yazar. Hedef verilmezse dosya.gz kullanılır.
```

## gzip_ac

```oturum
> yardim gzip_ac
gzip_ac dosya.gz [hedef] sıkıştırmayı açar ve CRC32 değerini doğrular.
```

## hassasiyet

```oturum
> yardim hassasiyet
hassasiyet <1..4> fare hızını ayarlar.
```

## hata_durdur

```oturum
> yardim hata_durdur
İçinde çalıştığı betiğin kalanını ilk hatada durdurur.
```

## head

```oturum
> yardim head
head [-n sayı] girdinin başındaki satırları gösterir.
```

## herbiri

```oturum
> yardim herbiri
herbiri [-n adet] komut [argüman...] girdiyi gruplar halinde komutun argümanlarına aktarır.
```

## hesap

```oturum
> yardim hesap
hesap <ifade> üç basamaklı sabit noktalı ondalık hesaplar. hesap --kayan <ifade> dokuz anlamlı basamaklı kayan nokta kullanır.
```

## hesapla

```oturum
> yardim hesapla
baslat hesapla <ifade> parantez ve işlem önceliğiyle tam sayı hesaplar.
```

## indir

```oturum
> yardim indir
Masaüstünün kullandığı --sayfa, --okuyucu, --okuyucu-etiket ve --okuyucu-post kipleri sayfa verisi döndürür. --bildirim boyutu sınırlar. indir [--ilerleme] [--devam] [-k] <url> <dosya> HTTP gövdesini dosyaya yazar. x86_64 ve ARM64 HTTPS ile sertifika doğrulaması yapar. x86_64 aynı kökende kalıcı bağlantı kullanır. -k sertifika doğrulamasını kapatır ve uyarı verir.
```

## islemci

```oturum
> yardim islemci
islemci: no, APIC, tik, ayrı süreç sayısı, boşta yüzde.
```

## isler

```oturum
> yardim isler
isler arka plandaki işlerin numarasını ve durumunu listeler. x86'da süreç yuvası yeniden kullanılsa da son 16 tamamlanan işi gösterir.
```

## islev

```oturum
> yardim islev
islev ad { ile işlevi tanımlayın. Ayrı satırdaki } gövdeyi kapatır.
```

## iz

```oturum
> yardim iz
iz [-c] komut [argüman...] x86_64 ön plan programının biten sistem çağrılarını, argümanlarını ve dönüş değerlerini yazar.
```

## izle

```oturum
> yardim izle
izle <yol> dosyayı veya dizinin doğrudan girişlerini izler. izle -r <dizin> alt dizinleri de izler. izle oku olay kuyruğunu boşaltır, izle durdur izlemeyi bitirir (x86).
```

## kapat

```oturum
> yardim kapat
kapat diskleri eşitler ve sistemi kapatır. x86 açık dosyaları da kapatır. ARM64 için PSCI 0.2 veya 1.0 gerekir.
```

## kaynak

```oturum
> yardim kaynak
kaynak betik.ks [argüman...] betiği geçerli ortamda çalıştırır ve işlevlerini kabuğa yükler.
```

## kedi

```oturum
> yardim kedi
kedi [dosya] dosyayı veya standart girdiyi standart çıktıya kopyalar.
```

## kelime_avi

```oturum
> yardim kelime_avi
kelime_avi [tohum] harf ızgarasını açar. Oklar gezinir, boşluk iki ucu seçer, Esc çıkar.
```

## kemgu

```oturum
> yardim kemgu
kemgu derle [--ayikla] x.kem aynı dizine x.elf yazar. --ayikla işlev adlarını ekler. Var olan x.elf ve x.ll korunur. kemgu --ornekler dizin örnek kaynakları kurar. Bir kaynakla --token, --parse, --check veya --llvm kullanarak ara sonuçları incele.
```

## kes

```oturum
> yardim kes
kes [-d ayırıcı] -f alanlar [dosya] belirtilen alanları yazar.
```

## kesme

```oturum
> yardim kesme
kesme sina vektör kayıt çakışmasını sınar.
```

## kilavuz

```oturum
> yardim kilavuz
kilavuz konular dizini listeler, kilavuz ara <metin> tam metinde arar, ara --kok <sözcük> yaygın ekleri kırpar, kilavuz konu <ad> seçilen konuyu açar (x86).
```

## kilitle

```oturum
> yardim kilitle
x86 kilitle.elf programı kilitle paylasimli|ozel <yol> <ms> ile dosya kilidini alır, verilen süre tutar ve çıkınca bırakır. Çakışmada çıkış kodu 1 olur.
```

## kimlik

```oturum
> yardim kimlik
Geçerli hesap adı ile uid ve gid değerlerini gösterir.
```

## kip

```oturum
> yardim kip
kip <000-777> <yol> yazılabilir ext2, ext3-meta veya 9P yolunun sekizlik erişim kipini değiştirir.
```

## klavye

```oturum
> yardim klavye
klavye tr-q|tr-f|us düzeni seçer. tr, tr-q ile aynıdır. Kurulu masaüstünde Ctrl+Alt+Boşluk düzeni değiştirir.
```

## konsol

```oturum
> yardim konsol
x86 kabuğunda konsol ara metin ekran geçmişinde arar. ARM'da konsol listele ve konsol sec 1–4 sanal konsolları yönetir.
```

## kopyala

```oturum
> yardim kopyala
kopyala <kaynak> <hedef> dosyayı aynı veya farklı bağlama noktasına kopyalar.
```

## kosul

```oturum
> yardim kosul
koşul komutunun ASCII yazımı.
```

## koşul

```oturum
> yardim koşul
koşul -f ve -d dosya türünü sınar. = ve != metin, -eq -ne -lt -le -gt -ge sayısal karşılaştırma yapar.
```

## kullanici

```oturum
> yardim kullanici
kullanici ekle <ad> <uid> <gid> <ev>, kullanici sil <ad> ve kullanici listele. kullanici yonetici <ad> 1 hesabı yönetici yapar, 0 bu yetkiyi alır. Parola ayrı bir istemde yazılır.
```

## kur

```oturum
> yardim kur
kur dogrula kurulu EFI, ayar ve çekirdek imzalarını denetler. kur --liste iç disk adlarını ve 512 baytlık sektör sayılarını gösterir. Boş diskte --onayla seçeneği sondaki onayın yerine geçer. kur [--sifreli] <nvmeN veya sataN> --evet USB veya ağ kurulum ortamından iç diske kurar. --sil mevcut bölümleri kaldırmadan önce SIL ve diskin adını girmenizi ister. --sifreli veri bölümü için parola ister. kur ortak <nvmeN veya sataN> ONAY başka sistemin bulunduğu diskteki boş alana yalnız KEMGU veri bölümü ekler, açılış dosyası kurmaz. Bu işlem diskin bölüm tablosunu değiştirir, önce yedek alın.
```

## log

```oturum
> yardim log
log [sayfa] günlük halkasını gösterir. log kaydet <yol> dosyaya yazar. log gonder <ip> <port> bir anlık görüntü yollar.
```

## ls

```oturum
> yardim ls
ls [yol] adları, ls -l [yol] ayrıntıları gösterir. x86 ekranında ls --renk [yol] tür ve izinleri renklendirir.
```

## masa

```oturum
> yardim masa
masa kayit ac veya kapat ile seri yönetici oturumunda oynatmayı yönetin. masa tus kod unicode durum degistirici ve masa fare x y dugme ile olay gönderin.
```

## masaustu

```oturum
> yardim masaustu
masaustu ac grafik oturumunu başlatır. Terminalde veya seri kabukta masaustu kapat grafik kabuğa döner. Alt+F1 uygulama menüsünü, tek başına Super masaüstü aramasını açar. Dosyalar ve Düzenle içinde Ctrl+Shift+O son dosyaları listeler. Super+F1 Masaüstü Yardım penceresini, Super+V son 20 pano kaydını açar. PrintScreen tam ekranı, Alt+PrintScreen etkin pencereyi kaydeder. Shift+PrintScreen fareyle alan seçer. PNG dosyaları /ev/Resimler altında oluşur. Son PNG panoya alınır ve Dosyalar içinde Ctrl+V ile yapıştırılır. Hesap makinesi ve Görev yöneticisi menüden açılır. Tanı açıkken Günlükler, ESP açılış kayıtlarını ve UDP durumunu gösterir. Görev çubuğundaki saate tıklayarak aylık takvimi açın. Super+Ok, odaktaki pencereyi yarım ekrana döşer. Yatay ve dikey okları birleştirince pencere çeyreğe yerleşir. Dosyalar içinde USB dizininde F3 diski güvenle çıkarır. Ayarlar'da F5 parlaklığı, F6 boşta ekran süresini değiştirir.
```

## mavlink

```oturum
> yardim mavlink
mavlink kopru 1 2 --kip psk veya otp ile ARM yardımcı bilgisayarını başlatır. Uçuş ve telsiz için farklı UART seçin. x86 üzerinde mavlink izle, mavlink komut 512 30 veya mavlink komut param kullanın. 512 için geçerli ileti numaraları 0, 1, 24, 30, 33 ve 147'dir. Hedef için --hedef 2 42 eklenebilir. mavlink izle --ham ham veriyi gösterir. mavlink izle --kaydet ayrı OTP defteriyle ucus.kgl yazar.
```

## merhaba

```oturum
> yardim merhaba
merhaba uygulaması ELF yürütme örneğidir.
```

## mkdir

```oturum
> yardim mkdir
mkdir <yol> dizin oluşturur.
```

## mv

```oturum
> yardim mv
mv <kaynak> <hedef> dosyayı taşır.
```

## nc

```oturum
> yardim nc
nc <adres> <port> akışı standart girdiye ve çıktıya bağlar. nc -d <port> dinler. -u UDP seçer, -z milisaniye beklemeyi sınırlar.
```

## notlar

```oturum
> yardim notlar
notlar ekle <başlık> <etiket> <metin> bir not kaydeder. notlar listele [--markdown] [etiket] süzer ve isteğe bağlı olarak Markdown biçimlerini gösterir. notlar ara <metin> başlık, etiket ve içerikte arar. Uzun sorgularda .notlar.idx dizinini kullanır.
```

## oku

```oturum
> yardim oku
oku AD klavyeden veya oku AD < dosya ilk satırı okuyup AD değişkenine yazar. iken oku AD { komut } < dosya satırları döngüde işler.
```

## okubag

```oturum
> yardim okubag
okubag <ad> ext2 sembolik bağının sakladığı hedefi yazdırır.
```

## oldur

```oturum
> yardim oldur
oldur -SONLANDIR <pid> kabuk çocuğunu sonlandırır. Diğer sinyaller -DURDUR, -SURDUR ve -KULLANICI1.
```

## on

```oturum
> yardim on
on N işi ön plana alır ve çıkış kodunu toplar. Ctrl+Z ön plan işini duraklatır.
```

## oncelik

```oturum
> yardim oncelik
oncelik <1-16> <program> [argüman] zaman dilimi ağırlığını ayarlar (x86).
```

## onplan

```oturum
> yardim onplan
onplan %N işi ön plana alır ve çıkış kodunu toplar.
```

## ortam

```oturum
> yardim ortam
ortam kabuk değişkenlerini AD=deger biçiminde listeler.
```

## ozet

```oturum
> yardim ozet
ozet sha256 veya ozet md5 dosya özetini gösterir.
```

## paket

```oturum
> yardim paket
paket guncelle <url veya dizin> depoyu okur. liste, bilgi, kur ve kaldir paketleri yönetir.
```

## parola

```oturum
> yardim parola
Açık oturumun parolasını değiştirir. Eski parola ve yeni parolanın tekrarı gerekir.
```

## pci

```oturum
> yardim pci
pci yapılandırma alanını ve BAR eşlemelerini gösterir.
```

## ping

```oturum
> yardim ping
ping <adres> [adet [aralik_ms [zaman_asimi_ms]]] ICMP yanıtlarını ve RTT değerlerini ölçer.
```

## ping6

```oturum
> yardim ping6
ping6 <IPv6-adresi> bağlantı-yerel eşi sınar.
```

## profil

```oturum
> yardim profil
profil baslat örneklemeyi açar. profil durdur ve profil oku örnekleri raporlar.
```

## ps

```oturum
> yardim ps
ps süreç durumlarını listeler. ps -kaynak CPU süresini, bellek baytını, açık tanıtıcıları ve ağırlığı ekler (x86).
```

## pwd

```oturum
> yardim pwd
pwd çalışma dizinini gösterir.
```

## resim

```oturum
> yardim resim
resim kucult, kirp, dondur ve aynala görüntüyü .bmp veya .png hedefe yazar. resim kaydet png kaynağı tam boyutlu PNG olarak kaydeder.
```

## rm

```oturum
> yardim rm
rm -r <yol> açılış verisi veya /ram altında bir dizini içindekilerle siler. -r zorunludur. Tek dosya için sil kullan.
```

## rmdir

```oturum
> yardim rmdir
rmdir <yol> boş dizini kaldırır.
```

## rota

```oturum
> yardim rota
rota bağlı arayüzleri ve IPv4 yollarını gösterir. rota bak <hedef> o adrese giden yolu seçer. rota ekle <ağ/önek> <geçit> eth0 veya lo yol ekler. rota sil <ağ/önek> eth0 veya lo yolu kaldırır.
```

## saat

```oturum
> yardim saat
saat yerel saati gösterir. saat esitle [ipv4] NTP ile RTC’yi günceller, saat esitle durum son eşitlemenin durumunu yazar. baslat saat canlı saati açar.
```

## sahiplik

```oturum
> yardim sahiplik
sahiplik <uid:gid> <yol> yazılabilir ext2 dosyasının sahibini ve grubunu değiştirir.
```

## say

```oturum
> yardim say
say [-lwc] [dosya] satır, kelime ve bayt sayılarını gösterir.
```

## seri

```oturum
> yardim seri
seri crlf ve seri lf konsol satır sonunu seçer. Konsolda Ctrl+U satırı temizler, Ctrl+C iptal eder, Tab tamamlar. seri USB aygıtını gösterir. seri oku veya seri yaz <metin> USB üzerinden, seri dosya <yol> yerleşik seri konsoldan aktarır.
```

## ses

```oturum
> yardim ses
ses cal <wav> ve ses ton <hz> <ms> HDA çıkışına çalar. ses dur seri konsoldan durdurur. ses seviye 0..100 düzeyi seçer. ses rapor her HDA kodeğinin adresini, yanıt durumunu, varsa satıcı ve ürün kimliğini ve seçilen çıkışı gösterir. ses dene AC97 veya HDA aygıtında 1 kHz sınama tonu çalar. ses kaydet <dosya.wav> <100..2000 ms> HDA girişini WAV olarak kaydeder.
```

## sifreli

```oturum
> yardim sifreli
sifreli ac <bölüm> bir KEMGU şifreli bölümünü gizli parola ile açar.
```

## sil

```oturum
> yardim sil
sil <dosya> dosyayı siler.
```

## sirala

```oturum
> yardim sirala
sirala [-nru] [-k ilk[,son]] [-t ayıraç] [dosya] satırları sıralar. -u eşit anahtarları tekilleştirir.
```

## sistem

```oturum
> yardim sistem
sistem durum çalışma süresini, boş ve kullanılan 4 KiB sayfaları, komut sınırlarında görülen tepeyi, süreç, dosya tanıtıcısı, soket, ağ ve son çökme bilgilerini gösterir. sistem saat ilk örnekten beri TSC, HPET ve RTC sürelerini ve RTC’ye göre önerilen düzeltmeyi ms olarak verir. Saati değiştirmez.
```

## sohbet

```oturum
> yardim sohbet
sohbet gonder/dinle <yerel port> <eş IPv4> <eş port> <metin> UDP ile bir mesaj çifti aktarır.
```

## son

```oturum
> yardim son
son [-n sayı] [dosya] girdinin sonundaki satırları gösterir.
```

## sonlandir

```oturum
> yardim sonlandir
sonlandir <pid|%N> süreci veya arka plan işini durdurur.
```

## sonuc

```oturum
> yardim sonuc
sonuc en son toplanan çıkış kodunu gösterir.
```

## sort

```oturum
> yardim sort
sort (sirala) [-nru] [-k ilk[,son]] [-t ayıraç] [dosya] satırları sıralar. -u eşit anahtarları tekilleştirir.
```

## ssh

```oturum
> yardim ssh
ssh --yardim kullanımı gösterir. --dogrula kimlik doğrulamasıyla yetinir. ssh [-i özel_anahtar] [-e AD=değer] kullanici@ana_makine[:port] [komut] SSH oturumu açar. ssh kopyala [-i özel_anahtar] al veya gonder ile SFTP üzerinden tek dosya aktarır. --yeniden kopan etkileşimli oturumu bir kez yeniden açar. -L yerel_port:uzak_ad:uzak_port tek TCP bağlantısını döngü arayüzünden yönlendirir.
```

## ssh-anahtar

```oturum
> yardim ssh-anahtar
ssh-anahtar --yardim kullanımı gösterir. ssh-anahtar uret [dosya] parolasız Ed25519 anahtarı ve .pub dosyasını oluşturur.
```

## stat

```oturum
> yardim stat
stat <yol> 9P paylaşımında sekizlik kip, UID, GID, boyut ve üç zaman damgasını gösterir.
```

## sunucu

```oturum
> yardim sunucu
sunucu http <dizin> 8080 portunu, sunucu <port> <dizin> seçilen portu kullanır. HTTP/1.1 bağlantısı sonraki isteğe açık kalabilir. HTTP PUT üst sınırı 256 KiB. --cgi <dizin> kısıtlı betik uçlarını açar. Ctrl+C ile kapanır.
```

## sync

```oturum
> yardim sync
sync bekleyen disk yazılarını tamamlar.
```

## tablo

```oturum
> yardim tablo
tablo dosya.csv CSV sütunlarını hizalar. --hesapla formülleri değerlendirir, --kaydet yeni.csv formülleri CSV olarak korur. --sirala N sıralar. --suz N değer satırları süzer, --toplam N sayısal sütunu toplar. --grafik N sütun grafiğini açar.
```

## tail

```oturum
> yardim tail
tail [-n sayı] girdinin sonundaki satırları gösterir.
```

## takma

```oturum
> yardim takma
takma ad=komut bir komut kısaltması tanımlar. $1–$9 argümanlara, $# argüman sayısına açılır. Argümansız çağrı kısaltmaları listeler.
```

## takvim

```oturum
> yardim takvim
takvim [ay yıl] bir ayı gösterir. takvim etkinlik ekle YYYY-AA-GG SS:DD:SN <başlık> hatırlatma kurar. takvim etkinlik listele bekleyenleri gösterir.
```

## tarih

```oturum
> yardim tarih
tarih -I ISO tarih, tarih +biçim özel tarih gösterir.
```

## tasi

```oturum
> yardim tasi
tasi <kaynak> <hedef> dosyayı taşır veya adını değiştirir.
```

## tee

```oturum
> yardim tee
tee [-a] [dosya...] standart girdiyi dosyalara ve standart çıktıya yazar.
```

## tekil

```oturum
> yardim tekil
tekil [-cd] [dosya] bitişik yinelenen satırları birleştirir. -d yalnız tekrarları gösterir.
```

## temizle

```oturum
> yardim temizle
temizle konsol ekranını siler.
```

## teshis

```oturum
> yardim teshis
teshis kabuk ve aygıt tanı bilgilerini işler.
```

## tftp

```oturum
> yardim tftp
tftp al <ip> <uzak> <yerel> indirir. tftp gonder <ip> <yerel> <uzak> gönderir.
```

## tls

```oturum
> yardim tls
tls dene <ana_makine[:port]> Doğrulanmış TLS sürümünü, şifre takımını, ALPN'yi ve sunucunun sunduğu sertifikaların ayrıntılarını gösterir.
```

## ton

```oturum
> yardim ton
ton frekans süre, frekansı Hz, süreyi milisaniye olarak alır ve x86 AC97/HDA veya ARM virtio-sound çıkışında çalar.
```

## top

```oturum
> yardim top
top yaklaşık 100 ms boyunca süreç başına CPU payını ve ayrılmış bellek baytını ölçer. ARM iş başına CPU payı ve çıktı baytı gösterir.
```

## tuzak

```oturum
> yardim tuzak
tuzak INT komut Ctrl+C işleyicisini, tuzak CIKIS komut kapanış işleyicisini kurar. - işleyiciyi kaldırır.
```

## uniq

```oturum
> yardim uniq
uniq (tekil) [-cd] [dosya] bitişik yinelenen satırları birleştirir. -d yalnız tekrarları gösterir.
```

## unzip

```oturum
> yardim unzip
unzip <arsiv.zip> x86_64 ve ARM64'te saklı veya deflate üyeleri CRC-32 kontrolüyle geçerli dizine çıkarır.
```

## wc

```oturum
> yardim wc
wc [-l veya -w veya -c] satır, kelime veya bayt sayar.
```

## yardim

```oturum
> yardim yardim
yardim <komut> komutun kullanımını gösterir.
```

## yaz

```oturum
> yardim yaz
yaz <dosya> <metin> yeni dosya oluşturur. FAT32 üzerinde aynı ad varsa HATA var döner.
```

## yedek_liste

```oturum
> yardim yedek_liste
yedek_liste USB-yedek.zip arşivin CRC'sini denetler ve üyeleri gösterir.
```

## yedek_zamanla

```oturum
> yardim yedek_zamanla
yedek_zamanla gunluk veya haftalik USB-dizini YYYY-AA-GG SS:DD:SN ya da iptal.
```

## yedekle

```oturum
> yardim yedekle
yedekle [--deflate] [--artimli USB-taban.zip] USB-yeni.zip [/ev/dizin ...] ile yedekler. --deflate sıkıştırma oranını ve süreyi bildirir.
```

## yeniden_baslat

```oturum
> yardim yeniden_baslat
yeniden_baslat açık dosyaları kapatır, diskleri eşitler ve x86 sistemi yeniden başlatır.
```

## yenidenbaslat

```oturum
> yardim yenidenbaslat
yenidenbaslat ve yeniden, yeniden_baslat komutunun önceki yazımlarıdır.
```

## yerel

```oturum
> yardim yerel
yerel AD=deger bir işlevin yerel kabuk değişkenini atar.
```

## yilan

```oturum
> yardim yilan
Yılan oyununu x86 ve ARM RAMFB üzerinde açar, rekoru kullanıcı evinde saklar. Enter başlatır, oklar yönü değiştirir, Q veya Esc çıkar.
```

## yonetici

```oturum
> yardim yonetici
Grup 0 üyeleri için tek yerleşik komutu yükseltir ve /sistem/yonetici.log dosyasına kaydeder. Kabul ettiği komutlar: bagla, bicimle, bolumle, cat, ext2_buyut, fsck, kimlik, kip, kullanici, sahiplik ve sync.
```

## zaman

```oturum
> yardim zaman
zaman <komut> geçen süreyi ve komutun beklediği yeni süreç ağaçlarının kullanıcı süresini mikrosaniye olarak yazar (x86).
```

## zamanla

```oturum
> yardim zamanla
zamanla dakika komut bir iş ekler. zamanla listele bekleyenleri gösterir, zamanla iptal numara işi siler.
```

## zip

```oturum
> yardim zip
zip [--deflate] <arsiv.zip> <kaynak> ... x86_64 ve ARM64'te dosyaları ZIP arşivine yazar. --deflate sabit Huffman ile sıkıştırır.
```
