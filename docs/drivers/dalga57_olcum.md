# Üreticinin kendi IR girdisiyle ölçümü

Spark, 18 Aralık 2026, 8. bölüm. Her satırda konuk ve konak aynı
`build/codegen --llvm` çıktısıyla başlar. Araç sütunu konuk ELF'ini ve
içindeki çalışma zamanı paketini üreten derleyicidir. Üçer denemenin
medyan süreleri aşağıdadır.

| Konuk | Araç | IR bayt | İlk ret ms | Heap tepe bayt | clang -O0 ms | RSS medyan KiB |
|---|---|---:|---:|---:|---:|---:|
| x86-64 TCG | C | 596603 | 20 | 1197344 | 55,45 | 85984 |
| x86-64 TCG | self | 596602 | 20 | 1197344 | 56,76 | 85956 |
| AArch64 KVM | C | 523379 | 10,598 | 334384 | 82,75 | 86108 |
| AArch64 KVM | self | 523378 | 14,691 | 334384 | 94,08 | 85968 |

Konukta ilk ret `@kem_bump = internal global i64 0`. ELF₁ oluşmadı.
Tam öz derleme süre ve bellek değerleri bilinmiyor. Konakta mevcut
bildirim filtresinden sonra tüm birimin nesnesi üretildi (174856 veya
138728 bayt). Ölçüm clang sürecini ve zaman ölçer başlatmayı içerir,
filtre ve bağlama hariçtir. Bu sütunlardan hız oranı çıkarılamaz.

x86-64'te yalnız deney kopyasının ret dönüşünde `sis_tik` (10 ms)
ve heap sayacı okundu. Dosya okuma dahildir. Asıl kopyayla aynı ret
ofseti 21111. ARM64'te EL0 görevinin çalıştığı süre sanal sayaçtan,
frekans ve heap üst noktası QMP ile okundu. Girdi salt okunur bölümde
hazır. Ret ofseti 20520. Geri vermede azalmayan `kem_bump` ile heap
başlangıcı arasındaki en yüksek mesafe alınır. Kod, yığın ve ARM'daki
salt okunur girdi dahil değildir. Konak RSS, sürecin tüm yerleşik
belleğini kapsar.

Tekrar için `make -f tests/drivers/Makefile.drivers dalga56-oz` ve
`make -f tests/drivers/Makefile.drivers dalga57-arm-oz` çalıştırın.
IR boyları ve ret ofsetleri kaynak değiştikçe yeniden hesaplanır.

## Yazmaç değişikliğinden sonra

Aynı yöntemle 9. bölümde yeniden ölçüldü. İlk engel ve ofset iki
mimaride de değişmedi. ELF₁ oluşmadı.

| Konuk | Araç | IR bayt | İlk ret ms | Heap tepe bayt | clang -O0 ms | RSS medyan KiB |
|---|---|---:|---:|---:|---:|---:|
| x86-64 TCG | C | 605388 | 20 | 1206128 | 54,60 | 86056 |
| x86-64 TCG | self | 605387 | 20 | 1206128 | 69,02 | 85848 |
| AArch64 KVM | C | 532154 | 16,406 | 334384 | 81,37 | 86180 |
| AArch64 KVM | self | 532153 | 12,104 | 334384 | 97,71 | 86008 |

## Ek havuzdan sonra

Hata ayıklama desteğini içeren araçla tekrar ölçüldü. İlk ret aynı
küreselde, x86-64'te 21601, AArch64'te 20933 bayt ofsetinde.
Konak nesneleri sırasıyla 183104 ve 145504 bayt. ELF₁ üretilemedi.

| Konuk | Araç | IR bayt | İlk ret ms | Heap tepe bayt | clang -O0 ms | RSS medyan KiB |
|---|---|---:|---:|---:|---:|---:|
| x86-64 TCG | C | 624367 | 20 | 1225104 | 68,94 | 86184 |
| x86-64 TCG | self | 624366 | 20 | 1225104 | 69,49 | 85984 |
| AArch64 KVM | C | 550083 | 13,288 | 334384 | 97,27 | 86192 |
| AArch64 KVM | self | 550082 | 13,024 | 334384 | 99,69 | 86152 |
