# Hızlı konukta geniş sürücü ölçümleri

29 Aralık 2026 · `codex/dalga189` · görev tabanı `8d3e20d66`. Yerel konak
aarch64, masaüstü konuğu x86_64, QEMU 8.2.2 TCG. 116 ve ana dalın
mevcut günlüklerini okudum. G6'ya bağlanmadım. `-icount` komut sayısı ile
konuk zamanı arasındaki ilişkiyi değiştirir. Bu deneyler x86 KVM sonucu vermez. Ek ARM ağ provası yerel ARM KVM kullandı.

## 1. Beş kapının gözlediği olaylar

| Kapı | Sonucu belirleyen gözlem | Saat veya birim |
| --- | --- | --- |
| `dalga56-oz` | Büyük IR'ın beklenen yerde, beklenen satırla reddi ve bellek tepesi | Konukta iki `sis_tik()`, dışta iki QMP `kem_tik` okuması. Bir tik 10 ms |
| `dalga43-kilit` | Kilit uyarısından sonra 3.100 tik ve doğru parolayla oturuma dönüş | Konuğun 100 Hz LAPIC sayacı |
| `calistir_dalga36_fare` | Her göreli HID olayı sonrası iki eksendeki tam koordinat, VT yanıtı ve çıkış | Piksel ve bayt. Çift tık için LAPIC tiki |
| `dalga43-gorev` | Odak, hata kutusunun kalkması, seçim işareti, PID ve kaynakların geri dönmesi | PS/2 baytları ve GOP hücreleri. Geçmiş için 6.100 konuk tiki |
| `dalga45-muzik` | Konuk DMA verisi ile kaydedilen iki kanallı WAV | 48.000 kare/sn, 960 karelik spektrum penceresi |

### Öz derleme

116 günlüğündeki ilk ret ölçümü 0 ms ve 1.296.608 bayt. Konuk aynı tikte
işe başlayıp dönebilir. Geçici ölçüm ELF'i şimdi iki ham damgayı da yazıyor.
Dıştaki QMP okumaları aynı çekirdek sayacının ilerlediğini ve iki damganın
komutun içinde kaldığını doğruluyor. Bu koşulda sıfır **bir tikten kısa**
anlamına gelir. Süreye yapay bir tik eklenmiyor. Üç tekrar, IR ötelemesi,
satır, işlem çıkışı, bellek aralığı ve 5.000 ms altı koşulu korunuyor.
Dış kanıt verilmeyen ARM ölçümü pozitif süre istiyor. Uzun kaynak derlemesi
vCPU süresiyle, konaktaki clang ayrı olarak monoton konak saatiyle ölçülüyor.

Ayrı bir `-icount shift=0` deneyinde yalnız ret yolunu aynı 767.552
baytlık IR ile koştum. Reddi 23.532 ofsetinde gördüm. İç damgalar
522→523, 775→775, 1.028→1.028 idi. Dışta sırasıyla 272→523,
524→777, 777→1.030 okundu. Sonuçlar 10, 0, 0 ms ve üç kez
1.307.312 bayt. Eski pozitiflik şartı bu son iki gerçek çalışmayı
reddediyordu. Bu kısa deney öz derleme kapısından ayrı tutuldu.
Tam `dalga56-oz` TCG koşumu 24 dk 58,243 sn sürdü ve geçti.
İç ölçümler 30, 20, 30 ms ve üç kez 1.307.312 bayttı.

### Kilit

116'da son sayaç 1.916, geçen konak süresi 15,002 sn, etkin süre 0,080 sn.
HLT sırasında vCPU süresi neredeyse duruyor. Eski durma denetimi konuk
tiklerini ilerleme saymıyordu. Şimdi yalnız artan tik bu beklemeyi canlı
tutuyor. UART çıktısı ve QMP'nin tükettiği işlemci süresi bunu yapamıyor.
İzli beklemede 15 sn durma ve 55 sn konak tavanı korunuyor. Yerelde
3.128 tikten sonra oturumu, maskeyi ve kabuk yanıtını doğruladım.
`-icount shift=0` ile de 3.132 tik ve aynı sonuç gözlendi.

### Fare ve gösterilen ürün kusuru

Taban normal TCG'de geçti. `-icount shift=0` ile x=237'de kaldı. Yerel USB
PCAP'te son üç rapor `01 00 00 00`, `01 01 00 00`, `00 ff 00 00`. Sonuncusu
bırakma ve −1 hareketini taşıyor. Seri kayıtta masaüstü 3 ile çıkmıştı.
Yalnız `build/` altında, hata dönüşlerine ayrı numara verdiğim kopyada
54 döndü. Tabandaki `masaustu.kem` satır 9928'de arka çizim başarısızdı.

Sabit terminalde arka yüzey yok. Aynı hücrede 40 tik içindeki çoklu
tıklama, sözcük seçimi için arka yüzey hasarı kuyruğa ekliyordu. Artık
yalnız yüzey varsa ekleniyor. Seçim ve `degisti` ile tam çizim korunuyor.
İzde x başlangıcı 0→90→180→204, y başlangıcı 0→90→180→194.
Seçim hareketleri x=205→228→312, ardından x=236 ve y=193. SGR, klasik
ve kapalı kipteki iki tık için dört kez 236→237→236 ölçüldü. Koordinat
toleransı yok. Eski ürünle aynı sınama hem TCG hem icount 0'da kırmızı.

### Görev yöneticisi

116'da (160,224) hücresi 55,053 konak saniyesinde gelmedi. PS/2 halkası
E0 önekinden sonra geçici olarak boşalabilir. Genişletilmiş tuşlarda artık
iki baytın da tüketilmesi gerekiyor. Tuşun işlenmesini ayrı bir görüntü
kanıtlıyor. Önce Terminal 1 odağı, Esc sonrasında kutunun yerindeki 16
boş hücre ve üçüncü satırın seçimi görülüyor. Aşağı tuşundan sonra
dördüncü satırda `>`, üçüncüde boşluk aranıyor. PID onayı, iptal ve
sonlandırma da sınanıyor. TCG'de serbest çerçeveler 43.789→40.195→43.789.

Yapay gecikme eski sıralamanın açığını gösteriyor. G6 günlüğü tek başına
hangi baytın ya da çizimin geciktiğini göstermiyor. `shift=3` ile 6.110
tik ve tüm seçimler geçti. Daha uç `shift=0` hem tabanda hem yeni kodda
daha erken, yükün hazır satırında kaldı. Ayrı izde 15,03 etkin saniyede
sayaç 307→387, yük dilimleri 1→81, masaüstü dilimleri 13→13. Seçime
ulaşılamadı. Bu deney için süre artırılmadı.

### Ses

116'nın [39,31,27] kesitleri için ham WAV ve DMA verisi yok. O koşumun
kayıp noktasını saptamak mümkün olmadı. Yerelde yalnız 40 kesite bakınca
gözden kaçan bir kayıt kaybı görüldü. Son parça HDA'da 49 kesite rağmen
47.510, AC97'de 50 kesite rağmen 47.784 kareydi. Konukta 48.000 kare vardı.

`ks_muzik_kayit` üzerinden akışın etiketi, adresi, kare sayısı ve iki
kanalın her S16 örneği okunuyor. 192.000 karelik ilk parça duraklatılıp
elle geçiliyor. Sonraki iki parça birer saniye sürüyor. HDA'da ses düzeyi
DMA'da, AC97'de mikserde uygulanıyor. HDA `use-timer=off` ile WAV geri
çağrısını izliyor. Liste bittikten sonra ayrı dizinden bir sessiz akış
çalınarak QEMU kuyruğu boşaltılıyor. Kayıt dosyasına sonradan veri eklenmiyor.

Sıra, kanal genlikleri ve en az 40 kesit koşulları sürüyor. Son iki
parçanın başlangıcı kendi frekans çiftinin ortak sıfır geçişiyle
hizalanıyor. Ölçülen genlikte beklenen her örnek en çok üç S16 birimi
yuvarlama farkıyla karşılaştırılıyor. Son TCG kaydında HDA [32,49,50],
AC97 [30,50,50]. Her iki aygıtta da iki kez 48.000 kesintisiz stereo
kare geçti. `shift=0` ile de dört tam akış geçti.

## 2. Saat seçimi ve tarama

- `konak_bekle` monoton konak saniyesini kullanır. Soketin bağlanması
  ve konaktaki gözlem aralığı bu grupta.
- `vcpu_bekle` izlenen QEMU'nun en çok çalışan vCPU iş parçacığının etkin
  saniyesini ister. Ölçüm yoksa reddeder. HLT'deki süreyi ölçmek için uygun
  değildir. Mevcut `bekle` çağrıları çıktı, piksel ve olay yoklamaları için
  izli davranışlarını koruyor.
- `tik_bekle` negatif, kesirli, mantıksal veya gerileyen sayaçları ve
  sıfır hedefi reddeder. `@konuk_tiki` işaretli okuyucu doğrudan saniye
  saati ya da sıradan olay olarak geçirilemez. Anonim işlevin hangi
  donanımdan okuduğunu çalışma zamanında çıkarmak mümkün değil.
- `tests/qemu` içinde bekleme çağrılarını, süre karşılaştırmalarını ve
  sabit kesit sayılarını taradım. Parola kilidi, ARM boşta bekleme ve
  bağlantı kesintisi, klavye tekrarı, üç çift tıklama aralığı ve görev
  geçmişi artık tik hedefi kullanıyor. Görev geçmişinin 90 sn durma ve
  360 sn konak tavanı korundu. ARM zaman ve SMP deneyleri sayacın birçok
  tik boyunca ilerlediğini ayrıca denetliyor. Sabit uzunluklu veri biçimi
  ve örnek oranı iddialarını korudum.
- Çok çekirdekli x86 deneyinde ana çekirdekte 150 tik bekleniyor. Diğer
  çekirdeklerin sayaçları aynı QMP durdurmasında alınıyor. Dört fark da
  151 çıktı. USB klavye geçişinde hem hazır durumu hem bunun ardından
  ilerleyen tik şartı sürüyor. ARM bilet kilidinde asıl olay seri çıktı,
  süre kaynağı zaten konuk sayacı.
- `zamanla` ve takvim hatırlatması vadeyi `kem_tik` ile kaydediyor.
  Erken çıktı alt sınırlarını aynı birimde 30, 240 ve 500 tik olarak
  ölçtüm. Üst sınırlar konukta ve konakta 4, 6 ve 16 saniye. Çıktı ve
  tek çalışma iddiaları korundu. Gerçek gözlemler 59, 300 ve 757 tik.

### Ek ARM64 bulgusu

`calistir_arm_bosta106` içinde kabuk uyku ve uyanma ölçümleri geçti.
İlk masaüstü karesinden önce seri hatta `PANIK: dizi buyutulemedi (tahsis basarisiz)`
geldi. Aynı sonuç tabanın bekleme kodu ve tabanın masaüstüyle de oluştu.
QEMU'da PC 0x4013a12c, yerel `kem_os.elf` içinde `kem_dizi_buyut`.
`kem_bump` 1.092.942.416, `kem_son` 1.092.957.712 idi. Başlatılan
kullanıcı programının ilk satırına eklenen geçici iz bile görülmedi.
Çekirdek tahsis hatasının nedeni bu dalgada giderilmedi. Kapı artık
son komuttan sonraki paniği doğrudan bildiriyor. Klavye kuyruğunun ilk
pikselden önce kurulması şartı da sürüyor.

## 3. Tekrarlama ve bozma

Depo kökünde `make -j1 calistir_genis189` çalıştırılır. Kapı QEMU
başlatmadan aynı kâhinlere iyi ve bozuk gözlem verir. 60 ve 300 tik/sn
ile duran vCPU, hareketli UART, 3.099'da kalan sayaç, E0'dan sonra eksik
tuş, geciken kutu, kayıp seçim ve kayıp −1 hareketi sınanır. Öz ölçümü
için 0 ve 30 ms, ters veya donmuş damgalar, uygunsuz bellek tepesi ve
5.000 ms sınırı denenir. Seste iki pencere hizasında 27 ve 49 kesit,
tek kare eksiği, ortadaki sessiz blok ve eksik DMA sayacı reddedilir.

Gerçek kapıları sırayla çalıştırmak için aşağıdaki komut kullanılır.

```sh
make -j1 -f Makefile -f tests/drivers/Makefile.drivers \
  dalga56-oz dalga43-kilit calistir_dalga36_fare dalga43-gorev dalga45-muzik
```

Ürün karşı örneği için tabandaki `test/kullanici/masaustu.kem` dosyasını
aynı adla `build/` altında ayrı dizine çıkarıp `DALGA36_TERMINAL_KAYNAK`
ile yalnız fare kapısına ver. İz, çıkış veya son VT yanıtı kırmızı olmalı.
Aynı yolun düzeltilmiş kaynağı dört tam dönüşle yeşil olmalı.

## 4. Geniş takımın son yeşili

`tests/qemu/genis189.py`, kapı kaydının gerçek Make grafiğini okur.
Takım çalıştırmaz. Üreticinin yazdığı TSV hazır olduğunda o makinede
raporu bir kez içeri al. Makine adı verilmezse yerel konak adı kullanılır.

```sh
python3 -B tests/qemu/genis189.py --rapor build/surucu_genis.tsv
python3 -B tests/qemu/genis189.py --gun 7
```

`--dizin` varsayılanı `build/genis189`. Saklanacak koşumlarda kalıcı
bir dizin seçilebilir. Başka konaktan gelen rapor için dosyanın özgün
değişiklik zamanını koru ve `--makine` ile kaynak adı ver. Zaman, raporun
UTC yazım zamanı. Tek bir tarifin bitiş saniyesi raporda bulunmuyor.
Aynı içeriği yeniden okumak tarihi tazelemez. Başarı için `rc=0` ve
`tarif` veya `ortak` gerekir. Üreticinin sıfır kodla geçtiği sessiz
bir atlama varsa TSV tek başına bunu ayıramaz. Başarısız ve çalışmayan
kapılar eski başarıyı silmez. Her koşum atomik, ayrı bir dosyada tutulur.

Standart çıktıda kapı, son yeşil UTC, makine ve durum bulunur. Yedi günü
aşanlar için `BAYAT`, başarı görülmeyenler için `KAYIT YOK` uyarıları
standart hataya gider. Uyarı yeni bir başarısız test sonucu oluşturmaz.
Gelecek tarih ve bozuk kayıtlar reddedilir.

Yerel provada dört kapıyı `ZAMAN_KAYDI` ile ölçüp yalnız bu dört adı
`tools/kosucu/surucu_raporu.py` aracına verdim. 441 kapıdan dördü
`spark-3be1` için güncel, diğer 437'si kayıtsız çıktı. Ardından ayrı öz derleme koşumunun gerçek
çıkış kodunu, süresini ve bitiş zamanını aynı biçime aktardım. Son durumda
beş kapı güncel ve 436 kapı kayıtsız. Ayrıntılar
[ilerleme notunda](../../otomasyon/chatgpt/codex189_ilerleme.md).
