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
