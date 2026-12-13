# Dalga 43 ilerlemesi

## 1 — Kare profili

- Spark üzerinde x86_64 QEMU/TCG, 1280×800 çözünürlük, sekiz terminal ve 12 sürükleme karesi kullanıldı. TSC örnekleri girdi çözme, pencere düzeni, arka tampon çizimi ve GOP sunumunu ölçüyor. Girdi bekleme süresi örneğe dahil değil. QMP, grafiğin sahibi olan süreçteki son tamamlanmış karenin tablosunu fiziksel bellekten okuyor. [QEMU örneği](dalga43_ekranlar/01_profil.png)
- Profil, kâhinin ürettiği ölçüm ELF'inde etkin. Normal ELF'te profil sembolleri ve `rdtsc` yok. Profil öncesi ve profil kapalı ELF'lerin `.text` bölümleri her iki derleyicide de bayt düzeyinde aynı.
- `make -f tests/drivers/Makefile.drivers dalga43-profil` bağımsız piksel kâhinini ve açık profilde dört aşamanın da pozitif olmasını denetler. Sunum ölçümünü sıfıra sabitleyen mutasyon C ve öz derleyicide ilk karede yakalandı. Günlükler `build/dalga43/profil-*.log` altında.
- Üç koşumda kapalı/açık medyanları C için sırasıyla 72,6 ve 65,3 ms, öz derleyici için 189,9 ve 193,6 ms. Bunlar QMP ekran dökümü dahil konak süreleri. Son karede iki derleyicinin 1280×776 çalışma alanları eşit. Tam ekran örneklerinde görev çubuğu saatinin son rakamı farklı.
- ChatGPT köprüsünün 228 testi, sürücü lint hedefi ve kapı-yüzey haritası geçti.
- `make bootstrap` bu revizyonda tanımlı değil. `make -j8 build/kemgu build/codegen build/kdl_runtime.o build/kdl_runtime_mmio.o` başarılı.

## 2 — Çizim yolu

- Satır bileştirici, pencere sırasına göre yalnız görünür aralıkları çiziyor. Aralıklar kırpılarak dolduruluyor. PSF satır baytları masaüstü açılırken önbelleğe alınıyor. GOP BGRX satır aktarımı bir sözcükte iki pikseli kopyalıyor ve tek piksel kaldığında 32 bit yazıyor. RGBX renk dönüşümü korunuyor. [QEMU örneği](dalga43_ekranlar/02_cizim.png)
- Spark üzerinde aynı 12 karelik iş yükünün üçer koşumu yapıldı. Tabloda koşum medyanlarının medyanı ve her gruptaki en uzun tek kare var. Kâhin iki derleyicide de her karede 45.440 piksel sunulduğunu doğruladı.

| Derleyici | Önce medyan | Önce en uzun | Sonra medyan | Sonra en uzun |
| --- | ---: | ---: | ---: | ---: |
| C | 66,6 ms | 87,2 ms | 24,7 ms | 25,7 ms |
| Öz | 218,1 ms | 375,1 ms | 25,0 ms | 59,6 ms |

- C medyanı %62,9 düştü. Ham çıktılar `build/dalga43/cizim-taban*.log` ve `build/dalga43/cizim-son-*.log` altında.
- Pencere işlemleri, erişilebilirlik, PNG/JPEG ve bozuk duvar kâğıdı, PNG ekran görüntüsü, lint ve kapı-yüzey denetimleri geçti. Tek kalan dolgu pikselini atlayan mutasyon iki derleyicide ELF üretti. Sağ kenar büyütmesinde kâhin `(510, 128)` pikselinde `72839a` yerine `101e30` okudu. Günlükler `build/dalga43/cizim-kapilar.log` ve `build/dalga43/cizim-mut.log` altında.

## 3 — Derleyici farkı

- Her derleyici ve kaynak durumu için üç koşumdan 36 kare örneği alındı. Tabloda değerler milyon TSC birimi cinsinden medyan / en uzun. Çizim medyanındaki öz/C oranı 3,52'den 2,32'ye düştü. [QEMU örneği](dalga43_ekranlar/03_asamalar.png)

| Aşama | C önce | Öz önce | C sonra | Öz sonra |
| --- | ---: | ---: | ---: | ---: |
| Girdi | 0,0023 / 0,0026 | 0,0018 / 0,0030 | 0,0036 / 0,0041 | 0,0025 / 0,0032 |
| Düzen | 0,095 / 0,435 | 0,127 / 0,698 | 0,179 / 0,369 | 0,245 / 0,793 |
| Çizim | 50,71 / 61,57 | 178,58 / 213,18 | 9,62 / 13,58 | 22,27 / 23,47 |
| Sunum | 0,95 / 5,86 | 0,99 / 5,10 | 0,52 / 1,12 | 0,55 / 1,49 |

- Piksel yazma ve kırpma sınırı güncelleme işlevlerinden gereksiz geçici bölge çağrıları kaldırıldı. Öz derleyicinin kalan bölge çağrıları için en küçük örnek ve iki IR kesiti [C43-001 kaydında](codex43_bulgular.md#c43-001--öz-derleyici-piksel-yazarken-geçici-bölge-açıyor).
- QMP tablosu ve bağımsız piksel kâhini iki derleyicide üçer kez geçti. Piksel yazma işlevine bölge çağrısını döndüren mutasyon öz ELF'te yakalandı. Glif bitini tersleyen mutasyon iki derleyicide ilk masaüstü karesinde `(72, 68)` pikselinde yakalandı. Ham günlükler `build/dalga43/asamalar-*.log` altında.
