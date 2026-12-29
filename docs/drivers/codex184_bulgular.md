# Dalga 184 · Klavyeyle günlük iş akışları

`make -j2 calistir_akis184` kurulu x86_64 ve ARM64 konuklarını açar.
Her denemede geçici GPT imajları build içinde oluşturulur. Tek akış için
ilgili ARM ve x86 ürünleri hazırken aşağıdaki çağrının son harfini değiştirin.

```sh
KEMGU_ELF_ONBELLEK=1 python3 -B -u -X utf8 tools/kapi/konak.py yalniz:aarch64 tests/qemu tests/drivers/uart tests/drivers/disk tests/drivers/ag tools tools/codex -- tests/qemu/akis184.py --mimari arm --isler b
```

x86_64 için aynı komutta `yalniz:x86_64` ve `--mimari x86` kullanılır.
Klavye olayları QMP üzerinden PS/2 veya virtio klavyeye gider. ARM64'te
giriş ve masaüstüne geçiş seri kabuktan yapılır. Ekrandaki Türkçe metin,
odak ve kutular, beklenen PSF gliflerinden hesaplanan RGB alanlarıyla
karşılaştırılır. Dosya kâhini FAT'ı doğrudan okur, boyu ve SHA-256 özetini
yazar, beklenen baytları da karşılaştırır. Kapanışta EFI bölümünün özeti ve
FAT boş küme bilgisi yeniden denetlenir.

## İşler ve gözlemler

| Akış | Klavye ve beklenen sonuç |
|---|---|
| a · Dosyalar | F5 ile var olan PNG'nin üzerine kopyalama reddedilir. 4352 baytlık ikili dosya F5 ile kopyalanır. F6 ile dizin ve ad değişir. Delete ve E ile silinir. F7 ve F8 ile geri gelir. Kaynak ve geri alınan dosya aynıdır. |
| b · Düzenle | İlk işte veri bölümünde sıfır boş küme vardır. Ctrl+F ile ışık bulunur. Ctrl+H iki çığ sözcüğünü göl yapar. Ctrl+S önce dolu diski, sonra salt okunur EFI bölümünü ve mevcut a.bin dosyasını dener. Alt+Tab ile terminale dönülür. Yer açıldıktan sonra aynı belgenin 18 UTF-8 baytı, son satır sonu ve yeniden açılan metin denetlenir. |
| c · Terminal | Türkçe Q ile yazılan tek satırı y.elf dosyaya geçirir. `ver yok;` için T002, çıkış kodu 1 ve ELF yokluğu aranır. `ver 0;` ile konuk kemgu.elf ve ir.elf derlemeyi bitirir. ELF başlığı, mimari, yükleme alanı, ekranda deneme ve hemen sonraki istem denetlenir. |
| d · Medya | PNG'nin iki büyütmedeki renk alanları, Super+Sol ve Super+Sağ, Alt+Shift+Ok ile sekiz piksellik genişleme ve geri dönüş, Alt+Tab ve Ctrl+Alt+Ok ile iki çalışma alanı sınanır. Ctrl+Alt+M, Ctrl+L ve Enter ile WAV açılır. x86_64 HDA kaydında en az üç saniye 500 Hz sınama tonu aranır. ARM64 sınırlaması aşağıdadır. |
| e · İndir | Kısıtlı QEMU ağında yalnız 127.0.0.1 üzerindeki geçici sunucuya iki HTTP isteği gider. İlkinde 17 bayt bildirilip üç bayttan sonra bağlantı kapanır. Hata ve hedefin yokluğu aranır. İkincide 17 baytlık İğde çiçeği metni doğrulanır. İki mimaride de Düzenle aynı oturumda dosyayı açar. |
| f · Ayarlar | F3 ile yüksek karşıtlık açılır. Alt+F4 ile terminale dönülür. Gerçek çıkış ve aynı hesaba parola ile ikinci girişten sonra hem başlık rengi hem Ayarlar hem de sistem/masa-0 dosyasındaki 01 00 baytları denetlenir. |

Dolu disk deneyi için b ilk koşar. Konukta yer.elf yalnız sınama için ayrılan
yer.bin dosyasını kaldırır. Boş küme sayısı 0'dan 512'ye çıkar. Dolu disk ve
salt okunur bölüm hataları gerçek dosya çağrılarından gelir. x86_64 ilk
açılışta günlük dizinini oluşturamaz. Bu yüzden kapanışta da kayıt dizini
uyarısı beklenir.

Masaüstünün geçici ölçüm kopyası her tuş basışında tüm çalışma alanlarındaki
açık pencere sayısını seri hatta yazar. İlk ve son sayı 1, medyada tepe 5'tir.
Her işin ardından masaüstü kapatılır. ARM64'te AEL süreç ve tanıtıcı tablosu
QMP ile, x86_64'te sistem durum çıktısı okunur. Süreç, ek tanıtıcı ve soket
sayıları sıfıra, boş çerçeveler ölçülen başlangıca döner. ARM64'te havuz ilk
ELF ile kurulduğundan başlangıç bir açıp kapamadan sonra alınır. Bu ölçüm,
süreç ömrü sonunda geri verilmeyen kaynakları yakalar. Yalnız süreç içinde
geçici olarak büyüyen belleği ölçmez.

## Kapsam içinde düzeltilenler

- İlk denemede derleme tanısı seri hatta vardı, terminalde hata görünmüyordu.
  Çocuk sıfır dışında kodla bittiğinde kod artık terminalde de yazıyor.
  Kesik indirmede yalnız `indir hata -110` görülüyordu. Yeniden denemeden
  önce ağ ve hedef dosya için Türkçe açıklama aranıyor.
- Kurulu ARM64 için ir.elf üretimi reddediliyordu. Denetim girişinin iki
  sabit x86 hedefi şablondan seçiliyor. Kurulu EL0 ile Model B farklı
  adreslerde çalışıyor. Deneme programı eski dizgi adresiyle 139 döndürdü.
  Yazıyı düzelttikten sonra da çıkışta 1426059112 görüldü. ELF ve mutlak
  adresler artık aynı tabanı kullanıyor. Eklenen ARM64 çıkış işlevi X0'daki
  değeri gizli bölge parametresi olmadan alıyor.
- Ses hizmetinin desteklenmediği durumda genel WAV hatası yerini
  “Bu sistemde ses çalma desteklenmiyor” iletisine bıraktı.

## C184-001 · ARM64 masaüstü ses çıkışı

En küçük tekrar d akışında Müzik üzerinden /ev/album/ses.wav dosyasını
Enter ile açmaktır. `sis_masa_ses` çağrısı 108 numaralı hizmeti ister.
`runtime/mimari/arm64/kem_vfs_hw.kem` içinde 105–112 aralığı -95 döndürür.
ARM64 kapısı dosya seçimini, açıklamayı ve pencere işlemlerini doğrular.
Bu mimaride ses üretimi doğrulanamadı.

## C184-002 · ARM64 ağ aygıtıyla masaüstü yükleme (kapandı, D-1611 ve D-1612)

Ağ aygıtı açıkken olağan -O2 masaüstü ilk pencereden önce
`PANIK: bellek bitti` veriyordu. İki tüketici 16 MB'lık çekirdek
yığınını birlikte bitiriyordu. 32 soketin 64 KB'lık halkaları açılışta
ayrılıyor ve kendi bölge bloklarıyla 8,4 MB tutuyordu. 1,4 MB'lık ELF de
bütün okunurken 7 MB geçici bellek istiyordu.

Halkalar artık soketle doğar, kapanış bitince iade edilir ve her yeni
sahibine sıfırlanarak verilir. En çok 32 soket 4,2 MB tutar. Çekirdeğe
2 MB pay kalmayacaksa soket açma -105 döndürür. ELF ise 64 KB'lık
parçalarla doğrudan sürecin sayfalarına okunur.

## C184-003 · Boyut için derlenen ARM64 masaüstünde Düzenle (kapandı, D-1610)

Neden derleyicideydi. `masa_uygulama_cagir` asm içinden `bl` ile çağrı
yapar ve bozulan listesinde `~{x30}` yazar. LLVM bu adı uyarısız yok
sayar, tanıdığı ad `~{lr}`dir. Yaprak işlev dönüş adresini saklamayınca
kendi çağrısının sonrasına ikinci kez dönüyordu. -Oz tek başına yeterliydi.
Makine kodu ortaklaştırması ve simge soyma -O2'de sorunsuzdu. -O2'de
aynı işlev başka çağrılar yüzünden x30'u zaten saklıyordu.

En küçük örnek `test/cg_korpus/cg_asm_bozulan_x30_arm64.kem`, beklenen
çıkış 42. Eski derleyiciyle -O0'da 139 verir.

## Olumsuz kontroller

Ayrı geçici ARM64 koşumlarında birer girdiyi bozduk. Her koşum 1 ile
sonlandı. Beklenen sonuçlar ve uygulama kaynakları değişmeden kaldı.

| İş | Kasıtlı değişiklik | İlk yakalayan denetim |
|---|---|---|
| a | F8 gönderilmedi | Geri alındı hücresi |
| b | Ctrl+H gönderilmedi | Aranan istemi |
| c | Düzeltilen kaynakta dönüş değeri 0 yerine 8 yazıldı | 56 baytlık p.kem özeti |
| d | Büyütme tuşu gönderilmedi | İkinci PNG renk alanı |
| e | Son satır sonu yerine X gönderildi | 17 baytlık ag.txt özeti |
| f | F3 gönderilmedi | Karşıt F3 hücresi |
