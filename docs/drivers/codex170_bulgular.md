# Dalga 170 · Konuk işinin ömrü ve örnekleme

## 1. Taban taraması

[Envanter](codex170_envanter.tsv) 216591b38 üzerindeki satırları gösteriyor.
173 dosyada 533 kayıt var. Aynı iş birden çok saati okuyabilir. Sayılar kusur sayısı
olarak yorumlanmamalı.

| Sınıf | Kayıt | Kapsam |
|---|---:|---|
| a | 36 | Sınırlı işin ömrü, doğal çıkış ve protokol süreleri dahil |
| b | 43 | Uyku, örnekleme aralığı ve olumsuz gözlem pencereleri |
| c | 439 | Konak saati okuması veya karar noktası, başlangıç ve raporlama dahil |
| d | 15 | İki olayın farklı sırada ya da ayrı okumalarda görünmesi |

Tarama Python kâhinlerindeki komut dizgilerini, uyku ve saat çağrılarını
konuk programlarının çıkış koşullarıyla eşleştiriyor. Doğrudan saat okumaları
için işlev ve kaynak ifadesi de tabloda. Ortak bekleme yardımcısının her
çağrısını bağımsız bir başarım sınırı saymadım. Dinamik üretilen komutların
tamamını statik olarak çözmek mümkün değil.

## 2. İşin ne zaman biteceğine kim karar veriyor?

| Kâhin | Bitiş veya örnek koşulu |
|---|---|
| surec_kahin arka ve v1_kahin | Sürekli hesap. Doğru PID için sırasıyla en az iki ve bir canlı dilim, sonra ps ve sonlandırma |
| is_kahin ve kabuk102 | Sürekli hesap. İş listesi, durdurma, sürdürme ve sonlandırma |
| surec103 | İki canlı adres alanı. Durdurma, çeviri ve sinyal denetimleri bitince sonlandırma |
| klavye16 kes | Ön ve arka iş sürekli. Ctrl+C ön işi keser, ps arka işi hâlâ görür |
| dalga75 ve ps_qmp | Sayaç, top ve sayfa tablosu örneği alınıncaya kadar sürekli hesap |
| smp_saglamlik_kahin | Tabanda zaten sürekli, değiştirilmedi |
| dalga32_oncelik ve is_kahin | Son işlemciye bağlanan iki pay170.elf, 200 dilimden sonra sonlandırma |
| klavye16 surecte_birak | Ön PID gözlenir, Enter bırakılır, ardından Shift teslim edilince özgün 15 toplam ve sıfır çıkışı beklenir |
| surec_kahin hesap, dalga32_zaman | Doğal sıfır çıkışı ve kullanıcı süresini ölçtüklerinden sınırlı kaldı |
| Program ve ifade denemeleri | Sonuç, geçmiş veya geçersiz argüman beklenir. Kullanıcı belgesindeki kabuk örnekleri kâhin çalıştırmaz |

Üründe `yerel` ve `surekli` aynı argüman yerini kullanıyor.
`tests/qemu/uygulama/hesap.kem` aynı toplamı ve işlemci bağını koruyor.
Süre sınırıyla uyuyan süreçler, altı yuvayı tutan işler ve kilit sahipleri
sinyal gelene kadar uykuyu yineliyor. Yuva kâhini borudan önce ayrı altı
uyuyan PID istiyor. nc dinleyicilerinde soket hazır olayı zaten bekleniyor.
Bu işlerin bitişi eş bağlantısı ve protokol zaman aşımıyla tanımlı.

İş kâhinindeki iki isden sürecinde 15 saniyelik UDP beklemesi artık
yalnız zaman aşımında yinelenir. Hata hâlâ çıkışa gider. İlk işte
piksel denetimi, ikincide durdurma ve ön plana dönüş tamamlanınca
127.0.0.1 üzerindeki eş işareti verir. PID satırından sonra kabuk ve iş
hazır satırları iki sırada da tam olarak birer kez gelmeli. Ekran
denetiminde okunan sıra korunur.

SMP çocukları boru okunabilir olana kadar hesap yapıyor. Dört ayrı CPL3
bağlamı ve en az 64 canlı dilim görülünce kâhin ebeveyni uyandırıyor.
İlk denemede bir milyonluk toplamlar arasında sistem çağrısı yapmak
Jain puanını 0,883'e kadar düşürdü. 60 milyonluk bloklarla çağrı sıklığı
azaldı. Alt sınır 0,95 kaldı. Sabit toplam ve sonuç kayıtları ayrı ölçülüyor.
Çocuklar konak gecikse de kendiliğinden sonuca geçemiyor.

Ağaçta yetim ve yaşayan dal, ilk hesaplarını doğruladıktan sonra ayrı
RAM dosyaları oluşturuyor. Kök bu olayları bekliyor. D-1128 gereği
`ks_yetim_topla` sonlanan öksüzü kendisi topluyor. Kâhin artık öksüz
bitini, PID'nin silinmesini, çerçeve iadesini ve ikinci beklemenin
reddini denetliyor. Kabuğun doğrudan çocuğunda sonlandırma bildirimi
hâlâ zorunlu. CPU oranları 0,8–1,2 ve 1,7–2,3 olarak kaldı.

İzleme 34'te grafik ve HTTP aktarımı tamamlanınca kâhin RAM diskine
bitiş işareti yazıyor. Yükün normal çıkışı ve iki istem okunuyor.
Görev 43, masa 100/103/109/117 ve oturum 104 ortak sürekli yükü
kullanıyor. Görev 43 kapanışı hem doğru masaüstü PID'sinin çıkışını
hem de sonraki kabuk istemini bekliyor. Program 103'ün doğal dönüşü
aynı kaldı.

## 3. Uykular ve olaylar

- ARM boşta 106 her girdi öncesi yeni bir uyku girişini gözlüyor.
  Uyandıran kesme sayısı bağımsız olarak ölçülüyor. İş varken 50 tik
  boyunca sıfır uyku, ardından Ctrl+C ve çıkış kodu 143 aranıyor.
- Parola kilidi son ret sonrasındaki 3000 konuk tikini bekliyor.
  Erken kabul, başka hesaba giriş ve kilit sonu denetimleri ayrı.
- Ağ 109'da ARM komut yankısı gelmeden açık hat denemesine geçilmiyor.
  Kapalı hatta kira OLMAMALI. Kesinti x86'da sürücünün taşıyıcı kaybı
  kaydı, ARM'de 100 Hz konuk saatinde 35 tik ile ölçülüyor.
- Ömür 140'ta seri satırından sonra ARM'de 55 numaralı çağrı,
  x86'da tuş bekleyen süreç gözleniyor. HTTP tamponu için mevcut
  tahliye yoklaması kullanılıyor. Tuşun basılı kalma aralığı korunuyor.
- Boşta heap, seri, IRQ ve IPv6 DAD çakışması denetimlerinde istenmeyen
  olay OLMAMALI. Pencereyi ilk sessiz okumada bitirmek geç gelen olayı
  kaçırır. NTP yanıt gecikmesi ve TCP ACK tutma karşı uç davranışı.
  Diğer beklemeler olay yoklama, tuş ritmi veya uzun gözlem örneklemesi.
  Ömür 140 yönlendirmesinde eş yanıtı ölçüm sonuna kadar konakta tutulur.

## 4. Hangi saat hangi kararı veriyor?

- `bekle` ile QMP, seri, dosya ve soket gözcüleri takılmayı sınırlıyor.
  İlerleme yalnız artan sayaca bağlanabiliyor. SMP kilit ve bellek için
  35 saniyelik ilerlememe, görev geçmişi için 90 saniyelik durma ve
  360 saniyelik duvar tavanı korunuyor. Geçmiş için 6100 konuk tiki şart.
- SMP hız karşılaştırması en yoğun vCPU işini, ARM zaman denetimi
  frekans ve tikleri, süreç ağacı kullanıcı mikrosaniyelerini kullanıyor.
  Araçların çalışma süresi günlüğü bu ölçümlerin yerine geçmiyor.
- TCP 64 MiB alt sınırı 0,25 MiB/s. Konak eşi, paketler ve QEMU dahil
  uçtan uca süre ölçüldüğünden vCPU zamanı tek başına eşdeğer olmaz.
  ARM açılışının isteğe bağlı ortanca eşiği de süreç başlangıcını
  içeriyor. x86 açılışında konuk damgaları ve çekişme ayrıca kaydediliyor.
- DNS sessiz eşinin 0,9–12 saniyelik penceresi, zamanlanmış komutlar,
  giriş gecikmesi ve açılış menüsü erken dönüşü de sınar. Konuk
  beklerken vCPU çalışmayabildiğinden CPU işine çevrilmedi.
  PS/2 taşmasında `girdisay 20` doğrudan ölçülen
  komuttur. 20 saniye ürünün izin verdiği en uzun penceredir. Sekizer
  olayın IRQ teslimi ayrı beklenir. 5600 olay sığmazsa toplam denetimi
  başarısız olur. Bu hız bağımlılığı ürün komutunda kalır.
  Uzun yük, boşta gözlem ve takvim örnekleri gerçek zaman çizelgesidir.

## 5. Hız deneyi

Linux'ta depo kökünden çalıştırılır. `deney.py` yalnız PATH üzerinden
başlattığı, QMP veya çekirdek argümanı olan QEMU'ları sayar. Linux
pidfd ile yalnız kendi başlattığı sürece dur/devam sinyali gönderir.
Aynı komut önce normal, sonra kısıtlı çalışır. Başarısız komut veya
sıfır QEMU deneyi durdurur. Uzun deney hiçbir kısa takıma bağlanmadı.

```sh
python3 -B tests/drivers/hiz170/deney.py -- make -j1 calistir_bm_x86_klavye16
python3 -B tests/drivers/hiz170/deney.py --donem 17 --pay 12 -- bash tests/drivers/dalga32_x86.sh oncelik
```

Bu ARM64 konakta **x86 KVM yok**. Hızlı uç normal TCG. Aynı sonlu
hesap 451 dilimden 644 dilime çıktı. 20 ms'de 14 ms pay işlemciye
ayrılan süreyi azalttı. Konuk saatini yeniden tanımlamaya gerek kalmadı.
Her kısa işin duvar süresi uzamak zorunda değil. 10 ms tikli iki
işte 20 ms dönem aynı sıraya denk gelebildi. 100/101 dilime rağmen
TSC oranı bir kez 1,398 oldu. Bu yüzden pay deneyi ayrıca 12/17 ms ile
koşuldu. Aynı dilim ve TSC sınırları geçerli.

| İki hızda sınanan yollar | Koşum kapsamı |
|---|---|
| Arka plan ve iş, V1, ps/top, öncelik, zaman, ağaç, VFS ve boru ABI | x86 TCG, arka ve V1 için birer tekrar. Boru ABI 1 ve 4 vCPU |
| SMP ve kaynak ömrü | x86 TCG, 1 ve 4 vCPU |
| Klavye 16, parola, izleme 34, görev 43, kısa dayanım 75 | x86 TCG. Kapanış yeniden sınandı. Son HID değişikliği için 8042 olmayan USB kolu ayrıca koşuldu |
| Kabuk 102, ağ 109 ve ömür 140 | İki mimari. Ağda e1000e ve VirtIO birer tur. Ömürde kısa nc ve sunucu |
| Boşta 106, süreç 103 | ARM. Boşta için TCG GICv2, TCG GICv3 ve KVM |
| Masa 100, 103, oturum 104, eşlik 117 | Sırasıyla terminal ve izle, izle, terminal, iki mimaride eşlik |
| Masa 109 | Özgün ARM tek işlemcide C170-001 engeli var. Yalnız ayrı imajla iki hızda geçti |

## 6. QEMU'suz denetim

`make hiz170` ve `make calistir_senaryo167` doğrudan Python
komutlarını ve oturum çiftlerini tarar. Kural sınırlı hesap ile aynı
kapsamdaki canlı PID beklentisini, kesmeyi veya sonlandırmayı arar.
Öncelik ölçümündeki yerel komut çifti de denetlenir. Doğal çıkış,
önce beklenen iş, farklı açık PID, ifade hesabı, yorum ve sürekli yük
olumludur. Bu bir Python yorumlayıcısı değildir. Dışarıdan gelen
komutlar, dallara göre değişen akış ve bilinmeyen PID'ler elle incelenir.

Tabandan `git show` ile alınan surec, v1, klavye16, is, kabuk102,
surec103, dalga32_oncelik, ps_qmp ve dalga75 kaynaklarının dokuzunda
da eski seçim bulundu. Sayısal PID yanında f-dizgesinde yalın değişken
adları ayırt edilir. Başka PID'ye giden komut için yanlış alarm ve
ps'nin ikinci satırındaki canlı hesap için sessiz kabul sınandı.

## 7. Bozma ve iki hızın sonucu

Sıfır tekrar, hızlı bir konukta ilk gözlemden önce işin döndüğü
sınır durumunu zorlar. Bu, x86 KVM ölçümü değildir. Aynı kâhin ve
aynı geçici ELF üretim yolu kullanılır. İkinci komut bilinçli olarak
kırmızı döner. Çıktıda `hesap.elf bitti cikis=0` bulunmalıdır.

```sh
python3 -B tests/drivers/hiz170/deney.py -- python3 -B tests/drivers/hiz170/bozma.py
python3 -B tests/drivers/hiz170/deney.py --tek hizli -- python3 -B tests/drivers/hiz170/bozma.py --eski
```

İki hızdaki olumlu sınamada sonlu tekrar sayısı sıfır olsa da sürekli
kip yaşadı. Eski seçim geçici kopyada dönünce ilk `echo cevap` öncesi
PID 2'nin bitişi geldi. Ayrıca taban kâhinleri ayrı çalışma dizinlerinde
eski komutlarıyla yürütüldü. Derleme hataları ve sıfır QEMU sonuçları
bozma kanıtına katılmadı.

| Taban davranışı | Gözlenen ret |
|---|---|
| V1, ps/top ve iş kâhini | Sırasıyla PID 7, 1 ve 3 gözlemden önce bitti |
| İş denetimi UDP | Tek seferlik 1 ms beklemede ilk isler komutu canlı PID yerine isden.elf bitti cikis=3 gördü |
| Kesme ve öncelik | Ön plan PID penceresi kaçtı, ilk yerel iş ikinci başlamadan bitti |
| 8042 olmadan USB | Sıfır toplamlı özgün işte üçüncü PID kaçtı. Enter basımı kabukta kaldığı için yeni süreçte yalnız bırakmayı beklemek de sonuç vermedi. Sonraki Shift raporuyla 32 PID iki hızda da gözlendi |
| Kabuk 102 ve ARM 103 | DURDUR için PID bulunamadı |
| Dalga 75 | İlk canlı örnekte süreç ve kullanıcı heap'i sıfır |
| SMP | İlk sonuçtan sonraya bırakılan dilim örneği açıkça reddedildi |
| Ağaç | 1 ms uykuya dönünce 1171245/27985 ve 1135734/11640 µs. Kısa yaşayan dalın PID kaydı yoktu. Özgün taban ayrıca bekle 8'de toplanmış PID'yi aradı |
| Uyku, yuva ve VFS | 1 ms sonrası ps satırı bitti, altı işten biri erken çıktı ve ilk kilit ikinci edinimden önce bırakıldı |
| İzleme 34 ve masa 103 | Bir tiklik yükte ilk istemin sonuna bitiş satırı eklendi veya yük izleyici listesinde yoktu |
| ARM 106 | Bir tiklik işte 50 uyku ölçüldü. 300 ve 50 ms konak beklemelerinde duraklatılan konukta uyku sayacı değişmedi |
| Parola | QMP ile duraklamada 31 konak saniyesi dolunca beklenen başarılı giriş gelmedi |
| Ömür 140 | İki mimaride de OLCU111 sonrası 100 ms konuk gecikmesi eklenince 30 ms örneğinde henüz tuş beklenmiyordu. Aynı ELF ile olay bekleme iki hızda geçti |
| Görev 43 | Yavaşta son istem beklenen seri dizisinde eksik kaldı |
| ARM 109 | PNG ve PID satırı eksikken erken alınan iki ayrı kare reddedildi |

Ağ 109'da e1000e ile hat kapatılırken QMP üzerinden vCPU durduruldu.
350 ms sonra x86 taşıyıcı kaydı hâlâ 2 (açık), ARM'de geçen tik 0 idi.
Komut gönderimini aynı biçimde geciktirince 150 ms sonunda yankı yoktu.
Bu üç önkoşulu bağımsız okuyan bozma deneyleri kırmızı oldu. Yalnız
son dosyayı ve toparlanmayı sınayan eski akış iki mimaride de yeşil
dönebildi. Son dosya tek başına kesintinin konukta işlendiğini kanıtlamıyor.

RAMFB'de başlık ve araç çubuğu göründüğünde uygulamanın son satırı henüz
çizilmemiş olabilir. Kare ancak aynı görüntüde içerik de tam ise alınır.
Görev yöneticisinin canlı yüzde değerleri ayrı konuklarda farklıdır.
Örneğin aynı Durdur adımında GOP için CPU/C0 değerleri 84/78,
RAMFB için 100/100 idi. Her iki kâhin kendi gerçek yüzdelerini bağımsız
PSF glifleriyle doğruluyor. Her birinin canlı bölge karması ayrıca
doğrulandıktan sonra mimariler arası karşılaştırmada yalnız bu iki sayı
ve yüzde işaretleri ortak zemine çevriliyor. Eksik C0, 101 ve bozuk
glif kabul edilmiyor. Dalga 146 piksel bozma denetimi geçti.

### C170-001 · ARM tek işlemci kaydı

ARM KVM, bir vCPU. Ürün kaynakları değiştirilmedi. Aşağıdaki kullanıcı ELF'ini
`surec_elf.derle(..., arm=True)` ile üretip `kabuk_ac` ile 1 ve 4 vCPU
üzerinde başlattım.

```kem
işlev kullanici_main(argc: tam64, argv: tam64) -> tam64 {
    değişken p: tam64=kag_ayir(160);
    kag_satir(tam_metin(sis_islemci_sayisi()));
    kag_satir(tam_metin(sis_islemci_kayit(0,p,80)));
    kag_satir(tam_metin(sis_alan(p,8)));
    kag_satir(tam_metin(sis_alan(p,9)));
    ver 0;
}
```

| vCPU | QMP kas_adet | SVC 91 | SVC 94 | Kopyada SVC 94 |
|---:|---:|---:|---:|---:|
| 1 | 0 | 1 | −22 | 0 |
| 4 | 4 | 4 | 0 | 0 |

İki hızda aynı sonuç. `runtime/mimari/arm64/kem_vfs_hw.kem` satır
4487'de 94 ham `kas_adet` ile sınır koyarken 91 en az bir işlemci
bildiriyor. Bu yüzden gerçek tek işlemci görüntüsünde C0 yok.
`calistir_masa109` için özgün imajda bu bir engel.

Yalnız `build/kem_os_comb.kem` kopyasında 94 için üst sınır
denetimini `(a>0 ve a>=kas_adet)` yaptım. Negatif işlemci ve 64
bayttan küçük tampon reddi korundu. `ag_arm_derle.derle` ile
`build/d170/duzelt/kem_os.img` üretildi. Bu imaja yönelen geçici
masa109 kopyası iki hızda da GOP ile 1 ve 4 vCPU RAMFB için 39 kare
ve 156 bölgeyi geçti. Çalışma ağacındaki kâhin C0'ı zorunlu tutuyor.
Bu bir derleyici kusuru olarak sınıflandırılmadı.

## 8. C169-007

`tests/kural169/ornekler.py` içindeki geçişlerin ret ve kabul ikizlerini
ayrı ayrı `build/kemgu --check` ile ölçtüm. yetki CP005, yuk ve
ic_yuk T014, sinir ile temkin G006 verdi. İkizler sıfırla döndü.
G006 için Depo ve S kap adları aynı yerde değiştiğinden TSV'de
`%s` kullanıldı. Kapanış parametresi iletisi ayrı bir nedendir.
`tools/belge/tani_dizini.py` üretiminde yalnız bu üç kodun satırı
değişiyor. Dil başvurusunda
da aynı üç satır değişiyor. `calistir_kural169` 58 geçiş, 41 kitap
örneği ve 45 ek ölçümle geçti.

## 9. Teslim ve kapsam

`belgeler/` görevde DOKUNMA kapsamındadır. Bu yüzden çalışma ağacında
`calistir_belge154` eski `belgeler/dil/tani.md` dosyasını,
`calistir_uretilenler` ve ona bağlı `lint` eski
`belgeler/kitap/tani-dizini.md` dosyasını reddediyor. Bu denetimlerin
hiçbiri değiştirilmedi. Üretimden bağımsız lint adımları geçti.

İzlenen dosyaların çalışma ağacındaki içeriklerini `build/d170/kopya`
altına kopyaladım. Orada `python3 -B tools/belge/tani_dizini.py` ve
`python3 -B tools/belge/dil_uret.py --yaz` sonrasında üç kapı da geçti.
65 üretilen dosya güncel. İki belgedeki altı satırlık fark için
`git apply --check build/d170/tani-dizini.patch` geçti. Bu yerel
çıktı commit'e dahil edilmedi.

Yeni bir kullanıcı belgesi yok. `tools/kapi/belge_baglari.py` yalnız
kökteki ve `belgeler/` altındaki Markdown sayfalarını envantere alır.
Bu araştırma notu için eklenen deneme satırını bayat kayıt olarak
reddetti. Satır kaldırılınca 150 belgeyle bağ denetimi geçti.

Seçicinin 216591b38'e göre önerisi tam takım. Paralel koşum eki
gereği bu seçim yürütülmedi. Geniş ve uzun takımlar da çalıştırılmadı.
Ayrı kapı sonuçları ve ilerleme [koşum kaydında](../../otomasyon/chatgpt/codex170_ilerleme.md).
