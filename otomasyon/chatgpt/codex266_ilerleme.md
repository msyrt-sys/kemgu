# Dalga 266 · Kitaplık tutarlılığı

30 Aralık 2026, TSİ. Başlangıç 22.31. Dal codex/dalga266, taban
h0/k120 (520de9d51), görev 3d572e5ac. Hazır derleyici ve yerel
kdl_runtime.o kullanıldı. Koşumlar sinirli.sh içinde, make en çok
-j2, tek QEMU. Tam, geniş ve dayanıklılık takımları çalıştırılmadı.

## 1 · 22.38

13 kaydı ayırdım, iki dizi hatasını tabanda ürettim. Üç ayrı SIGABRT
ve C260-002/003 çıktılarını ölçtüm. Onarım241 ve Hız185 metin geçti.
`make -j2 test_secili TABAN=h0/k120` geçti. Belge 9/9, x86 QEMU
BELGE15 8 kaynak ve 178 komut. 52 başvuru programının taban özetini aldım.

## 2 · 22.39

C260-001 ve C266-001/002 düzeldi. Ağ ve JSON sınırlarını belgeledim.
`python3 -B tests/tutar266/aritmetik.py` 127 satır, üç beklenen
taşma paniği dahil. Sıfır korumalarını kaldırma, erken mutlak değer,
hatada devam, kesirde çapraz eşitlik ve JSON iletisi bozmaları kırmızı.
Bundan sonraki bölümlerde `python3 -B tools/kapi/kapi_secici.py --taban h0/k120`
ile önce seçime baktım. 2. bölümde yalnız test_tumu seçildi. Paralel koşum
kuralı gereği bu seçimde test_secili çalıştırılmadı.

## 3 · 22.39

20 işlev grubu, 6 dizi ve 154 Python karşılığı. Boş dizi, uçlar,
eşit sıklık, yinelenen hedef ve 33 öğe geçti. sirali_konum içinde
küçük yerine küçük eşit seçilince farklı çıkan tüm satırlar doğrulandı.
Seçim yalnız test_tumu.

## 4 · 22.40

20 günlük program, 60 girdi, 20 derlenebilir bozma kırmızı. İlk
bozma betiği çok adlı içe aktarmayı saymadığı için durdu, sayaç
düzeltildikten sonra tümü yeniden koştu. Yeni yardımcılar örneklerin
ortak modülünde. Başvuru260 her yeni genel stdlib adını kapsam dışı
elle yazılan sözleşmede ve ad envanterinde arıyor. Seçim yalnız test_tumu.
Ek havuz ön ölçümünde aynı girdi kümesini kullanan ortanca, ortalama
ve tepe değer birbirinin yerine geçince 6/6 sessiz kaldı.

## 5 · 22.41

`python3 -B tests/tutar266/uyum.py` ile git tabanındaki 52 eski
program ve beklenen tam çıktılar yeni kitaplıkta geçti. Kaynak, çıkış,
stdout ve stderr özeti iki tarafta da
483874cadd27e9114e3af03bd83c6d78dc5d785ab036bdaa0d41002cf552628c.
Ek bir bayt kırmızı. Gerçek162 40 program ve 534 koşum, Atölye234
10 proje, Kılavuz252 10 ders ve 12 uygulama, Orta145 sekiz orta ve
üç okur programı geçti. Seçim yalnız test_tumu.

## 6 · 22.42

`make -j2 -f Makefile -f tests/drivers/Makefile.drivers calistir_tutar266`
60 sn sınırıyla 8,29 sn, 27 bozma. Sıfır kontrolünü kaynakta kaldırınca
make 2, beklenen SIGABRT ve “sifira bolme” geldi. Kaynak geri alındı.
Birleşik koşumda Başvuru260 boz.py dosyası gölgeleme yaptı. İçe aktarma
yolu geri yüklenince kapı geçti. Seçim yalnız test_tumu.

## Ek havuz · ikinci tur · 22.43

Harita commit sonrasında KAPI178 ile doğrulandı (10 test, 4 bozma).
İlk ölçümün ayıramadığı üç programa 1,1,3,8,37 verildi. Ortanca 3,
ortalama 10, en sık 1. Karşılıklı altı değişim artık 6/6 kırmızı.
TUTAR266 63 girdi, 33 bozma, 10,67 sn. Seçim yalnız test_tumu.

## Ek havuz · üçüncü tur · 22.43

İkinci tur verilerinde üç iç değişiklik de sessizdi. İçe aktarılan
modül yolunun sayımını düzelttikten sonra önce sessizliği doğruladım.
Çift boyda alt ortayı alma (4 yerine 2), toplamı erkenden daraltma
(999999999 yerine −431655766), dar aralıkta en küçüğü alma (6 yerine 5)
artık 3/3 kırmızı. 15, 16 ve 17 öğeli diziler de geçti. TUTAR266
78 girdi, 36 bozma, 12,40 sn. Seçim yalnız test_tumu.

## Ortak yardımcılar · 22.44

99 girdi ve 42 bozma, 13,28 sn. Basamak sayısı, saat ve dakika
üst sınırları, iki rakam koşulu, gün sonu ve tam64 çarpım için
altı ek bozma yakalandı. 65536 × 65536 tam32 içinde sıfıra sarıldığında
iki farklı kesir eşit görünüyordu.

## Kapsam · 22.46

Yüzey haritasının ilk okumasında alt makefile'daki kapı kökten
görülmedi ve 22 kaynak ölçümsüz çıktı. Köprünün kart yoluna gerçek
dosyalarda tip denetimi ekledim. Eksik kaynak listesi kırmızı.
İkinci okumada ölçümsüz kaynak kalmadı. Harita satırları commit
sonrasında denetlendi. Yeni genel adı bellekte ekleyince oluşan
sözleşme hatası C266-003 kaydında. Belge envanteri yalnız kök ve
belgeler altındaki yeni Markdown dosyalarını sayıyor, bu dalgada
yeni yol yok. Sabotaj158 ön denetimi beklenen bayat envanteri buldu.

## Kapanış · 22.46.31–22.48.24

`/home/msyrt/sinirli.sh make -j2 -k --output-sync=target -f Makefile -f tests/drivers/Makefile.drivers`
ardından aşağıdaki 15 hedef, çıkış 0. Yerel kayıt `build/d266/son.log`.
Atlanan kapı işareti yok.

| Hedef | Ölçüm |
|---|---|
| calistir_tutar266 | 11,98 sn / 60 sn, 281 satır, 20 program, 99 girdi, 42 bozma |
| calistir_basvuru260 | 12,89 sn, 3332 bağ, 37 IR, 52 program, 410 işlev, 16 bozma |
| calistir_kit246 | 12,83 sn, 35 köken, 90 ölçüm, 3 × 100128 tur, 20 bozma |
| calistir_kit237 | 19,68 sn, 37 neden, 90 ölçüm, 45 bozma |
| calistir_altin_cikti | 4632 satır, 0 fark |
| calistir_kilavuz252 | 10 ders, 12 uygulama, 32 girdi, 60 komut satırı reddi |
| calistir_sabotaj158 | 23 test, 1180 kayıt, 451 çözülemedi, 0 hata |
| calistir_kapi_kayit | 1357 canlı satır, 1070 farklı kapı, 94 gerekçeli istisna |
| calistir_kapi178 | 10 test, 4 bozma |
| calistir_kapi_kapsam | 631 çağrı kalıbı, 631 giriş |
| calistir_uretilenler | 65 güncel, 0 yenileme |
| calistir_belge_baglari | 163 belge, 58 tarihsel/dış ad, 40 kısa ad |
| calistir_tarif_tasinabilir | 233 dosya |
| lint | Git boşluk ve sürücü envanteri denetimleri geçti |
| calistir_chatgpt_kopru | 22 yeni kaynak, kart ve 323 test geçti |

Ek yerel deneyde −2³¹, −2147483647, −50001, −2, −1, 0, 1, 2,
3, 50000, 50001, 2147483647 değerlerinin ikilileri için Python
math.gcd ve math.lcm ile karşılaştırdım. Sığan dizi sonuçları,
sonuna sıfır eklenmiş dizi EKOK'ları ve negatif olmayan, sığan
ikili EKOK'lar toplam 419 çıktı. clang -O0 ve -O2 ayrı ayrı 419/419.

Sayfa260 ile değişen dört HTML, uretilenler_yenile ile yüzey haritası,
`python3 -B tools/sabotaj/denetle.py --yaz` ile sekiz dolaylı aday,
`python3 -B tools/altin/cikti.py --derleyici build/codegen --isci 2 --yenile`
ile 14 kaynak özeti yenilendi. Dört sözcük ve iki AST çıktısı değişti.
Genel arayüzler, tanılar ve çıkış kodları aynı. Sekiz dolaylı aday
451 çözülemeyen kayıt içinde. Geniş koşum kaydı olmadığı için yerleşim,
yaş ve kaynak farkı doğrulanmadı. Yaklaşık 18 dakika. Birleştirme,
rebase, push ve PR yok.

[Bölüm özeti](../../docs/drivers/codex266_bulgular.md)
