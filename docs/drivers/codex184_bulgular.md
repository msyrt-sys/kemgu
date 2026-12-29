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
| e · İndir | Kısıtlı QEMU ağında yalnız 127.0.0.1 üzerindeki geçici sunucuya iki HTTP isteği gider. İlkinde 17 bayt bildirilip üç bayttan sonra bağlantı kapanır. Hata ve hedefin yokluğu aranır. İkincide 17 baytlık İğde çiçeği metni doğrulanır. x86_64'te Düzenle, ARM64'te kedi.elf aynı oturumda dosyayı açar. |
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

## C184-002 · ARM64 ağ aygıtıyla masaüstü yükleme

Aynı kurulu diskte virtio-net-device açıkken olağan -O2 masaüstü ELF'i
ile `baslat masaustu oturum` komutu ilk pencere öncesinde
`PANIK: bellek bitti` üretiyor. Ağsız denetim açılıyor. İlk ölçümde
1418272 baytlık ELF ile çekirdek yığın ayırıcısında kalan alan 5957712
bayttan 13536 bayta indi. `av_elf_ag_kur` aygıt varken 32 çift 65536
baytlık halka ayırıyor. Bu bulgu tek başına bütün tüketimi açıklamıyor.

Yalnız ARM64 e akışı ayrı imajda, -Oz ve makine kodu ortaklaştırmasıyla
derlenmiş, simge tablosu çıkarılmış masaüstünde koşar. Diğer beş ARM64
işi normal derleme ayarlarını kullanır. Çekirdek değiştirilmedi.

## C184-003 · Boyut için derlenen ARM64 masaüstünde Düzenle

Ağ aygıtı olmadan, e akışındaki aynı küçük ELF ile oturum açıp Alt+F1,
Aşağı, Aşağı ve Enter tuşlarına basınca masaüstü seri kabuğa dönüyor.
`sonuc` çıktısı 139. Aynı tuşlarla olağan -O2 derlemesinde Düzenle
açılıyor. Bu, ağdan bağımsız bir sorun. Kaynağını tek bir derleme
bayrağına ya da çekirdeğe indirgemek için yeterli kanıt yok. e akışında
bu nedenle ARM64, indirilen dosyayı terminalde kedi.elf ile açıyor.

C184-002 ve C184-003 için en küçük tekrar, yukarıdaki Python çağrısında
betik yerine aşağıdaki içeriği build altında çalıştırmaktır. İki denemede
de yalnız ilk oturum ve doğrudan ilgili adım var. Kusur giderildiğinde
eski hatayı bekleyen bu tanı örneği zaman aşımına uğramalıdır.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
import akis184 as a

img = Path('build/kem_os.img').resolve()
for kucuk in (False, True):
    with TemporaryDirectory(dir='build') as td, a.yerel(True) as (ag, _):
        w = Path(td).resolve()
        disk, _ = a.hazirla(w, True, 'e' if kucuk else 'a')
        with a.m.kabuk_ac(w/'vm', img, True, disk=disk,
                          ag=('-nic', 'none') if kucuk else ag,
                          ek=(*a.m.EK, '-no-reboot')) as (s, q, _):
            c = a.m.Tablet(w, s, q, img)
            a.m.yonetici_giris(s)
            if kucuk:
                a.m.odak(c, 1)
                a.m.menu(c, 2, 0, False)
                s.bekle(a.m.ISTEM, sure=5)
                print(s.komut('sonuc'))
            else:
                print(s.bekle(b'PANIK: bellek bitti\n', sure=5))
```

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
