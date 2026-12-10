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
