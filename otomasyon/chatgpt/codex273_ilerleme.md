# Dalga 273 · h0/k121 (fcaaea2be) üzerine 3b264c8f3

31 Aralık, yerel saat. Son paralel koşum eki gereği bölüm kapıları
ve kapanış listesi kullanıldı. test_secili şemsiyesi, tam, geniş ve
dayanıklılık takımları çağrılmadı. Tek QEMU, make -j1, sinirli.sh.

## 1 · 01.26

- calistir_kem_os_arm geçti. calistir_arac271 iki kez 30/30,
  FAT 19/19, eşlik 30, deney 41,59 sn, önkoşulla 80 sn.
- Tabanın 1 MiB üzerindeki ekran görüntüsü ARM'da RET261 resim.
  İlk hata kutusu kapanışları da etkiledi. Yama sonrası iki konukta
  PNG, son baytı eksik kopya ve sınırda ikiye bölünen Ş ile arama
  dahil 6/6, 39,81 sn. PC önyükleme metnindeki PANIK sözcüğünün
  yanlış alarma yol açmaması için kabuk başlangıcını ayırdım.
- Yazma ve ham sistem çağrısı sınırı C273-001'de kayıtlı.

## 2 · 01.30

- 1.048.576 bayt HTML. İlk href 16 KiB sınırında. ARM 13/13,
  calistir_belge268 41/41 ve üç bellek bozması geçti. Sıra, ayraç,
  başlık, bağlantı rengi ve dosya arama sınırını bozan ELF 7/13.
- PC ilk deneme 1.564.776 ile büyüme bütçesini aştı. Genel arama
  penceresinin iki yolunda aynı büyük kaydı geri yazma birleştirilince
  1.556.584. masa_genel_arama_ac 0x4af5 yerine 0x26f9 bayt.

## 3 · 01.33

- ARM64'te Tab, Enter, fare, Shift+Tab, eksik çapa, geri/ileri, Ctrl+F
  ve F3 dahil 23/23. Konum kaydını sıfırlamak, hedefi 0 yapmak ve
  F3 sorgusunu değiştirmek önceki altı reddin üstüne beş ret ekledi.
- PC 1.560.784 ile bütçeyi 344 bayt aştı. Galeriyle ortak yazımın
  boyut getirisi olmadı, kaldırdım. Grafik okuyucunun paketini alan
  alan taşımak yerine tek dizi yuvasında tutunca 1.556.688 oldu.

## 4 · 01.34

- İki mimaride 23/23 ve dörder bellek bozması, 49,81 sn. HTML farkı
  3.125.040 bayt. Tepe ARM 4.538.576, PC 4.702.416 bayt. Kaydırma
  boyunca sabit doluluk, kapatınca sırasıyla 991.696 ve 1.155.536.
  ARM açılış 124.167.436, PgDn 4.020.087, End 3.911.118 komut.

## 5 · 01.36

- Her mimaride 70/70. Kitaplıktaki 46 belgenin her biri Dosyalar
  açma yoluyla yeni pencerede. Başlık, adres, gövde baytı, harf ve
  bağlantı sayısı bağımsız Python HTMLParser ile karşılaştırıldı.
- Dalga 207 sayacı 64 aralığı aşınca QEMU eklentisi başlatılamadı.
  Kitaplığı tek ölçüm aralığına aldım. 46 ayrı içerik ve RAM denetimi
  duruyor. Soğuk iki ELF derlemesi dahil 61,69 sn, süre hedefi açık.

## 6 · 01.37

- calistir_html273 önbellekli 22,26 sn, iki kez 70/70. Tek 60 sn
  sınırı ve sırayla iki konuk. 207 sayacı, dönüşler ve serbest
  liste birlikte okunuyor. Bozma koşusu ayrıca çalıştırılıyor.

## İkinci tur · 01.40

- İlk kayıt denetimi 264 ve 05 ile, sonraki 200 ile çift desen buldu.
  Var olan eşlemeleri koruyup 268 düzenini uyguladım. Commit sonrası
  kapi_kayit ve kapi178 geçti. 1.409 canlı satır, 1.080 kapı.
- Tek olaylar içinde en pahalı içerik arama, açılış ve fare. 46
  sayfanın toplamı bu sıralamaya katılmadı. İki konuk 70/70, 47,36 sn.
  ARM 94.319.618 / 104.136.568 / 4.106.616, PC 103.069.373 /
  108.165.151 / 4.435.919 komut. HTML ek 2.797.232 bayt.
- PC 1.556.720. Dalga 268'in hata ekleme noktasına yeni hedef
  adresini aktardım. 41/41, asıl dosyanın tam kopyası geçti.

## Üçüncü tur · 01.43

- İki mimaride 70/70, 51,25 sn. ARM 79.639.580 / 88.601.038 /
  4.005.269, PC 84.194.898 / 91.258.471 / 4.332.872 komut.
  Aramada ASCII büyük harf dışında katlama yok, HTML'de düz UTF-8
  aralıklarını toplu ekleme ve önceden hesaplanmış satır sınırı var.
- Çizimde son biçimi tutma farede %3 altı. 7.000 bağlantılı ek
  örnekte Home+PgDn 6.803.672 → 6.783.841, End 3.396.238 →
  3.386.170. Bu deneme kaldırıldı. Aynı ölçümde açılışın
  152.026.568 komutu kem_nul_ara içindeydi. Eklenti 64 aralığı
  aşmadı. Bozuk ARM ELF'i 59/70, beklenen 11 ret.

## Yoğun etiketler ve sınır bozması · 01.50

- Etiket adlarını doğrudan karşılaştırınca aynı 7.000 bağlantının
  ARM64 açılışı 196.407.924 → 29.602.790 komut. Son geçişi aşan
  8.192 bağlantı ve kapanışsız 20.000 li için ayrı açma ve kapama.
- Son soğuk calistir_html273 deneyi 43,91 sn. İki kez 74/74 ve
  dörder bellek bozması. ARM64 ve PC üretim boyları 1.370.560 ve
  1.556.824 bayt. HTML ek 2.797.232. Son kapanış 991.696 ve 1.155.536.
- İlk toplu bozma 13 ret verdi. Sıra numarasını artırmamak, uzun
  listede sayının büyümesini de önledi. Bunun yerine nokta işaretini
  bozdum. tests/html273/boz.py geçici ARM64 ELF'inde son olaya kadar
  gitti. 60/74 ve yalnız beklenen 14 ret. fft.html başlığını silmek
  kitap8'i reddettirdi. tests/belge268/boz.py de 13 beklenen ret verdi.
- 268, 264 ve 254 sırasıyla 41/41, 27/27 ve 42/42 geçti. PC masaüstü
  terminal, dosyalar, ayar ve izleyici geçti. Köprü kart + 323 test.

## Kapanış · 01.51

`/home/msyrt/sinirli.sh make -j1 -f Makefile -f tests/drivers/Makefile.drivers TABAN=h0/k121 HEDEF`
ile başladım. calistir_kem_os_arm önkoşulu kurulduktan sonra
D84_ARM_HAZIR=1 kullandım. ARM önyüklemesi GICv2 ve GICv3 ile geçti.
Dört koşuda da RAM en çok 1 GiB olduğu için üst bellek alt sınaması
atlandı. KEMGU KEM-OS OK dört kez geldi. Diğer kapılar için süreler
make çağrısının tam saniye cinsinden duvar süresi.

| Hedef | Saniye | Çıkış | Atlanan |
|---|---:|---:|---:|
| calistir_html273 | 18 | 0 | 0 |
| calistir_arac271 | 24 | 0 | 0 |
| masa231_boy | 45 | 0 | 0 |
| calistir_belge268 | 29 | 0 | 0 |
| calistir_html264 | 31 | 0 | 0 |
| calistir_masa254 | 28 | 0 | 0 |
| calistir_x86_masa100 | 77 | 0 | 0 |
| calistir_chatgpt_kopru | 74 | 0 | 0 |
| calistir_sabotaj158 | 3 | 0 | 0 |
| calistir_kapi_kayit | 3 | 0 | 0 |
| calistir_kapi178 | 4 | 0 | 0 |
| calistir_kapi_kapsam | 1 | 0 | 0 |
| calistir_uretilenler | 7 | 0 | 0 |
| calistir_belge_baglari | 1 | 0 | 0 |
| calistir_tarif_tasinabilir | 0 | 0 | 0 |
| lint | 10 | 0 | 0 |

- HTML273 önbellekli deney 16,57 sn. İki mimaride 74/74.
  Önceki 43,91 sn koşusuyla IS273 satırları aynı. ARAC271 tekrarında
  20,29 sn, her mimari 30/30 ve FAT 19/19.
- HTML264 bağımsız 66 sayfada 0 fark, 5.000 kesme, 2.500 bayt
  bozması. 268'in kesinti kancası yeni okuma adresini kullanıyor.
- tools/sabotaj/denetle.py --yaz ile üç dolaylı çağrı eklendi.
  Bunlar bellek ölçümü ve toplu kitaplık zamanlaması için geçici
  kaynak değişimleri. 1.226 kayıt, statik olarak çözülemeyen 497,
  hata 0. Geniş takımın yaş ölçümü yok.
- uretilenler_yenile yalnız kapı yüzey haritasını yeniledi.
  65 türev güncel. Harita satırlarının commit'inden sonra kayıt
  denetimi 1.409 canlı satır ve 1.080 kapı buldu. Kapsam 631/631,
  taşınabilir tarifler 243 dosya. Lint uyarısız.
- Belge bağları 163 belgeyi doğruladı. Kök ve belgeler altında
  yeni Markdown belgesi yok. Bu nedenle codex273_belgeler.tsv
  Dalga 268 gibi yalnız sütun başlıklarını içeriyor.
- Üretilen iki tablo ayrı son commit'e ayrıldı. h0/k121 farkındaki
  görev dosyası 3b264c8f3'ten geliyor ve aynı kaldı. Derleyici,
  çalışma zamanı ve kök Makefile değişmedi. Birleştirme, dal
  değişikliği, push ve PR yok. Teslim takımını entegrasyon koşacak.
