# Dalga 141 · masaüstü

Başlangıç 29.12.2026 01.50 TSİ, taban `59fc1a84`. Yerel Spark, TCG, tek QEMU, derleme öncesi en az 10 GiB kullanılabilir bellek. Paralel koşum eki uyarınca tam takım ve geniş takım çalıştırılmadı.

## A1 · 01.58

`tests/qemu/tus141.py --ham arm ps2 usb` gerçek masaüstünü F8 bırakışından sonra üç tam kare çizdirir. Arka arkaya A ve geri silme gönderir. Ana döngü sıra, yön ve tuş kodunu, uygulama her işlemden sonra imleci sayar. Aygıt sayıları QMP ile konuk belleğinden okunur. Tek QMP dizisi ile ayrı çağrılar farklı sayıda SYN üretir. Ham deney 103 gibi geçiş başına bir çağrı yapar.

| Yol | 20 bas/bırak | 200 | 2000 |
|---|---|---|---|
| ARM64 virtio-mmio | 16/15 | 129/137 | 976/1097 |
| x86_64 PS/2 | 20/20 | 198/199 | 996/1139 |
| x86_64 USB HID | 9/9 | 55 sn içinde boşalmadı | tekrar ölçülecek |

PS/2 son turda kesme halkasında 1720 bayt düştü. ARM64 ilk turda 62 tanıtıcı (31 geçiş ve 31 SYN) eklendi, hepsi tüketildi. Taşma tüketiciden önce. x86 VirtIO PCI aygıt 18 için QMP başlatma durumu boştu. Kâhin PS/2 yedeğini PCI başarısı olarak kabul etmiyor.

## A2 · 02.07

ARM64 klavye tanıtıcılarını ön plan adımları arasında toplayıp 4096 geçişlik FIFO'da tutuyor. PS/2 klavye için 4095 baytlık ek halka var. ARM64 hatalı raporu ve SYN_DROPPED'ı izleyiciye taşır. Süre sınırı değiştirilmedi.

`make -j2 calistir_kem_os_arm` ve `python3 tests/qemu/tus141.py arm ps2 usb` TCG'de geçti. Üç yolda da basış, bırakış ve düzenleyici işlemi 20, 200, 2000 ve sıralama hatası 0. Aygıt yer açtıkça tek dizi gönderildi, tekrar yok. Beklemesiz ayrı ölçümde ARM64 ve PS/2 aynı sonucu verdi. USB'de 20 ve 200 turu tamamlanmadı, 2000 turunda yalnız 173 rapor ölçüldü. PCI klavye 18'in started alanı yanlış, durum listesi boş. Bu iki ham yolu yeşil saymıyorum.

`kapi_secici.py --taban 59fc1a84` tam takım seçtiği için paralel koşum eki gereği bölüm kapıları kullanıldı.
