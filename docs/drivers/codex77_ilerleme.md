# Dalga 77 ilerleme günlüğü

Dalga 76 tabanı `e687edbd`, görev `8df1db0f`. Kök Makefile daima
tam takımı seçtiği için include hazırlığı ayrı commit (`336d88c4`).
Seçimden önce `python3 -B tools/kapi/kapi_secici.py --taban …`
ile hedeflere bakıldı. Her bölümde `make test_secili TABAN=…`
kullanıldı.

## A — Örnek denetleyicisi

Sekiz birim testi ve ilk iki program iki derleyicide geçti.
`--check` için T001 örneğinde C rc=1, self rc=0 ve `T001 2 5`.
Parça sınırındaki çarpanı 10'dan 11'e çıkarınca (grep 1)
tam %10 kabul testi kırmızı oldu. Geri alınca geçti.

İlk seçimde yüzey haritası bayattı. `yuzey_haritasi.py --yaz`
ile yeni selfhost tüketicisini kaydettim. Taban `336d88c4` ile
altı hedefin tekrarı rc=0 (9 dk 55 sn). Köprüde kart ve 316 test,
BELGE15'te iki kez 6 program ve 177 komut. Kapı kaydı 298.

## B — Dil kitabı ve tanı dizini

Sekiz ders, 16 çalışan ve 9 reddedilen program. Kurulum örneği ayrıca
koşuyor. C kaynaklarından 215 ayrı tanı kodu çıkarıldı. M001 iletisini
bozunca (grep 1) `calistir_uretilenler` bayat çıktı verdi. UTF-8
örneğinde uzunluğa 77 ekleyince (grep 1) iki derleyicide de 2 yerine
79 geldi. İki değişiklik de geri alındı (grep 0).

`2ef114df` tabanında altı hedef rc=0 (6 dk 56 sn). Üretilen 60
dosya güncel. `calistir_kapi_kayit` geçti. Örneklerde beklenen sayılar
Python ile ayrıca kontrol edildi (dar toplam için `ctypes.c_int8`).

## C — Kurulum ve kabuk yardım listesi

İlk bağımsız ARM çağrısında imaj henüz yoktu. `calistir_kem_os_arm`
geçince deneme tekrarlandı. Make önkoşulu bu sıralamayı zorlar.
ARM64 ve x86 USB kabukları `echo merhaba` yanıtını verdi.
Kılavuzdaki iki etkileşimli komut da `build/` imajlarıyla denendi.
QEMU'nun yalıtılmış TFTP kökünden PXE ile masaüstü açıldı.

Linux CI satırında ovmf yerine bozuk77 (grep 1) iki fark verdi.
Yardım üreticisinde komut kümesine yeni77, ayrı denemede belgeye
yok77 ekleyen ikişer satırlık değişiklikler (grep 2 ve 2) sırayla
“Yardım metni eksik” ve “Var olmayan komut” ile reddedildi.
Geri alma sonrası grep 0. Mevcut BELGE15 genişletildi.
`calistir_kapi_kayit` 300 kapı, bellek tablosu 183 kapı.
Yeni tüketici için yüzey ve sürücü tabloları yenilendi.

`f5373ace` tabanında 11 hedef rc=0 (9 dk 40 sn). ARM64 istemi,
x86 USB ve PXE hazır satırları, 1024×768 masaüstü görüldü.
BELGE15 iki derleyicide 177 komut ve 115 konu doğruladı. Köprü
kart ve 316 testle geçti. Bütçe testinde bir atlama, küçük RAM
konuklarında üst bellek atlama iletileri var. Yeni kapılar atlanmadı.
`calistir_tarif_tasinabilir` ve `yuzey_haritasi.py` de geçti.

## D — Sürüm ve teslim

Sürüm notları taslağı, H2 uyumluluk sözü ve C77-001 kaydedildi.
Yerel bağlantı denetiminde hedef belgesinin yolunu bozmak (grep 1)
ve kapsam denetiminde listeye sahte bir src yolu eklemek (grep 1)
ayrı ayrı kırmızı verdi. İki denetim de geri alınca geçti.

`06a7e928` tabanında iki hedef rc=0 (8 dk 35 sn). Kaçış
kolları 9/9 ve iki BELGE15 koşumu geçti. Kitap, kurulum ve
sürüm taslağında 30 yerel bağlantı doğrulandı.

## Son tam takım

`a324c704`, `origin/main` (`2e36cbe2`) birleştirildikten sonra
`make -j10 --output-sync=target test_tumu_olcum` yalnız bir kez,
rc=0. Kuyruk 17.16.25–18.19.34 (63 dk 9 sn). Bitiş 19.14.42.
Yerel rapor 55 dk 7 sn, 282 ölçülen hedef. Başta ve sonda sıfır
geçici dizin. Eski hedeflerde 19 bütçe uyarısı, eşikler değişmedi.

| Yeni kapı | Tarif toplamı (sn) |
|---|---:|
| calistir_kitap | 6,11 |
| calistir_kurulum | 0,06 |
| calistir_kurulum_qemu | 42,44 |
| Toplam | 48,62 |

Yeni kapılarda atlama yok. ARM64 istemi, USB kabuğu ve PXE masaüstü
günlükte görüldü. Eski kapılarda üst bellek deneyi beş küçük konukta
atlandı. Geniş kod üretiminde sekiz MMIO örneği, yapısal IR'da altı,
sürücü paritesinde bir örnek ve iki bootstrap aşamasında dörder
yabancı mimari örneği atlandı. Bütçe birimlerinde bir atlama var.
Açılış kapısının ilk konak medyanları 672,0 ve 704,4 ms. Kapının kendi
tekrarında çekişme 10'dan 3'e indi, medyanlar 505,5 ve 505,0 ms.
650 ms sınırı korundu.

## Birleşme sonrası ve ek havuz

Tam takımı beklerken ana dal `cc6233b2` oldu. İkinci birleştirme
`fbac78b7` ile geldi. İki birleşmede çakışan haritalar kaynaklardan
yeniden üretildi. Derleyiciler yeniden derlendi, yeni T046 dizine
girdi. Ek havuz ve ikinci birleşme seçici kapılarla sınandı.
Onay takımı entegrasyon betiğine ait.

Sekiz derse ikişer çözüm eklendi. Kapanış döngüsünde her turda
77 eklemek (grep 1) iki derleyicide 24 yerine 563 verdi. Geri
alındığında kurulumla birlikte 33 koşum, 9 ret, sıfır parça geçti.
Kök README kapsam dışı. Bağlantı ve komut değişiklikleri ayrı
`KEMGU-README.patch` olarak hazırlandı, `git apply --check` geçti.

`make test_secili TABAN=fbac78b7` ile altı hedef rc=0 (6 dk 14 sn).
BELGE15 iki kez 177 komut doğruladı. `make calistir_kurulum_qemu`
tek başına 2 dk 39 sn, rc=0. ARM64 ve x86 kabukları, imzalı PXE
ve masaüstü geçti. Üretilen dizin 216 tanı içeriyor. Son kapsamda
31 dalga yolu var. `git diff --name-only origin/main` 70 yol
(#513 dahil). Kapsam dışı yol yok. DOKUNMA denetimi dalga 77
değişikliklerine uygulandı. Toplam süre yaklaşık 2 sa 50 dk.
