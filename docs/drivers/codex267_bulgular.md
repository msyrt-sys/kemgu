# Dalga 267 · H7 sürücü konak süresi
İki işçiyle duvar süresi 449,10 sn’den boş önbellekle 428,29 sn’ye, sıcak önbellekle 326,86 sn’ye indi (%27,22).
Tek işçiyle sıcak koşu 702,08 sn’den 530,02 sn’ye indi (%24,51).
Beş koşu da geçti. 77 hedef, 5.790 biçimleme girdisi ve günlüklerdeki 320 KIRMIZI işareti korundu.
Paylaşımlı makinenin iki işçi sınırı nedeniyle `-j4` için dört dakika hedefi ve `-j8` süresi ölçülemedi.

## 1 ve 5. Önce ve sonra

[Taban ölçümleri](codex267_once.tsv) ve [değişikliklerden sonraki ölçümler](codex267_sonra.tsv) her tarifin sürelerini saniye cinsinden gösterir. Aşağıdaki toplamlar dışarıdan ölçülen `calistir_surucu_konak` süreleridir.

| Koşu | make | Nesne deposu | Duvar | Kullanıcı | Sistem | İşlemci | Aynı işçi sayısına göre kısalma |
|---|---|---|---:|---:|---:|---:|---:|
| once1 | -j1 | taban | 702,08 | 456,88 | 81,22 | %76,6 | — |
| sonra1 | -j1 | sıcak | 530,02 | 354,31 | 76,61 | %81,3 | 172,06 sn |
| once2 | -j2 | taban | 449,10 | 469,27 | 83,55 | %123,1 | — |
| soguk2 | -j2 | boş | 428,29 | 457,03 | 85,99 | %126,8 | 20,81 sn (%4,63) |
| sonra2 | -j2 | sıcak | 326,86 | 358,67 | 78,11 | %133,6 | 122,24 sn |

31 Aralık 2026, Linux, aynı ağaç ve 16,17 işlemcileri. Taban `h0/k121` üzerine yalnız görev metni eklenmiş 88267896b. Sıra once1, once2, soguk2, sonra1, sonra2. Soğuk ve sıcak ayrımı yalnız `build/konak267` içindir. Soğuk koşu sonunda 240 kayıt vardı. Paylaşımlı makinede her yapılandırma bir kez ölçüldü. Yük dalgalanması bu farklara dahildir. %3 altındaki farklardan kazanç çıkarmadım.

GNU time her alt make tarif satırını kaydetti. İşlemci yüzdesi kullanıcı ve sistem süreleri toplamının duvar süresine oranıdır. Çok süreçli bir tarif %100’ü aşabilir. Ölçüm çözünürlüğünün altında kalan sürelerin oranı çizgidir. TSV satırları hedefin kendi komutlarını toplar. Paralel önkoşulların süreleri üst üste biner. Örneğin Lig 215’in son satırındaki sıfır, yalnız son bildirim komutuna aittir. İki eski hedef artık yalnız önkoşullarını çağırıyor. 19 yeni tarifle 77 − 2 + 19 = 94 tarif ölçüldü.

Depo kökünde örnek sıcak ölçüm için her seferinde yeni bir günlük kullanılır. Taban için aynı ölçüm dosyası değişikliklerden önce `build/` altından yüklendi.

```sh
mkdir -p build
export Z267="$(mktemp "$PWD/build/konak-sicak-XXXXXX")"
export MAKEFILES="$PWD/tests/konak267/olc.mk"
/home/msyrt/sinirli.sh taskset -c 16,17 /usr/bin/time -f 'toplam %e %U %S %x' make -k -j2 calistir_surucu_konak
python3 -B tests/konak267/rapor.py "$Z267"
unset Z267 MAKEFILES
```

## 2. Make ile bölünen işler

Tek işçili tabanda ölçülen tariflerle iki işçiye ayrılan tekil hedeflerin duvar sürelerini karşılaştırdım. Bu deneylerde nesne paylaşımı kapalıydı. Şemsiyedeki toplam farkı hesaplarken yalnız yukarıdaki aynı işçi sayısına sahip çiftleri kullandım.

| İş | Taban -j1 (sn) | Ayrı -j2 (sn) | Korunan iş |
|---|---:|---:|---|
| Araç 222 | 107,84 | 59,29 | Dört ayrı dizinde bütün modüller, 1.448 + 1.448 + 1.447 + 1.447 girdi |
| Lig 215 | 30,87 | 24,88 | 90 ölçüm, altı grup, grup başına 2.048 tur ve toplam 35 bozma |
| Hedef 131 kanıt | 12,07 | 9,26 | Bozma ve Linux ASan eşliği |
| Kesirli 132 | 17,07 | 14,06 | Uzun koşu ve ASan |
| Lig 198 | 19,29 | 13,92 | Temel sınama ve 19 bozma |
| Lig 202 | 19,65 | 15,75 | Temel sınama ve 20 bozma |

Araç 222 her kaynağı iki kez biçimler, aynı göreli yolda önce ve sonra LLVM çıktısını karşılaştırır. Beş koşunun her birinde fark sıfırdı. Başarılı derlemelerin 2.015’i biçimini korudu, 1.481’i değişti. Retlerde bu sayılar 1.484 ve 810 oldu. Üretilen sınama aracı da dağıtıma girer.

## 3. Yinelenen nesne üretimi

Linux’ta sekiz konak hedefi aynı LLVM girdisinin clang nesnesini paylaşabilir. Anahtar IR içeriğini, dosya adını, derleme bayraklarını, clang ve bağlı kitaplıklarını, ayrıca yardımcı betiği kapsar. Kayıt atomik olarak yazılır. İçerik ile anahtara bağlı damga uyuşmazsa kapı durur. Tanı üreten nesne depoya girmez. Bilinmeyen bayraklarda doğrudan clang yolu korunur. KEMGU denetimi, LLVM üretimi, C derlemesi, son bağlama ve deneyler her seferinde çalışır. Karşılaştırma için make’e `KEMGU_KONAK_NESNE=0` verilebilir.

Lig 215 aynı iki işçiyle kapalı, boş ve sıcak depoda sırasıyla 24,88, 18,22 ve 6,19 sn sürdü. Son iki koşuda 55 kayıt vardı. Ayrı bir JSON ve metin deneyinde aynı 23 ikilinin SHA-256 değerleri üç yolda da eşitti. Bu 23 bağlama çağrısının toplam süreleri sırasıyla 14,83, 11,01 ve 2,52 sn oldu.

## 4. Bozma ve bekleme

Lig 198 ve 202’de sıra numarası tek ve çift olan bozmalar ayrı geçici dizinlerde çalışıyor. Lig 215 grupları da make işçi sınırını paylaşır. Betikler tek başlarına varsayılan çağrıda tüm denetimleri sürdürür. Beş günlükteki 320 KIRMIZI işaretinin devamındaki metin ve tekrar sayıları bire bir eşleşti. Bir işaret birden çok bozmayı özetleyebilir.

Beklenen paniklerde Linux çekirdek döküm yardımcısı sıfır sınırında da devreye giriyordu. 188, 191, 201, 204 ve 219 kapılarında `test/panik182.sh` örneğindeki gibi sert sınır izin verdiğinde yumuşak sınır bir bayt oldu. Sinyal, hata çıktısı, yazma sırası ve zaman aşımı denetimleri korundu. Beş tarifin seri toplamı 72,58 sn’den 27,06 sn’ye indi.

## 6. Kapsam kapısı

`make -j2 calistir_konak267` 30 sn sınırında sekiz sınama çalıştırır. Gerçek make ağacının yedi girişini, [tabandaki 77 hedefi](../../tests/konak267/taban.tsv), betikleri ve bölünen işlerin önkoşullarını denetler. Bozma provasında ayrı bir kopyada yapılan 12 değişikliğin her biri tek başına çıkış 1 verdi.

- Bir ana çağrıyı veya bir depo parçasını kaldırma, 2.048 turu 2.047’ye indirme, ASan yerine uzun koşuyu yineleme ve bir bozma hedefini kaldırma.
- Bozma dizilerinde veya depo diliminde aynı girdileri yinelerken diğerlerini düşürme.
- Anahtardan bayrağı veya IR’yi çıkarma, damgayı anahtardan ayırma ve isabet yolunu kapatma.
- Başarısız ölçümün çıkış kodunu yok sayma.

## Ek havuz ve kalanlar

Tabanın en uzun üç seri tarifini seçtim. Tekil hedefleri iki işçiyle sırayla çalıştırdım. En kısa süre yalnız aynı kipteki iki ek turun küçüğüdür.

| Hedef | Taban -j1 (sn) | İkinci tur (sn) | Üçüncü tur (sn) | En kısa -j2 (sn) |
|---|---:|---:|---:|---:|
| Araç 222 | 107,84 | 55,97 | 55,75 | 55,75 |
| Dil kuralı 134 | 37,00 | 34,99 | 34,84 | 34,84 |
| Paket 263 | 33,42 | 31,93 | 30,83 | 30,83 |

Her iki turda da Araç 222 aynı dört sonuç sayısını verdi. Dil kuralı 134’te 121 sorunun 24’ü reddedildi, 97’si O0, O2 ve ASan ile geçti. Paket 263’te aarch64 ve x86_64 açılışları sırayla geçti. Son iki işin kodu değişmedi. Sürelerini yalnız karşılaştırma için kaydettim.

İki işçiyle en kısa şemsiye süresi 5 dakika 26,86 saniye. Dört işçi için 240 saniye eşiği açık kaldı. Görev sınırından dolayı yüksek paralellik için kestirim yapmadım. Derleyici kusuru gözlenmedi. Ağırlıklar ve eşikler değişmedi. [İlerleme notu](../../otomasyon/chatgpt/codex267_ilerleme.md) kapanış kapılarını kaydeder.
