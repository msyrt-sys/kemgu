Ön planda açık masaüstünde x86_64 çekirdeği 500 eşzamanlı indirme ve kayıt işinde 12 blok biriktirdi.
Aynı makinede indirme, kayıt, terminal ve uyku ayrı çalışınca canlı çekirdek belleği sabit kaldı.
ARM64'te beş yük de sabitti.

## A · Taban

| Mimari ve yük | Canlı B 0 | 100 | 500 | Net B/iş | Bölge B 0 → 100 → 500 |
|---|---:|---:|---:|---:|---|
| ARM64 indirme | 3.514.512 | 3.514.512 | 3.514.512 | 0 | 695.456 → 695.456 → 695.456 |
| ARM64 kayıt | 3.514.512 | 3.514.512 | 3.514.512 | 0 | 695.456 → 695.456 → 695.456 |
| ARM64 terminal | 3.514.512 | 3.514.512 | 3.514.512 | 0 | 695.456 → 695.456 → 695.456 |
| ARM64 bekleme | 3.514.512 | 3.514.512 | 3.514.512 | 0 | 695.456 → 695.456 → 695.456 |
| ARM64 birlikte | 3.514.512 | 3.514.512 | 3.514.512 | 0 | 695.456 → 695.456 → 695.456 |
| x86_64 indirme | 3.480.512 | 3.480.512 | 3.480.512 | 0 | 136.696 → 136.696 → 136.696 |
| x86_64 kayıt | 3.480.512 | 3.480.512 | 3.480.512 | 0 | 136.696 → 136.696 → 136.696 |
| x86_64 terminal | 3.480.512 | 3.480.512 | 3.480.512 | 0 | 136.696 → 136.696 → 136.696 |
| x86_64 bekleme | 3.480.512 | 3.480.512 | 3.480.512 | 0 | 136.696 → 136.696 → 136.696 |
| x86_64 birlikte | 3.414.928 | 3.546.096 | 4.201.936 | 1.574,016 | 138.344 → 302.856 → 964.328 |

Konak, durdurduğu konuğun yığın başlıklarını ve serbest listesini okuyarak canlı toplamı buldu. Son sütun ARM64'te genel bölgenin, x86_64'te kabuk turunun dolu baytıdır. Her satır bir ısınma işiyle başlar. Net değer iki uç arasındaki farkın 500'e bölümüdür. Dokuz örneğin doğrusal regresyonu x86_64 birleşik yükünde 1.625,20 canlı B/iş, en büyük mutlak kalıntı 26.873,44 B. Kabuk turundaki net artış 1.651,968 B/iş. Çerçeve sayısı her seri boyunca sabit.

- x86_64 tanı çekirdeğinde Dalga 140'ın 65.536 baytlık eşiği ve çağrı sayaçları kullanıldı. NVMe üzerinde çocuk ELF'in yüklenmesiyle birlikte `bm_bellek_oku` 273.024 bayt kapasite ve 50.048 bayt başlık, `gc_bos` 134.144 bayt başlık istedi. NVMe'nin PRP listesi, emir, istek ve okuma dizileri toplam 64.000, `bayt_sifir` 48.000, sekiz bit ekleme 3.344 bayt istedi. İç tahsisler ve hizalama nedeniyle sayaçların toplamı bölgenin doluluğuyla aynı olmak zorunda değil.
- Dört ayrık yükte kabuk turuna ek istek kaydedilmedi. Ağda TCP üzerinden HTTP, kayıtta açma, yazma, eşitleme ve okuma çalışıyor. x86_64'te `ksv_vekil` dosya çağrılarında kısa bölge açıyor. ARM64'te `afd_vekil` hizmet bölgesini çağrı sonunda bırakıyor, `kem_surec_hw.kem` ELF okumalarını da ayrı bölgede yapıyor. ARM64'te genel bölgenin büyümediğini ölçtüm, bu mimaride tek tek çağrıların geçici tahsis miktarını saymadım.
- Terminal ve uyku sırasında çekirdekte kalıcı ek alan görülmedi. Pencere yönetimi kullanıcı ELF'inde. Dalga 140'ın fare, betik ve komut girişli turuyla bu deneyin iş başına değerleri doğrudan karşılaştırılamaz.
