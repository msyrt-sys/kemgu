# Dalga 218 • Masaüstü çizimi ve altı uygulama
ARM64 ve x86_64 konuklarının her birinde 50 olayın 1280 × 800 RGB karşılaştırması geçti.
Boş olayda sıfır çizim ve sıfır sunum ölçüldü. Başlığı tutmak 122968 yerine 88 bayt gönderdi.
ARM64'te resim açılışı 26,71 milyondan 7,88 milyon komuta indi. Liste 512 yerine 1000 giriş gösterdi.
ARM64 kapısı hazır çekirdekle 36,37 saniye sürdü. Fiziksel 16,6 ms ve sekiz saat kabulü açık.

## Ölçümün sınırları

Taban `5490af7db`. Tek vCPU, QEMU 8.2.2 TCG ve geçici FAT diskleri kullanıldı.
`tests/masa218/olc.py` olayları geçici ELF'te masaüstünün gerçek giriş döngüsüne verir.
İki `masa_profil_saat` arasında `tests/cekirdek207/say207.c` ile kullanıcı ELF'ine
düşen yürütülmüş temel blokların komutları toplanır. Sayaç kodu da bu toplama girer.
Çekirdek, aygıt beklemesi ve QMP ekran okuması dışarıda kalır. Konuk komutundan
duvar saati ya da gerçek donanım kare hızı çıkarılamaz.

Saat ve yük göstergeleri sabit, açılış animasyonu ve dönemsel yenileme kapalı.
Boş kare değişen bir saat, bildirim veya yanıp sönen imleç içermiyor.
Her olaydan sonra önce normal görüntü, sonra izsiz tam çizim okunur. İkinci
geçişte düzenleyicinin satırları yeniden kurulur, glif ve satır ölçümü
önbellekleri atlanır, resim eski örneklemeyle, grafik örnek örnek çizilir.
İki yol aynı uygulama durumunu paylaşır. Bu nedenle dosya, pano, imleç ve
seçim koşulları ayrıca denetlenir.

## Konuk komutları ve ekran trafiği

İlk ölçüm 12 olayla alındı. Son kapı aynı sırayı 50 olaya genişletir.
Belge 512 satır Türkçe metin, resim 4 × 3 PNG. Dosya dizininde iki koşuda da
1000 ad var. Taban bunların 512'sini listeleyebildi. Yeni sınır 1024.
Ekran sütunu iki mimaride de sunuma verilen piksel sayısının dört katıdır.
Aynı piksel iki kez gönderilirse iki kez sayılır. Fiziksel veri yolu ölçülmedi.

| Olay | ARM64 önce → sonra | x86_64 önce → sonra | Ekran baytı önce → sonra |
|---|---:|---:|---:|
| Boş | 5320 → 5386 | 4949 → 4967 | 0 → 0 |
| Başlığı tut | 200649 → 112081 | 213644 → 113414 | 122968 → 88 |
| Sürükle | 5680186 → 5632669 | 6130035 → 6027605 | 1196576 → 1191776 |
| Bırak | 12746 → 12879 | 12320 → 12364 | 0 → 0 |
| Terminal aç | 7745816 → 7386490 | 8450487 → 7881684 | 749088 → 745568 |
| Belge aç | 18385598 → 11095417 | 20464064 → 12252836 | 938496 → 930304 |
| Harf yaz | 1736308 → 1311149 | 1961266 → 1483925 | 18944 → 18944 |
| Sayfa aşağı | 6927765 → 6092985 | 7915714 → 6687338 | 311808 → 311808 |
| Tek satır kaydır | 6935338 → 5838122 | 7924667 → 6382411 | 312832 → 312832 |
| Dizin aç | 26839431 → 11257116 | 30653502 → 12693535 | 1008384 → 1006336 |
| Dosya seç | 1421294 → 1023586 | 1587236 → 1156708 | 39936 → 39936 |
| Resim aç | 26710284 → 7878816 | 32691857 → 8611855 | 1960704 → 1940480 |

Sürüklemede taranan alan 2275872 → 2197856 bayt karşılığına indi (%3,43).
Sunum veya komut farkı %3'ün altındaysa kazanç sayılmadı. Çizim eski ve yeni
pencere alanlarının ayrık şeritlerinde yapılır. Bileştirici örtülü içeriği
çağırmaz. Önceden var olan 8 × 8 iz, değişmeyen tam blokları eler. Kısmi
bloklarda tutucu sunum, iz yokluğunda tam şerit ve gerektiğinde tam ekran
yenilemesi sürer. Bu nedenle ekrana giden her baytın rengi değişmiş olmayabilir.

## Üç turda yapılanlar

1. Başlığı tutarken sabit görev düğmeleri çizilmiyor. Uzun belgede tek satır
   dikey hareket kodu, ön ve arka rengi doğru yönde taşıyor. Örnekte 31752
   bayt taşındı. Seçim, yatay kayma, tanı ve renkli kaynak gibi durumlarda
   genel yol korunuyor. Ek önbelleğin veri sınırı 256 × 8 = 2048 bayt glif
   satırı deseni ve iki tam32 = 8 bayt satır ölçüsü. Dizi başlıkları, eski
   384 girişli indeks ve 272 + 16 × glif sayısı baytlık PSF alanı ayrıdır.
2. İlk 12 olayın en pahalı üçü için odak değişiminde görünmeyen kısmı ayırma,
   aynı pikseli gösteren aralıkları birleştirme ve satır başına tek imleç
   güncellemesi uygulandı. ARM64 resim 27485959 → 7870285, liste
   15932272 → 11499635 ve belge 15267169 → 11270993 komut.
3. Genişletilmiş 43 olayda en pahalı üçü izleyici açma, ayarlar açma ve PID
   kopyalamaydı. Aynı renkli grafik aralıkları birleştirildi. Görünür
   hücreler geçmiş halkasına uğramıyor. ARM64 sırasıyla 16931713 → 11403712,
   12870174 → 9983239 ve 12570991 → 7902548 komut. Resim yolunu kopyalama
   da çizim gerektirmiyor. Son yedi olay yakınlaştırma, sığdırma ve dosya
   panosu ile hata kutusunun denetimlerini ekledi.

## Geniş işlemler ve karşı sınamalar

ARM64'te 256 dikdörtgenin dolgusu 1157902 → 669892, kopyası 2494648 →
1079102 komut. İki piksel birlikte işleniyor. Tek kalan piksel, kırpma,
hizalama ve örtüşme için genel yol korunuyor. Gri yazının 65536 karışımı
2097159 → 1638409 komut. Kırmızı ve mavi 16 bit aralıklı tutuluyor.
Konak testi 218 tohumuyla 100000 durumda dolgu ve kopyadan sonra bekçiler
dahil 160 pikseli ve her karışımı bağımsız kanal hesabını kullanarak denetler.
Yanlış kopya, dolgu ve yuvarlama 51, 52 ve 53 çıkışıyla yakalandı.

Örtülü pencerenin üstündeki pencereyi kaydırmak çıkış 3 verdi. Eşik aşımı,
eksik çizim, sahte boş kare, eksik liste, taşınmayan satır ve son RGB baytı
kapıda ayrı ayrı sınanıyor. Geçici ELF'lerde açık şeritlerin silinmesi,
yanlış satır kaynağı, sıfır satır eni ve boş glif de piksel farkı verdi.
Uygulama bozmaları ayrı `masa218_boz` hedefindedir.

## H6 eşlemesi

| Uygulama | Klavyeyle yapılan işlem | Sınır ve hata davranışı |
|---|---|---|
| Terminal | Komut satırında Ctrl+A, Ctrl+C, Ctrl+V ve Ctrl+Z | Yeniden boyutlanabilir oturumda son taslak değişikliği geri alınır. Çalıştırılmış komut geri alınmaz. |
| Dosyalar | Home, End, PgUp, PgDn, Ctrl+C/V ve çöp görünümünde F8 veya Ctrl+Z | Boş pano hatası Esc ile kapatılır. Seçim korunur. Çöpten geri alma kurulu sisteme bağlıdır. |
| Düzenleyici | Ctrl+Home/End, Ctrl+A, Ctrl+C/V, geri al ve yinele | Seçim yoksa veya pano boşsa ileti verilir. Pano 1023 baytla sınırlıdır. |
| Görüntüleyici | Home/End, oklar, PgUp/PgDn, yakınlaştırma, sığdırma, Ctrl+C ile dosya yolu | Salt okunur. Bozuk dosyadan komşuya dönülebilir. |
| Ayarlar | Home/End, oklar, Enter, alanı Ctrl+C ile kopyala, Ctrl+V ile ekle, Ctrl+Z ile geri al | Girdi tek satır ve en çok 255 bayt. Esc düzenlemeyi iptal eder. |
| Sistem izleyicisi | Home/End ve sayfa tuşları dolu süreçlere gider. Ctrl+C seçili PID'yi kopyalar. | Seçimsiz kopyada uyarır. Süreç sonlandırma onaylıdır ve geri alınamaz. |

H6.2 için konuk pencere hareketi ve odak, H6.4 için altı uygulama ve piksel
eşliği sınandı. H6.3 uygulama listesi sahibinin kararına bağlı. Salt okunur
görünümlere yapıştırma ya da geri alma eklenmedi. H6.1 ve H6.5 fiziksel
kabulü, sekiz saatlik oturum ve gerçek kare süresi bu koşumun dışında.
Derleyici kusuru gözlenmedi. `masaustu.kem` içindeki `güvensiz` sayısı 84.

## Yeniden çalıştırma

Hazır ARM çekirdeği ve kurulu yerel araçlarla, her seferinde tek sanal makine
çalışacak biçimde aşağıdaki hedefler sırayla çağrılır. PC ve bozma hedefleri
60 saniyelik ARM kapısından ayrı tutuldu.

```bash
/home/msyrt/sinirli.sh make -j1 -o selfhost/konak.kem -f Makefile -f tests/drivers/mk/218-masa.mk D84_ARM_HAZIR=1 calistir_masa218
/home/msyrt/sinirli.sh make -j1 -o selfhost/konak.kem -f Makefile -f tests/drivers/mk/218-masa.mk masa218_pc masa218_boz
```
