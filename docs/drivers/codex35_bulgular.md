# Dalga 35 bulguları

## x86 FAT32 heap tabanı

Dalga 34 sonundaki çekirdek, aynı QMP ölçüm kâhiniyle ve 256 MiB konukla:

| Derleyici | On tur sonrası | Kırk tur sonrası | Bayt/tur |
| --- | ---: | ---: | ---: |
| C | 5.361.872 | 16.445.568 | 369.456,5 |
| Öz derleyici | 5.755.568 | 16.773.680 | 367.270,4 |

Canlı heap, QMP ile sabitlenen `kem_bump` aralığından serbest liste
boyutu çıkarılarak hesaplanır. Kullanıcı ELF’i 10. ve 40. turdan sonra
boşluk tuşunu bekler. Örneklerde `kxs_pid_son` aynı kalır. Kayıt
`build/dalga35-omur-taban.log`.

FAT32 geçici bölgesine alınan çağrılar yanında, `/ram` düğümü veya
süreç başlatma durumu gibi kalıcı yönetilen değerleri oluşturan
çağrılar kabuk bölgesinde çalışır. Bu yollar 1.000 FAT32 turu
ölçümünün kapsamı dışındadır.

## x86 ağ ve boru heap sınırı

| İş yükü | C başlangıç → son | Öz derleyici başlangıç → son | Sınır |
| --- | ---: | ---: | ---: |
| TCP gönder/al | 1.689.168 → 1.689.168 | 2.082.864 → 2.082.864 | 1.024 bayt/tur |
| Boru yaz/oku | 1.722.208 → 1.722.208 | 2.115.904 → 2.115.904 | 1.024 bayt/tur |

VARSAYIM — Sıfır ölçülen artış için 1 KiB/tur kapı payı seçildi. TCP
60 tur ile sınırlı tutuldu. Konuk, bağlantı dönüşümünde TIME_WAIT süresi
nedeniyle her TCP turu arasında 550 ms bekliyor. Boruda 1.000 tur kullanıldı.

## Yerel DNS kâhini

QEMU `guestfwd` TCP yönlendirmesi per-connection `cmd:nc` ile konaktaki
geçici porta açılır. Doğrudan `tcp:` karakter aygıtı QEMU açılırken
bağlandığı için ilk denemede Python dinleyicisinin okuma süresi konuk
sorgusundan önce doldu. Her konuk akışına ayrı bağlantı açan kipte
kâhin beş DNS isteğini saydı. Yarım gövdede `nc` üzerinden uzak EOF
konuğa hemen görünmeyebildiğinden, süre dolduğunda alınmış baytların
bulunması eksik yanıt olarak raporlanır.

## ARM ext2 regresyon imajı

ARM kabuğu ikinci bölümü açılışta `/ev` olarak bağladığı için eski
kâhinin ikinci bölümdeki hatalı süper blok isteği daha önceki
"bölüm zaten bağlı" denetimine takıldı. Aynı FAT32 içeriği boş bir
dördüncü GPT bölümüne konuldu. Bu bölümde ext2 imza reddi ve üçüncü
bölümdeki sembolik bağ okumaları iki derleyicide doğrulandı.

## ARM64 FAT32 heap ölçümü

QMP, aynı EL0 süreci 10. ve 40. turlarda seri giriş beklerken konuğu
durdurur. Ölçüm, `__heap_start` ile `kem_bump` arasından `kem_bos`
listesindeki serbest blokları çıkarır.

| Derleyici | Canlı heap, tur 10 → 40 | Bayt/tur | Geçici yönlendirme kapalı, bayt/tur |
| --- | ---: | ---: | ---: |
| C | 1.398.336 → 1.398.336 | 0 | 32.792 |
| Öz derleyici | 1.529.568 → 1.529.568 | 0 | 32.792 |
