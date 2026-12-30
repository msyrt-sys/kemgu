# Dalga 280 · İlk proje

31 Aralık, ARM64 Linux. Taban 0f6b91647 (h0/k121 e27680137 ve görev).
Başlangıç 02.38. Paralel ek gereği tam, geniş ve dayanıklılık takımı yok.
Elle koşumlar sinirli.sh altında, kapılar en çok -j2. Her bölümde
seçici önizlemesi için `python3 -B tools/kapi/kapi_secici.py --taban 0f6b91647`
kullanıldı. Tam takım seçilirse çalıştırma yerine bölüm kapısı koşulur.

## 1 · 02.40 · Arşiv

- `python3 -IB tests/proje280/kapi.py` 1,76 sn, 10 adım, rc 0.
  Paket244 üreticisiyle konak arşivi. Boş ev, geçici dizin, sistem
  PATH'i ve Landlock. Aynı süreç yolundan depo Makefile okuması reddedildi.
- Milisaniye ve ileti sırasıyla açma 43,68, sağlama 9,26, kurma 86,48
  (sessiz), sürüm 38,03 (1.0.0-aday1), kurulu şablonu kopyalama 19,64,
  derleme 173,12 (sessiz), çalışma 6,50 (27 ve 36), sınama yazma 6,84
  (sessiz), sınama 180,30 (İndirim geçti), genel imzayı çıkarma 6,03
  (sessiz, toplam imzası dosyada). Her başarılı adımda stderr boş.
- Bellekte tek eşleşmeli iki bozma, 2/2 kırmızı. Adedi üç yapınca
  derlenen sınama rc 1, özel işlevi çıkarınca Genel imza hatası.
  Seçici eşlenmemiş yeni dosya nedeniyle test_tumu seçti, çalıştırılmadı.

## 2 · 02.42 · Üç proje

- Aynı bölüm kapısı 3,62 sn, toplam 44 adım. Araç 3, kitaplık
  tüketicisi 19, iki modüllü sevkiyat 33 yazdı. Üç bağımsız sınama
  geçti. Üç belgenin içeriği ve modül sırası eşleşti.
- Derlenen kopyalarda çarpanı 8 yapmak 21, adedi 18 yapmak 26 verdi.
  Beklenen değerlerle ikisi de uyuşmadı. Yuvarlama payı 6 olunca
  17 üründe hâlâ 3 çıktı. Bu sessiz bozma ek havuzda yeniden sınanacak.
- Seçici henüz eşlenmemiş kapı ve envanter için test_tumu seçti.

## 3 · 02.43 · Yanlış kullanım

- 4,60 sn, retler 0,73 sn. Yedi hatalı araç girdisi, kaynak ve hedef
  için dört yanlış çağrı, dört kaynak tanısı. T040, T041, T002, T020
  için hem denetleme hem derleme çıkış 1. Son çalışan ikili korundu.
- Üç bozma üç kırmızı. Yedi basamağa izin verince 166667 yazdı.
  Mevcut kaynağı denetleyince ve tanımsız adı 0 yapınca OK döndü.
- C280-001 çift T040, C280-002 eksik yardım. Seçim yine test_tumu.

## 4 · 02.44 · Tek dosya değişikliği

- 4,96 sn. Ayrı proje kopyalarında GNU make izinden derleme sayısı,
  dosya baytları ve zamanından değişen ürünler, iki ikiliden gerçek sonuç
  alındı. Değişiklik yokken 0 çağrı (7,38 ms). Ana giriş 1 (160,52 ms,
  26), sınama girişi 1 (260,96 ms, yeni sınama iletisi), ortak modül 2
  (454,86 ms, belge de yenilendi, 34, eski beklenti çıkış 1).
- Altı ayrı tarif bozması 6/6 kırmızı, make her defasında çıkış 0.
  Programı zorla üretme, iki giriş bağımlılığını ve üç modül
  bağımlılığını tek tek silme. Seçici yine test_tumu.

## 5 · 02.46 · Çalışan kılavuz

- 5,82 sn. Kurulum dahil 48 komut, 6 üyeli paylaşım arşivi. Alıcı
  sıfırdan derledi, 33 yazdı, yalnız kendi girişini değiştirince 26.
  Belgelerde 164 dosya, 58 tarihsel/dış ad ve 40 kısa ad doğrulandı.
- Bellekte beş ayrı kılavuz bozması, 5/5 kırmızı. Komutu kaldırma
  (47), blok türünü değiştirme, belge yerine ikili koyma, 18 yerine
  19 (33), altı yerine beşe bölme (4). Seçici yine test_tumu.

## 6 · 02.47 · 60 saniyelik kapı

- `make -j1 -f tests/drivers/Makefile.drivers calistir_proje280` geçti,
  5,80 sn. Ayrı 280-proje.mk içinde, konak şemsiyesine bağlı.
  Kılavuzda tek çarpanı 8 yapınca aynı hedef rc 2, program rc 0 ve
  yanlış 21. Geri alma bayt bayt doğrulandı.

Harita, işaret ettiği dosyalar commit edildikten sonra denetlendi.
Proje 7,41 sn. 1426 canlı satır, 1084 kapı, 94 gerekçeli istisna.
Seçici 8 hedefe indi. Aralarında ilgisiz deneyleri de çağıran
calistir_surucu_konak var. Paralel ek gereği bu şemsiyeyi çalıştırmadım.

## Ek havuz · 02.48 · İlk iki tur

- Her projede üç ayrı, derlenebilir hesap bozması. İlk tur üç projede
  de 1/3, toplam 3/9. Üçü de aynı ölçüde geride.
- Aynı dokuz bozmada ikinci tur 6/9. Sıfır ürün, sıfır koli ve 18 ürün
  ile her proje birer ek hata buldu. Yeni 9/9 şartı hâlâ kırmızı.

## Üçüncü tur · 02.48

- Yedi ürün, üst sınırda 166667 koli, beşinci koliye geçen 25 ürün.
  Artık dokuz değişiklik de gerçek sınama ikilisinde çıkış 1. Her biri
  boş dizinde ayrı derlendi. Tüm olumlu örnekler geçti, kapı 8,02 sn.

## Ek denetim · 02.49

- 9 rakamını reddetmek ve programı yalnız son modüle bağımlı kılmak
  önceden sessizdi. Beş gerçek olumlu argüman ve ilk modülün değişimi
  eklendi. Aynı iki bozma artık 999999 ve koli değişiminde kırmızı.
  İki modül değişiminde yenilenen belgenin metni de karşılaştırıldı.
  Kapı 8,16 sn, beş artımlı durumda derleme sayıları 0, 1, 1, 2, 2.
