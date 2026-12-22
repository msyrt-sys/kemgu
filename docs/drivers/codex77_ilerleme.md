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
