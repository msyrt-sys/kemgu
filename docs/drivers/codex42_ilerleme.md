# Dalga 42 ilerlemesi

## 1 — Çoklu pencere ve odak

- x86_64 QEMU/OVMF üzerinde `baslat masaustu terminal 16` üst üste binen on altı pencere açtı. Tıklama en öndeki hedefi yükseltti. Alt basılıyken Tab, geçiş başındaki sırada iki pencere ilerledi ve seçim şeridi Alt bırakılınca kayboldu.
- `make -f tests/drivers/Makefile.drivers dalga42-odak` C ve öz derleyicide yeşil. Kapı 17 pencerenin reddini, odak öncesi ve sonrası girdinin doğru terminale ulaşmasını, piksel düzeyinde pencere sırasını ve PSF geçiş şeridini doğruladı. İki derleyicinin 640×360 masaüstü pikselleri eşleşti.
- Alt+Tab seçim indeksini sıfıra sabitleyen mutasyon iki derleyicide de derlendi. Kâhin ilk Alt+Tab'da seçili öğede renk farkı buldu. Günlükler `build/dalga42/odak-ilk.log` ve `build/dalga42/mut1.log` altında.
- ChatGPT köprüsünün 227 testi ve kart denetimi geçti. Sürücü lint hedefi kılavuz, yardım ve konuk kılavuz diziniyle yeşil. [QEMU örneği](dalga42_ekranlar/01_odak.png)
- VARSAYIM: Terminal sayısı isteğe bağlı üçüncü argümandır. Varsayılan iki oturum için Dalga 41 kayıt biçimi kullanılır. Geçiş şeridi Alt basılıyken ekranın üstünde görünür.
