# Dalga 56 · Konuk üreteci kendisini derleyebilir mi?

**Henüz hayır.** Kendi kullanıcı aracının tam IR'ı yaklaşık yedi buçuk
girdi tamponu tutuyor. Ayrıca araç farklı bir giriş noktası ve henüz
çevrilemeyen komutlar kullanıyor. Bu ölçüm 15. bölümdeki sürüme aittir.

[Örnekler ve F5](../../belgeler/KEMGU_OS_Kullanici_Kilavuzu.md) ·
[Kabul tablosu](dalga56_kapsam.md) · [Süre ve boyut](dalga56_olcum.md)

## Hangi programlar çalışıyor?

`kemgu.elf --llvm` kaynak kodunu okur. [ir.elf](../../test/kullanici/parcalar/ir_elf.kem)
bu ön ucun ürettiği satır düzenini ayrıştırır. `target triple`
`x86_64-unknown-none-elf` veya `aarch64-unknown-none-elf` olmalı
ve konuk çalışma paketiyle uyuşmalı. x86-64 işlevleri `noredzone`
taşır. Çıktıda tek RX yük bölümü vardır. x86-64'te yerel dosya,
ARM64 Model B deneyinde QMP ile alınıp ikinci virt konuğuna
yüklenen kullanıcı ELF'i çalışır.

| Alan | Destek ve sınır |
|---|---|
| İşlevler | `main`, yardımcı işlevlerde gizli bölge ve en çok sekiz açık parametre. Özyineleme, ileri çağrı ve imza kontrolü. 128 simge ve 2.048 yerel çağrı kaydı. |
| Hedefler | x86-64 yerel yığın düzeni, dış çağrılarda çalışma paketi ABI'si. AAPCS64'te X0–X7, artan argümanlar yığında, büyük sonuç adresi X8'de. |
| Sayılar | 32 ve 64 bit toplama, çıkarma, çarpma, işaretli bölüm ve kalan, kaydırmalar ve karşılaştırmalar. Dar etiketlerde eşitlik, `sext`, `zext`, `trunc`. |
| Denetim akışı | `entry`, `bb0`…`bb1023`, koşullu ve koşulsuz atlama, blok başında eşzamanlı `phi`, `ret`. İşlev başına 4.096 SSA değeri, 2.048 dal kaydı. |
| Yerleşim | Yerel `alloca`, `load`, `store`, alan için `getelementptr`, `extractvalue`, sıfır başlangıç. Adlı yapılar ve seçimlik/sonuç gibi adsız yapılar. 32 tür kaydı, yapıda 32 alan ve 4.096 bayt. Yerel alan en çok 64 KiB. |
| Metin | En çok 256 numaralı sabit, sabit başına sonlandırıcı dahil 4.096 bayt. UTF-8 baytları, uzunluk, eşitlik, birleştirme, kesme, sayı ve metin çıktısı. |
| Diziler | Bölgeye ait KdlDizi, ekleme, okuma, yazma, boyut. Negatif indis veya üst sınır ihlalinde okuma ve yazma 134 ile sonlanır. Sıfır bölen ve geçersiz kaydırma için de 134. |
| Bölge | Küresel bölge, yeni bölge, bloktan ardışık tahsis ve bölge bitiminde blokları geri verme. İki x86-64 aracında 4.096 tur ve 192 MiB toplam tahsiste ilk ve son tepe 131.232 bayt. |

Kabul tablosunda 384 girdinin 192'si ELF üretti. Çalışma kâhini 48
olumlu programın konuk IR'ını, stdout baytlarını ve çıkışını denetler.
28 panik vakasında konuk tanısı ve 134, konak SIGABRT ve tanısıyla
eşleşir. Bu ölçümler genel LLVM doğrulaması sağlamaz. Araç güvenilen
derleyici çıktısı içindir. Örneğin SSA hâkimiyeti ve tüm `phi`
öncülleri denetlenmez. IR giriş sınırı 65.536, ELF sınırı 266.240 bayt.

## Öz barındırma için eksikler

`python3 -B tools/codex/dalga56_oz.py` iki aracı aynı seçeneklerle
çalıştırır. Tek başına 40.808 baytlık `ir_elf.kem` yardımcılar olmadan
`sis_bayt_al` çağrısında T002 verir (23. satır, 15. sütun).
Tam birim [normal kurulum](../../tests/qemu/surec_elf.py) ile aynı
ortak kaynakları, her iki arka ucun parçalarını, x86 girişini ve
çalışma paketi simge tablosunu içerir. Sayım `--llvm --mimari x86_64-none`
çıktısı üzerinde, bildirimleri işlev saymadan yapıldı.

| Ölçüm | C | Self-host |
|---|---:|---:|
| Tam kaynak, bayt | 119878 | 119879 |
| IR, bayt | 480721 | 492413 |
| İşlev tanımı | 262 | 262 |
| `main` tanımı | 0 | 0 |
| Küresel veri tanımı | 6 | 6 |
| `inttoptr` / `ptrtoint` komutları | 134 / 93 | 134 / 93 |
| `and` / `or` / `xor` | 27 / 191 / 106 | 27 / 14 / 1 |
| Satıriçi asm çağrısı | 6 | 6 |
| `insertvalue` | 2 | 2 |

İlk iki sınır girdi boyu ve simge kapasitesi. Birim `_start` ve
`kullanici_main` ile kurulur. Bu giriş düzeni, genel işaretçi
dönüşümleri, bit işlemleri, küresel veri ve değer içine alan ekleme
ayrı engellerdir. Dizi eleman boyu için tanınan sabit `ptrtoint`
kalıbı genel dönüşümü karşılamaz. Çalışma paketi ve asm bağları
da hâlâ konakta clang ve ld.lld ile hazırlanır.

## Konukta gerçek derleme denemesi

Ek 3, yazmaç iyileştirmesinden sonraki sürüm. Tekrar için
`make -f tests/drivers/Makefile.drivers dalga56-oz` çalıştırın.
İki konukta da QEMU kapanınca FAT üzerindeki bağımlılık ve çıktılar okundu.

1. Tek başına 42.177 baytlık parça ilk olarak `T002 24 15` verir.
   Konuk tanılarının tamamı konak self-host ile aynıdır.
2. Birleşik kaynak, C paketi ile 121.307, self-host paketi ile 121.308
   bayttır. `drivers/ag/bayt.kem` eksikken ilk ret `T040 1092 1`.
   Modül `/ev/veri/drivers/ag/bayt.kem` konumuna kopyalandığında
   her iki konukta ön uç `PANIK: dizi buyutulemedi (tahsis basarisiz)`
   yazdı. Ölçüm aracı derleme aşamasından 3 ile döndü. ELF oluşmadı.
3. Konak C ve self-host kendi paketleri için sırasıyla 488.596 ve
   501.573 bayt IR ve 264 işlev üretti. İki paketi de self-host ile
   çevirdiğimizde 501.572 ve 501.573 baytlık IR'lar çıktı. Bu girdiler
   konukta `ir_elf: IR 65536 bayti asiyor` tanısı ve 1 ile reddedildi.
4. Parçadan değişiklik yapılmadan okunan `ir_hizala` işlevi, yalnız
   `ir_hizala(39, 6)` çağıran main ile konukta 7.161 bayt IR üretti.
   Program iki konukta ve clang ile 42 döndürdü. IR satır sonlarıyla
   tam 65.536 bayta doldurulduğunda da aynı ELF elde edildi.

Bu deneme kullanıcı programının bir işlevini doğruluyor. Kendi
üreticisini baştan sona üretebilen bir konuk henüz yok.
