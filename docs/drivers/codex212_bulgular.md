# Dalga 212 dizin ve küçük dosya ölçümü

Taban 58123255d. Yarım kalan Codex işi 30 Aralık 2026'da okunup tamamlandı.
Kapı `calistir_dizin212`, araçlar [olcum.py](../../tests/yazma209/olcum.py)
`--dizin212` ve [kapi.py](../../tests/dizin212/kapi.py).

## Milyon konuk komutu (TCG, tek vCPU)

| İş | ARM64 önce | ARM64 sonra | Linux ARM64 vfat | x86-64 önce | x86-64 sonra |
|---|---:|---:|---:|---:|---:|
| 16 ekleme | 79,3 | 20,2 | 3,23 | 132,9 | 31,4 |
| 32 rastgele yazma | 291,7 | 52,1 | 2,64 | 478,0 | 96,3 |
| 1 taşıma | 17,1 | 2,47 | 0,28 | 26,7 | 7,0 |
| 16 mkdir | 19,6 | 6,4 | 2,85 | 32,9 | 15,6 |
| 1000 oluşturma | 7343 | 1677 | 520,5 | 8928 | 2324 |
| 1000 silme | 2965 | 663 | 199,8 | 4053 | 987 |
| 1000 kayıtlı liste | 7,68 | 4,09 | 4,94 | 12,1 | 8,3 |
| açma | 9,35 | 2,11 | 2,24 | 17,6 | 5,0 |
| olmayan adı açma | 9,24 | 2,02 | 4,76 | 18,9 | 4,4 |

ARM toplamlarında aygıtı bekleyen vblk_flush döngüsü de var. Süresi konağa
bağlıdır, 1000 oluşturmada 550 milyon komut tuttu. Kapı bu döngüyü saymaz.
Linux sütunu Codex'in aynı gün aynı araçla aldığı ölçümdür.

## ARM64 KVM süresi (ms, disk imajı bellekte)

| İş | Önce en az / ortanca | Sonra en az / ortanca | Linux en az / ortanca |
|---|---:|---:|---:|
| 16 ekleme | 18,0 / 23,8 | 6,5 / 10,3 | 1,68 / 2,23 |
| 32 rastgele yazma | 74,1 / 77,7 | 16,8 / 31,9 | 1,47 / 2,26 |
| 1 taşıma | 2,69 / 3,70 | 0,95 / 1,07 | 0,14 / 0,17 |
| 16 mkdir | 8,2 / 13,0 | 3,5 / 7,0 | 2,2 / 3,2 |
| 1000 oluşturma | 3283 / 8624 | 744 / 972 | 171 / 173 |
| 1000 silme | 1385 / 2614 | 359 / 1105 | 85 / 86 |

Makine paylaşılıyordu, ortancalar gürültülü. 4 veya 5 tur, Linux'ta 3.

## Ne değişti

- Ad araması dizini ad dizgilerine çevirmez. [fat32_ara.kem](../../drivers/fs/fat32_ara.kem)
  ham kayıtları karşılaştırır, kararsız kaydı ortak ayrıştırıcıya verir.
  Yeni kısa ad tek geçişte, kullanılan numaraların bit haritasıyla seçilir.
- Plan eksik sektörlerin hepsini birlikte ister. Eskiden her eksik için
  bütün plan yeniden kuruluyordu.
- ARM önbelleği 256 sektör, bağ başına 139264 bayt. Yalnız tek sektör ve
  üstveri tutar. Tam kalıcılaşmış plandan sonra yazılan üstveri taşınır.
  Hata yolunda, başka yazımda, aygıt veya bağ değişince bütün etiketler düşer.
- ARM blok geometrisi yapılandırma nesline bağlı saklanır. KVM'de her MMIO
  okuması konuktan çıkıştır. 16 mkdir 2484 yerine 702 okuma yapar.
- PC blok önbelleği 64 yerine 256 sektör, aygıt başına 128 KiB veri. 1000
  dosyalık dizin 127 sektördür ve eski LRU'yu her aramada boşaltıyordu.
- Sektör ve dosya kopyaları sözcük sözcük. Aralık bir kez denetlenir, taşan
  istek eski bayt döngüsünde panikler.

Yazma sırası, aşamalar ve FLUSH sayısı değişmedi. Kapı ikisini eşitlikle
denetler ve taban imajında da aynı sayılar çıkar.

## mkdir'deki yüzde 15

Gerçek bir pahalanma bulunmadı. Dalga 209 öncesi (24a30ebbd^) ve sonrası
imajlar kuruldu. Yoklama döngüsü dışındaki iş 13,18-13,57 ve 13,17-13,33
milyon komut. KVM'de en az süre 8,302 ve 8,307 ms. Fark, konağın FLUSH
süresini bekleyen döngüden geliyor (4,7-6,7 milyon). 209, 16 mkdir'de MMIO
okumasını 2388'den 2484'e çıkarmıştı, bu etki ölçülemiyor.

## Kalanlar

- Yazan işlerde Linux önde. Oluşturma başına 15 yazma ve 9 FLUSH var,
  Linux'ta yaklaşık 6 ve 3. Bu sayılar kesinti tutarlılığı kararıdır.
- Rastgele yazma dosyanın tamamını yeniden yazar. Yerinde yazma ayrı karar.
- PC'de 1000 oluşturmada günlük CRC32'si 209, aygıt yapısı kopyaları 403
  milyon komut.
- Denenip geri alınan: kirli kayıt taramasını erken kesmek (40 yerine 45
  milyon komut, kirli kayıtlar LRU'nun sonunda).
