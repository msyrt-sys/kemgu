# Dil turu · Dalga 291

31 Aralık, ARM64 Linux. Başlangıç 05.14, taban 98a297717 (h0/k121
5864f59f7 ve görev). Elle koşumlar sinirli.sh içinde. Paralel ek
gereği tam, geniş ve dayanıklılık takımları yok. Bölüm seçimlerini
`python3 -B tools/kapi/kapi_secici.py --taban 98a297717` ile önceden
okudum. Tam takım seçildiğinde yalnız bölüm kapısını çalıştırdım.

## 1 · 05.18 · Dersler

25 sayfanın kendi örnekleri 2,08 sn içinde derlendi ve beklenen
çıktıyla bitti. Merhaba yerine Selam yazan program 0 döndü, çıktı
denetimi reddetti. Belge bağları 191 belgeyle geçti. Seçim test_tumu.
İlk denemede olmayan bir yazdırma adı T002 verdi. Koşulu doğrudan
eğer içinde gösterdim. Dizi boyu için G003 önerisiyle açık tip ekledim.

## 2 · 05.19 · Alıştırmalar

6,49 sn, 75 programın çıkışı 0 ve çıktısı tam eşit. Çözümlere
derslerdeki 50 yanlışı ayrı ayrı uyguladım. 50 kez çıkış 1,
51 konum ve ilk iletiler eşleşti. 22. derste in için P201 ardından
P070 geliyor. Üç bozma reddedildi. T002 yerine T003 tanı farkı,
tırnağı geri koyma çıkış 0, aynı yanlışın tekrarı iki yanlış
denetiminde durdu. Bağlar geçti. Seçim test_tumu.

## 3 · 05.20 · Sıra

6,44 sn. Derleyicinin --ast dökümünü 75 kez okudum. Türler, işleçler,
yerleşik çağrılar, ikinci kol, parametre sayısı ve tip çıkarımı dahil
kavramları ilk dersleriyle eşledim. Örnek ve çözüm kendi konusunu
göstermeli. Başlangıç o konuyu eksik bırakabilir. Derlenen 02–25
örnekleri önceki derse alındığında 24/24 erken kullanım reddedildi.
Seçim test_tumu.

## 4 · 05.21 · Geçiş

C, Python ve Rust sayfalarıyla 78 çalışan program, 6,78 sn.
Üç ayrı derlenen bozma 5 ve 10, 3, Yer yok verdi. Üçü de beklenen
çıktıdan ayrıldı. Bağlar 194 belgeyle geçti. Seçim test_tumu.

## 5 · 05.24 · HTML

İlk kopya 41.938 bayt, 261 bağ, 79 çapa. Üretim okuyucusuyla
23.412 harf, biçimler, bağlar ve 31/79 sütundaki satır uçları
eşleşti. 79 sütunda en uzun bölüm 20 satır. Konak 7,87 sn.
Bozmalarda geçersiz ilk hedef, yinelenen kimlik, 33 satırlık ders
ve 64 KiB aşımı reddedildi. Bağlar geçti. Seçim test_tumu.

ARM64 TCG konuğunda geçici FAT üzerindeki tur.html açıldı.
Açılış, Tab, Enter, geri, son ve arama 6/6. FAT'a giden kopyanın
ilk hedefi 01 yerine 02 olunca sec ve git RET verdi, öteki dört
adım geçti. calistir_html273 ayrıca ARM64 ve x86_64 için 74/74
olay, hazırlık dahil 138 sn. Önkoşuldaki dört düşük RAM açılışında
üst bellek atlandı. Dört başka iz bir sınamanın kendi sayacıydı.

## 6 · 05.25 · Kapı

calistir_tur291 ilk kez 7,18 sn, atlama yok. 01 çözümü Dur yazınca
program 0, make 2 ve çıktı farkı. Kaynak bayt bayt geri alındı.
calistir_tur291_arm aynı üst yapımın hazır ARM imajıyla 6/6 geçti
(D84_ARM_HAZIR=1, imajı calistir_html273 kurdu). Seçim test_tumu.
İki hedef ayrı 60 saniye sınırında, sırasıyla konak ve ARM altında.

## Ek havuz · İkinci tur · 05.26

Harita commit sonrasında 1472 canlı satır, 1095 kapı, 94 istisna.
Kayıt, kapi178, kapsam ve taşınabilirlik geçti. Seçici dokuz hedef
önerdi. Paralel ekteki kısa listeye göre iki şemsiyeyi açmadım.

12–15 çözümlerinde aynı dört derlenebilir koşul bozukluğunu ölçtüm.
Koşulu doğru veya yanlış yapma, bütün küçük işaretlerini küçük eşit
veya büyük eşit yapma. İlk sonuçlar ders sırasıyla 2, 2, 3, 1.
En düşük üçüne 14 yaş, 6 stok, 9 ve 17 saat girdilerini ekledim.
Sonuçlar 3, 3, 3, 3 oldu. calistir_tur291 10,07 sn.

## Ek havuz · Üçüncü tur · 05.27

Aynı üç çözümü bu kez sınırda çalıştırdım. 13 yaş, 5 stok, 8 ve 18
saat girdileriyle küçük eşit hataları da yakalandı. Sonuç 4, 4, 3, 4.
Seçim yine dokuz hedef. calistir_tur291 12,07 sn. Kontrol olarak
tutulan 14. derste koşulu yanlış yapma hâlâ sessiz kaldı.

## Son sınır · 05.28

14. dersin 39 liralık girdisi yanlış sabitini yakaladı. Böylece
16/16 oldu. Dizi tipinin Markdown içinde etiket gibi okunmasını
önlemek için dil öğelerini kod olarak işaretledim. Konak 12,59 sn,
HTML 42.923 bayt, 79 sütunda en çok 20 satır. 194 belge geçti.

## Kapsam düzeltmesi · 05.31

İlk calistir_uretilenler 50 kaynağı kapsam dışında buldu. Kök
graf yalnız sürücü alt yapımındaki önkoşulları görmüyor. Kaynakları
içerikleri aynı kalacak şekilde ornekler/tur altında topladım.
Köprüye mevcut örneklerle aynı yöntemle bir çağrı ekledim. Kendi
yolunda 50 kaynak tip denetiminden geçti. Boş dizin 50 eksikle
reddedildi. İkinci denetimde yalnız yüzey haritası bayat kaldı.
Konak 13,44 sn ve belge bağları geçti. HTML baytları değişmedi.

## Kapanış

Linux paketini geçici bir dizine açtım. Proje280'in Landlock
düzeneğiyle depo okuması reddedildi. Ardından her programı ayrı
ayrı dene.kem dosyasına yazarak dizindeki gerçek komutu çalıştırdım.
78/78 program aynı çıktıyı verdi. Oturum sonunda paket silindi.

Make hedefleri için sinirli.sh altında -j1 ve iki tarif dosyası
kullanıldı. Örnek çağrı aşağıda.

```sh
/home/msyrt/sinirli.sh make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_tur291
```

| Hedef | Ölçüm |
|---|---|
| calistir_tur291 | 13,44 sn. 78 program, 50 ret, 24 erken kullanım, 16/16 koşul hatası |
| calistir_tur291_arm | İmaj hazırken son HTML ile 6/6, TCG |
| calistir_ilkgun159 | 80 ret ve düzeltme, 6 komşu testi ve 500 düzenleme |
| calistir_proje280 | 9,31 sn. 48 komut, 9/9 bozma |
| calistir_basvuru260 | 16,80 sn. 3332 bağ, 52 program, 410 işlev, 16 bozma |
| calistir_html273 | Her iki mimaride 74/74. Kendi süresi 60,68 sn, önkoşullarla 138 sn |
| calistir_belge_baglari | 194 belge, 58 tarihsel veya dış ad, 40 kısa ad |
| calistir_chatgpt_kopru | 79 sn. 50 tur kaynağının tip denetimi, kart ve 323 test |
| calistir_kapi_kayit | 1472 canlı satır, 1095 farklı kapı ve 94 gerekçeli istisna |
| calistir_kapi178 | 10 sınama, 4 bozma |
| calistir_kapi_kapsam | 631 kalıp ve 631 giriş |
| calistir_tarif_tasinabilir | 257 dosya |
| calistir_sabotaj158 | 23 test, 1286 kayıt, 557 çözülemedi, 0 hata |
| calistir_uretilenler | 65 dosya güncel, yeniden denetimde değişiklik yok |
| lint | 10 sn, uyarı yok |

Ek olarak x86_64 için HTML273 açılış tarifini geçici dizinde
konuk.py içindeki aynı altı olayla kullandım. Ağ kartı kapalı.
İlk denemede altı OK geldi ama açılış öncesi ve sonrası ayrılmadığı
için denetim rc 1 verdi. İkinci koşumda tek KABUK_HAZIR, tek BITTI261
ve altı OK görüldü. PANIK içeren tek satır kabuktan önceki
`TAHSIS PANIK 1114112 32768` idi. Dalga63 disk deneyi bu kaydı bekliyor.
HTML273 gibi kabuk sonrasını denetleyince rc 0. Bu ek ölçüm kalıcı
bir kapı değil. İki konukta da denenen dosya son 42.923 baytlık HTML.

İlk sabotaj158 çağrısı bayat envanterle rc 2 verdi. Kaynaklar
tamamlandıktan sonra `python3 -B tools/sabotaj/denetle.py --yaz`
ile sekiz dolaylı aday eklendi. Bu sekiz kayıt da 557 çözülemeyen
adayın içinde. Geniş takım kaydı olmadığı için yerleşim, yaş ve
kaynak farkı doğrulanmadı. `make -j1 uretilenler_yenile` yalnız
kapı yüzey haritasını yeniledi. Tur için 170 geçişli tüketici
yazıyor. Bu sayı çalıştırılan deney sayısı değildir.


05.34 · Yaklaşık 20 dakika. Listelenen 15 farklı hedefin son
çıkış kodu 0. test_secili ilk bölümlerde tam takımı seçtiği için
çalıştırılmadı. Sonrasında paralel ekin kısa listesi uygulandı.
Harita denetimi, üretilen dosyalar ve belge bağları tekrarlandı.
Kaynak değişiklikleri görev kapsamıyla sınırlı. Yeni C291 kusuru yok.
