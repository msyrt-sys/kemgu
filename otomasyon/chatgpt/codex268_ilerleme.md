# Dalga 268 ilerleme notu

31 Aralık 2026, TSİ. Taban h0/k121 (0cb08bb52), görev f5f38ce85.
Yerel dal codex/dalga268. Koşumda sinirli.sh, make -j1, tek QEMU.
Son paralel koşum eki uyarınca bölüm kapıları ve kapanış listesi kullanılıyor.
Tam, geniş ve dayanıklılık takımları entegrasyona bırakıldı.

## 1. Sınırlar · 00.05

- masa231_boy 60 sn, ARM64 1.369.392 ve PC 1.556.168 bayt. PC için
  görev tavanı 1.564.168 bayt. Hazır yerel derleyici ve araçlar kullanıldı.
- Masaüstünde Dosyalar .txt, .kem, .md, .ks ve .csv için düzenleyiciyi
  açıyor. BELGE_SINIRI zaten 4 MiB. İlk 16 KiB önizlemenin ardından
  belge_oku FAT akışına geçiyor. Satır dizisinin her LF için büyümesi
  ve 8 MiB ortak yığın büyük ve sık satırlı dosyalarda risk oluşturuyor.
- Diğer metinler MENU_GORUNTULEYICI yolunda belge_yukle tarafından
  64 KiB ile sınırlanıyor. .htm ve .html için web_dosya_ac yerel dosyayı
  HTTP gövdesine sığdırıyordu. 64 KiB üstünde arama tamponu başlıyor.
  HtmlHarf tek başına üç tam32 alan taşıyor. 1 MiB ASCII sayfa için
  yaklaşık 12 MiB gerekiyor. Önceki 1 MiB deneyi Linux'taydı.
- BELGE_IR_SINIRI derleyici çıktısı, ZIP oluşturma, HTTP indirme,
  grafik okuyucu ve önbellek ayrı bütçeler. 64 KiB üstündeki kopyalama
  ve kayıt dalları akış eşiği. Bağımsız goster.elf 64 KiB metin için
  tüm glifleri kuruyor. Terminal duzenle.elf 256 KiB okuyor ve normal
  yazmayla 64 KiB kaydediyor. Masaüstü bu iki ELF'i çağırmıyor.

## 2a. Düz metin · 00.09

- Taban calistir_html264 36 sn, mevcut tablo ag, json, temel-matematik,
  temel-sayisal için eski. Tablonun araçla yenilenmesi sona bırakıldı.
- İlk ARM64 TCG deneyi iki metin yolunda da açma, sayfa ve son sözcükte
  kırmızı. Düzenleyicide ayrıca ARM64 afd_akis 1 MiB üstünde -12 veriyor.
  16 KiB normal FAT okumalarıyla aynı FAT içeriğinde 8/8 yeşil, iki
  kapanışta da 991.696 bayt. Bu noktada HTML için üç ret beklendiği gibi.

## 2b. Yerel HTML · 00.11

Bir MiB HTML ve iki adet dört MiB metin açılışını aynı QEMU oturumunda
sınadım. 13/13 geçti (39 sn). Gerçek metin tarayıcısında 65.537 bayt
kabulü ve 1.048.577 bayt reddiyle 27/27 ve iki PSF denetimi geçti (28 sn).
Büyük HTML'de bağlantı ve biçim nesneleri yerine UTF-8 metin ve satır
aralıkları var. Özgün gövde kaydetme için sayfa bölgesinde tutuluyor.
Ölçüm eklenmemiş PC ELF 1.560.328 bayt.

## 3. Maliyet · 00.12

16/16 olay, 3/3 bellek bozması. Dalga 207 eklentisiyle olay girişinden
sonraki sunuma kadar masaüstü ELF komutları sayıldı. İlk turda metin
ve düzenleyici araması yaklaşık 648 ve 617 milyon komut. HTML araması
170.522.682, açılışı 168.565.071. En pahalı üç olay aramalar.
Satır kırma tek başına 72.688.343 komut. Her kapanıştaki doluluk
ısınma penceresi kapandığındaki doluluğa eşit.

## 4. Okuma hataları · 00.16

Kısa ilk okuma, erken EOF, ENODEV, son denetimden önce ve önizlemeden
sonra değişme, 4 MiB + 1 retleriyle 29/29 geçti (31 sn). İki kesmeyi
FAT üzerinde de doğruladım. İlk denemede gereksiz Esc oturumu kapattı.
Beklemeyi sonlandırıp düzelttim. FAT kâhininde dizin adı IS olmalı.
İkinci tarayıcı kapanışında 65.584 bayt ek blok ölçüldü. Boş sayfa ve
konumlar pencere bölgesine taşınınca tüm kapanışlarda 991.696 bayt.
Ara PC deneyi 1.564.464 ile bütçenin 296 bayt üzerindeydi.

## 5. Düzenleyici · 00.18

4 MiB içinden son sözcüğü değiştirme ve geri alma, sınıra iki bayt
kala ş ekleme, geri alma ve iki kaynağın diskte değişmediği doğrulandı.
Salt okunur pencerede yazma metni değiştirmedi. 32/32, 49 sn.
Önizlemeden açılan büyük belgede ilk eklemenin yeni bir çift boyutlu
tampon ayırmasını önledim. MasaTerminal içinde boş sayfanın tamamını
taşımak yerine tek yuvada tutmak PC imajını 1.552.176 bayta indirdi
(ekleme payı değişikliğinden önceki ölçüm). Ham işaretçiden doğrudan
değiştirilebilir başvuru denemesi T022 ile reddedildi ve çıkarıldı.

## 6. Kapı · 00.18

calistir_belge268 hazırlanan ARM64 çekirdeğiyle 49 sn, 0 atlama.
Derleme, FAT kurulumu, tek TCG konuğu ve bellek bozmaları 60 sn
sınırının içinde. Dalga 35 üzerinden ARM sürücü kapısına bağlı.

## Ek havuz · İkinci tur · 00.19

Aynı 32 olayla 30 sn, atlama yok. Önek tablosu ve akış eşleştiricisi
kullanılınca metin, düzenleyici ve HTML araması sırasıyla 647.474.984 →
478.599.400, 617.162.326 → 448.286.742 ve 170.298.195 → 131.277.581
masaüstü komutu. Kıyaslar ARM64 TCG, giriş tuşları ve sunum dahil.

## Ek havuz · Üçüncü tur · 00.19

Yarım UTF-8 kodu ve eşleşen ön ek yokken ASCII ilk harf elemesiyle
199.343.714, 169.031.056 ve 65.687.717 komut. Aynı 32 olay ve üç
bellek bozması 35 sn, atlama yok. İlk tura göre üç düşüş de %60 üstü.

## Yoğun HTML ve kayıt · 00.29

VARSAYIM · MB için ikili sınır, masaüstündeki yerel tarayıcı ve metin
düzenleyici esas. 64 KiB üstündeki HTML metin görünümünde açılıyor.
Her 32 satır için tek aralıkla normal HTML açılışı aynı örnekte
168.424.841 → 124.405.137 komut. Satır sonlarıyla dolu bir MiB pre
örneğinde End son hücrede s harfine ulaştı. 35/35 geçti (28 sn).
İlk istekte 7/64 bayt, Türkçe I/ı, gizli bölüm ve &amp; denetimi,
Ctrl+S ile kaydedilen bir MiB özgün HTML'nin FAT'tan birebir
karşılaştırması dahil 37/37 geçti (29 sn).

## Gerileme denetimleri ve bozma aracı · 00.35

- calistir_belge268 37/37, 28 sn. calistir_masa254 42/42, 29 sn.
  calistir_masa261 48/48 ve ikinci açılış, 34 sn. calistir_masa248
  7 ölçüm, 1.000 aç-kapa ve 27 bozma, 51 sn. Atlanan kapı yok.
- calistir_x86_masa100 119 sn. Terminal, FAT, resim, ayar ve izleyici
  geçti. Bu koşumda ikinci pencere için bellek denetimi de kaynakta.
- tests/html264/boz.py 37 sn, beklenen retler görüldü. Yeni sınır
  iletisini silmek buyuk olayında kırmızı.
- İlk belge268 bozmasında kısa okumanın bozuk iletisi hata kutusu açtı.
  Kutu kapanış tuşunu yutunca sonraki pencereler üst üste birikti ve
  dizi büyütme başarısız oldu. Bu denemeyi başarılı bozma saymadım.
  Geçici kopyadaki bozuk iletileri kutu açmayacak şekilde ayırdım.
  Ayrıca normal iki büyük pencere açılışını ayrı bir olaya dönüştürdüm.

## İkinci pencere · 00.36

08fd1f0db'deki metin okuyucuya iki kez 4 MiB dosya açtırınca ilk
altı olaydan sonra dizi büyütme paniği görüldü. Büyük blokları
ayrı ayrı yoklayan sürümde 39/39 olay ve bozuk kopyada 12 beklenen
ret görüldü. Ancak bir pencere ısıtıp iki pencere kullanan ölçümde
duzen_kapat için 991.696 yerine 1.057.280 bayt kaldı. Bellek koşulu
kırmızı. Küçük dosyalarla iki yuvayı da hazırlayan deneye geçtim.
Köprü kartı ve 323 test 72 sn, atlama yok. masa231_boy 26 sn.

## İki yuvalı ısınma ve son bozmalar · 00.38

term_yeni yeni pencereler için kalıcı ızgara kuruyor. İki küçük dosya
ile iki yuvayı hazırlayıp kapattım. Bellek sınırlarını değiştirmedim.
41/41 olay geçti. Isınma sonrasındaki 1.057.280 bayt, büyük metin,
düzenleme, HTML ve bütün hata kapanışlarında aynı kaldı. Üst nokta
6.104.080 bayt. Önbellekli kapı 5 sn. Üç bellek bozması ve ayrı geçici
ELF'te beklenen 13 ret doğrulandı (28 sn). İlk kısa okumayı reddetmek
hem hazir hem yuva_don denetiminde görüldü.
Son üretim kaynağıyla calistir_masa254 29 sn, calistir_masa261 30 sn,
calistir_masa248 48 sn. Üçü de geçti, atlama yok.

## Kapanış · 00.40

Koşum komutu `/home/msyrt/sinirli.sh make -j1 -f Makefile -f tests/drivers/Makefile.drivers D84_ARM_HAZIR=1 TABAN=h0/k121 HEDEF`.
ARM çekirdeği başta yerelde kuruldu. Hazır çekirdekle yeni ELF önbelleği
dizini kullanılarak 41 olayın derlemesi ve QEMU deneyi 29 sn sürdü.
Kayıt ve kapsam denetimleri ilgili dosyalar commit edildikten sonra yapıldı.

| Hedef | Süre (sn) | Çıkış | Atlanan |
|---|---:|---:|---:|
| calistir_belge268 | 29 | 0 | 0 |
| calistir_html264 | 33 | 0 | 0 |
| calistir_masa254 | 29 | 0 | 0 |
| calistir_masa261 | 30 | 0 | 0 |
| calistir_masa248 | 48 | 0 | 0 |
| calistir_x86_masa100 | 119 | 0 | 0 |
| calistir_sabotaj158 | 3 | 0 | 0 |
| calistir_kapi_kayit | 3 | 0 | 0 |
| calistir_kapi178 | 3 | 0 | 0 |
| calistir_kapi_kapsam | 2 | 0 | 0 |
| calistir_uretilenler | 5 | 0 | 0 |
| calistir_belge_baglari | 2 | 0 | 0 |
| calistir_tarif_tasinabilir | 0 | 0 | 0 |
| calistir_chatgpt_kopru | 72 | 0 | 0 |
| lint | 9 | 0 | 0 |
| masa231_boy | 26 | 0 | 0 |

- HTML264 bağımsız düzen kâhini 66 sayfayı doğruladı. 5.000 kesme,
  2.500 bayt bozması, 27/27 ARM64 olayı ve iki PSF sınaması geçti.
  Tabanın dört eski satırını tests/html264/duzen.py --yaz yeniledi.
- tools/sabotaj/denetle.py --yaz ile envanter güncellendi. 1.198 kayıt,
  469 statik olarak çözülemeyen kayıt, 0 hata. Üç yeni dolaylı çağrı
  kapi.py içindeki geçici olay, dosya ve bellek ölçümü eklemeleri.
  Bozuk ELF ayrıca gerçekten çalıştırıldı.
- tools/kapi/uretilenler.py --derleyici build/kemgu --yaz yalnız kapı
  yüzeyi haritasını yeniledi. 65 türev güncel. Kapı kayıt denetimi
  1.383 canlı satır ve 1.075 kapı buldu. Lint uyarısı yok.
- İlk belge bağları denemesinde docs/drivers ve otomasyon raporlarını
  da listelemiştim. Araç yalnız kök ve belgeler altındaki Markdown
  dosyalarını sayıyor. Bu dalgada o kapsama yeni belge eklenmediği
  için Dalga 264 gibi envanterde yalnız başlık var. Son denetim 163
  belge ile geçti.
- Son paralel koşum eki doğrultusunda bölüm kapıları ve yukarıdaki
  kapanış kapıları kullanıldı. test_secili şemsiyesi, tam takım, geniş
  ve dayanıklılık takımları çalıştırılmadı. Birleştirme Claude'a ait.
  Yalnız yerel commit. Görev dosyası, dal adı ve derleyiciler korundu.
