# Dalga 268 · Masaüstünde büyük belgeler

Düz metinde 4 MiB, yerel HTML'de 1 MiB açma ve son sözcüğü bulma geçti.
ARM64 TCG'de 41 olaydan sonra her tam kapanışta 1.057.280 bayt dolu kaldı.
Üç aramada komut sayısı ilk turdan üçüncüye %60'tan fazla azaldı.
Üretim x86_64 ELF'i 1.556.168 bayttan 1.552.440 bayta geldi.
64 KiB üzerindeki HTML metin görünümünde açılıyor. ARM64 kayıt akışı 1 MiB.

## 1. Önceki sınırlar

Taban h0/k121. Görevdeki MB değerleri ikili, 4.194.304 ve 1.048.576 bayt.
Dosyalar .txt, .kem, .ks, .md ve .csv için masaüstü düzenleyicisini,
.htm ve .html için metin tarayıcısını açıyor. Diğer düz metinler için
örnek uzantı .log. Dosyayı açan yola göre farklı sınırlara rastlandı.

| Yer | Önce | Sonra |
|---|---|---|
| belge_yukle, salt okunur | 65.536 bayt | Metin 4 MiB, doğrudan HTML 1 MiB |
| belge_duzenle_ac ve belge_oku | BELGE_SINIRI 4 MiB, ARM64 akışı 1 MiB | Aynı 4 MiB, önizleme sonrası olağan dosya okumaları |
| web_dosya_ac, yerel sayfa | HTTP için ayrılan 64 KiB | Yerel gövde sayfa bölgesinde 1 MiB |
| BAYT, HTTP ve grafik okuyucu | Gövdeyi arama alanı izliyor | Ayrı sınırlar korundu |
| 64 KiB üstü kopyalama ve kayıt | Akışa geçiş eşiği | Eşik korundu |
| ZIP, BELGE_IR_SINIRI ve önbellek | Arşiv, derleme ve önbellek bütçeleri | Korundu |

Bağımsız goster.elf tüm glifleri oluşturduğu için 64 KiB metin okuyor.
Terminal duzenle.elf için 256 KiB okuma ve 64 KiB olağan yazma sınırı var.
Bu iki program masaüstü açma yolunda yer almıyor. İkisi de değişmedi.

## 2. Parçalı okuma ve görünüm

Ortak okuyucu dosyanın boyunu alır, 16 KiB veya kalan bayt kadar ister.
Yedi bayt dönen ilk isteği izleyen okumada imleç yediden devam eder.
Başta boyu bilinen diziye ekler. Metinde satır başı sayısı boy/32 + 1
kapasitesini aşarsa dizinsiz gezinmeye geçer. Bu durumda uzak konuma
gitmek daha çok tarama gerektirir. Dosyanın tamamı bellekte tutulur.

Yerel HTML'de 65.536 bayta kadar önceki bağlantı, çapa ve biçim yolu
çalışır. Üstünde UTF-8 metin görünümü, satır kaydırma, Home, End,
Ctrl+F ve F3 var. Satır grupları ikili aranır. Her 32 satırda iki
tam32 ile dizin yaklaşık 256 KiB sınırında kalır. Arama, Türkçe harf
katlama sonrası kaynak bayt aralığını geri bulur. Ctrl+S ile özgün
HTML yazılır. Test bir MiB kopyayı FAT'tan yeniden okuyup karşılaştırır.

Bu görünümde bağlantı, çapa ve biçem etkileşimi yok. Basit etiketler,
tırnaklı alanlar, yorumlar, pre ve yaygın altı varlık işlenir.
script, style ve title bölümleri gösterilmez. Tam HTML ayrıştırması
ve bütün bozuk işaretleme biçimlerinde küçük sayfayla eşlik vaat edilmez.

## 3. Ölçüm

Tek sanal işlemci, ARM64 TCG, 1280×800 ve tr-q. Dalga 207 eklentisi
ile masaüstü ELF'inin olay başlangıcından sonraki sunuma kadar yürüttüğü
komutlar sayıldı. Aramada Ctrl+F, sorgu, Enter ve çizimler dahil.
Duvar saati yalnız kapı süresini gösterir. %3 altı fark kazanç sayılmadı.

| Son ölçüm | Açılış | PgDn veya HTML'de End | Son sözcüğü arama | Açılışta ek dolu bayt |
|---|---:|---:|---:|---:|
| Metin | 105.973.507 | 6.170.090 | 199.371.674 | 4.849.952 |
| Düzenleyici | 113.593.104 | 3.029.057 | 169.060.357 | 4.915.536 |
| HTML | 123.443.624 | 4.018.498 | 65.664.628 | 2.803.360 |

Ölçüm başlık ve hizalamayı içerir, serbest listeyi doluluktan düşer.
Yığının ulaştığı üst nokta 6.104.080 bayt. Üst nokta kapanışta geri
çekilmez. İki pencere küçük dosyalarla hazırlanıp kapatıldıktan sonra karşılaştırma
aynı süreçte yapıldı. Her büyük pencere kapanınca ayrılmış bloklar
serbest listeye döndü. İkinci 4 MiB pencere için yer kalmadığında
ilk belge korunuyor.

## 4. Hatalar

- Erken dosya sonu için “Okuma yarım kaldı. Yeniden açın.”
- Aygıt hatası için “Aygıta erişilemiyor. Bağlantıyı denetleyin.”
- Değişen dosya için “Dosya değişti. Yeniden açın.”

Kısa okuma, erken son ve -19 yalnız geçici test ELF'inde üretildi.
Fiziksel aygıt çıkarılmadı. İki değişim geçici FAT'ta gerçekten
dosya kesilerek sınandı. Boy ve FAT tarih/saat alanları açılışta,
önizleme sonrasında ve son okumadan sonra karşılaştırılır. Aynı
boydaki ve aynı zaman damgalı bir değişiklik gözden kaçabilir.

## 5. Düzenleyici

İlk karede 16 KiB önizlemenin son kod noktası dışarıda bırakılır.
Sonra belge baştan ve tam olarak okunur. Büyük düzenleme tamponuna ilk
eklemede yeniden iki kat yer istenmesin diye 1 MiB üzerindeki önizlemeli
belgelerde 4 MiB kapasite ayrılır. Sınırda seçimi değiştirme, ş ekleme
ve geri alma geçti. Kaynak dosyalar diskte değişmedi. ARM64'te 1 MiB
üzeri düzenlemeleri tek işlemde kaydetmek çekirdek akış sınırına takılır.

## 6. Kapı ve bozmalar

```sh
/home/msyrt/sinirli.sh make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_belge268
KEMGU_HIZLANDIRICI=tcg KEMGU_ELF_ONBELLEK=1 /home/msyrt/sinirli.sh python3 -B tests/belge268/boz.py
```

Kapının kendi tarifi 60 saniye ile sınırlı. Çekirdek önkoşulu ayrı.
Geçici ELF ve FAT, build altında oluşturulup silinir. Olay sırası,
tek açılış ve bitiş, tam veri, disk dizini ve her olayın ölçümü aranır.
Üç bellek bozması kapanış, tepe ve dosya boyu koşullarını ayrı ayrı
reddettirir. Kaynak bozmaları için geçici ELF'in son olaya ulaşması
ve yalnız beklenen olayların reddedilmesi gerekir.

## Ek havuz · En pahalı üç işlem

İlk işlevsel sürüm ve iki iyileştirme turunda aynı 32 olay kullanıldı.
Tabanda bu belgeler son sözcüğe kadar açılmadığı için kıyas işlevsel
sürümle başlar. İkinci turda akış eşleştiricisi ve ön ek tablosu,
üçüncüde eşleşme ve yarım skaler yokken ASCII ilk harf elemesi var.

| Arama | İlk | İkinci | Üçüncü | İlkten düşüş |
|---|---:|---:|---:|---:|
| Metin | 647.474.984 | 478.599.400 | 199.343.714 | %69,2 |
| Düzenleyici | 617.162.326 | 448.286.742 | 169.031.056 | %72,6 |
| HTML | 170.298.195 | 131.277.581 | 65.687.717 | %61,4 |

Satır gruplarına geçince aynı HTML örneğinde açılış 168.424.841
komuttan 124.405.137 komuta indi. Son kapıya gizli öğeler, Türkçe
katlama, iki pencere ve kayıt gibi ek denetimler eklendi.

## Boyut ve bulgular

ARM64 üretim ELF'i 1.369.392 → 1.365.960 bayt. PC'de görev tavanı
1.564.168 ve imaj tavanı 1.572.864 bayt. Son boyutun bu iki tavana
uzaklığı sırasıyla 11.728 ve 20.424 bayt.

- [C268-001 · ARM64 okuma akışı](codex268_yamalar/C268-001.md)
- [C268-002 · Yerel HTML tamponu](codex268_yamalar/C268-002.md)
- [C268-003 · Kapanışta kalan blok](codex268_yamalar/C268-003.md)
- [C268-004 · İkinci büyük pencere](codex268_yamalar/C268-004.md)

Derleyici kusuru gözlenmedi. Koşum sonuçları ve sınanmayan takımlar
[ilerleme notunda](../../otomasyon/chatgpt/codex268_ilerleme.md).
