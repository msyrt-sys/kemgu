# Dalga 52 · KEMGU araçlarının kullanıcı alanında çalıştırılması

## 1. Fizibilite

Spark üzerinde kullanıcı derleme hattı ve 73 `test/kullanici/*.kem`
programı bulundu. Standart `surec_elf.py` kaynağı çalışma zamanı ile
birleştiriyor. `selfhost/lexer.kem` bu şekilde verildiğinde
`drivers::ag::bayt` içe aktarımı ile lexer'ın `bayt` işlevi çakışıyor
(C ön denetiminde T024). Bunun ardından kaynak, çalışma zamanından ayrı
bir nesne olarak iki derleyiciyle denendi.

```sh
make -j4 build/kemgu build/codegen
for derleyici in kemgu codegen; do
  for arac in lexer codegen; do
    build/$derleyici --llvm --mimari x86_64-none selfhost/$arac.kem > build/$arac-$derleyici.ll
    clang -target x86_64-unknown-none -mgeneral-regs-only -O2 \
      -ffunction-sections -fdata-sections -Wno-override-module \
      -c -x ir build/$arac-$derleyici.ll -o build/$arac-$derleyici.o
    llvm-nm -u build/$arac-$derleyici.o
  done
done
```

Her iki derleyici hem lexer hem birleşik sürücü nesnesini üretti.
Her nesne aynı aşamada iki derleyicide aynı dış sembolleri istedi.

| Grup | Lexer / birleşik sürücü | Kullanıcı alanı karşılığı |
| --- | --- | --- |
| Giriş | `main()`, `kdl_arg_sayi`, `kdl_arg_al` | `_start` ve `sis_argv` var. Yerleşik argüman sarmalları ve giriş bağlama adımı eksik. |
| Dosya | `kdl_dosya_oku`; birleşik sürücüde ayrıca `kdl_dosya_var_mi` | `sis_ac`, `sis_oku`, `sis_kapat`, `sis_bilgi` var. Yerleşik sarmalları eksik. |
| Metin | `kdl_metin_bayt`, `kdl_metin_esit`, `kdl_metin_kes`, `kdl_metin_uzunluk` | `kem_heap.kem` ve `kem_metin_elf.kem` karşılıyor. |
| Ek metin işlemleri | Birleşik sürücüde birleştirme, önek, içerme, değiştirme, metinden tamsayı, kod noktası | Birleştirme ve kod noktası var. Önek, içerme, değiştirme ve tamsayı dönüşümü yerleşik sarmalı eksik. |
| Dizi | Lexer dış dizi sembolü istemedi. Birleşik sürücüde tamsayı ve işaretçi dizileri var. | `kem_heap.kem` ve `kem_dizi_genis.kem` karşılıyor. |
| Çıktı | `kdl_yaz_karakter`, `kdl_yaz_tam`; birleşik sürücüde `kdl_yaz_bayt`, `kdl_yazdir_hata` | `sis_yaz` ve `sis_bayt_yaz` var. Yerleşik çıktı sarmalları eksik. |
| Ondalık | Birleşik sürücü ondalık dönüştürme ve `__adddf3` dahil 10 kayan nokta yardımcısı istiyor. | Kullanıcı ELF derleme hattında bu yardımcılar bulunmadı. |

Ham günlükler ve nesneler `build/dalga52/01-*` altında. Bu ölçüm
nesne üretimini ve sembol bağımlılıklarını doğruladı.

## 3. Konukta ayrıştırma ve tip denetimi

Birleşik sürücüye, ayrıştırma ve tip denetimi işlevlerini çağıran ince bir
giriş bağlanır. Özgün `main` ve LLVM üretim yolu bağlama sırasında elenir.
Bu yüzden kayan nokta aritmetiği ve konak çalışma zamanı ELF'e girmez.
Erişilen aşama `--check`. Türkçe tanımlayıcılı kaynak, kısa ondalık sayı,
eksik noktalı virgül ve uyuşmayan dönüş tipi iki derleyicide konak
`build/codegen` çıktısıyla karşılaştırıldı.

| Aşama | Konuk heap üst noktası | Konuk süre | Konak süre |
| --- | ---: | ---: | ---: |
| Sözcük çözümleme | 332.240–397.856 B | 1–2 tık | 0,634–1,073 ms |
| Ayrıştırma | 660.320 B | 1–2 tık | 0,663–1,157 ms |
| Tip denetimi | 594.704–660.320 B | 1–2 tık | 0,806–1,306 ms |

Aynı kısa fikstürler için iki x86_64 TCG koşusunun aralığıdır. Konuk
ölçümü kaynak okuma ve çıktı dahil 10 ms çözünürlüklü zamanlayıcıyı,
bellek için kullanıcı heap'inin ulaştığı en yüksek adresi kullanır.
Konak süresine süreç başlatma ve çıktı yakalama dahildir. ELF'in
kullanıcı heap alanı 8 MiB'dır. Tam ham sonuçlar `build/dalga52/03-olcum-*`
altında yer alır.

## 13. ARM64 kullanıcı ELF'i

Özgün `selfhost/lexer.kem`, Model B yükleyicisinin okuyacağı ayrı
bir AArch64 ELF'e bağlandı. Model B yükleyicisi kod sayfalarını
çalıştırılabilir ve salt okunur eşler. Lexer MiniFS kaynağını SVC 18
ile okur ve token baytlarını SVC 5 üzerinden seriye yazar. SVC
tamponları mevcut ARM kullanıcı penceresinde kalır.

`python3 tests/qemu/dalga52_arm_token.py build/kemgu` ve aynı
komutun `build/codegen` sürümü üç kaynakla konak `--token`
çıktısını bayt bayt denetler. Eksik kaynak ve desteklenmeyen kip
de kapıda sınanır. İki derleyici KVM ve TCG'de aynı sonucu verdi.

ARM seri kabuğunun `calistir` komutu betik çalıştırır. ELF ve
parametreleri bu kâhin Model B yükleyicisine diskten verir.
MiniFS'in bu yolunda kaynak adı dört bayt, içerik en çok 511 bayttır.

## 15. Konuk ve konak süreleri

Yerel Spark'ta x86_64 TCG konuğu. Konukta kaynak okuma, çözümleme
ve seri çıktı aynı ölçüm aralığına girer. Konakta aynı kaynak QEMU
dışında `build/codegen` ile çalıştırıldı. Konak süresi süreç
başlatmayı ve çıktının borudan alınmasını içerir. Her satır üç
koşumun medyanını ve konuk tıklarının aralığını gösterir.

| Kaynak | Kip | Konuk ELF derleyicisi | Konuk tık medyanı (aralık) | Konuk medyanı (ms) | Konak medyanı (ms) | Konuk heap üst noktası (B) |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| 53 B | token | kemgu | 0 (0–2) | 0 | 1,163 | 397.856 |
| 53 B | token | codegen | 0 (0–2) | 0 | 1,108 | 397.856 |
| 53 B | parse | kemgu | 1 (0–1) | 10 | 1,047 | 660.320 |
| 53 B | parse | codegen | 1 (1–1) | 10 | 0,928 | 660.320 |
| 5.412 B | token | kemgu | 61 (61–62) | 610 | 2,559 | 397.856 |
| 5.412 B | token | codegen | 62 (61–62) | 620 | 2,582 | 397.856 |
| 5.412 B | parse | kemgu | 10 (10–10) | 100 | 3,027 | 791.456 |
| 5.412 B | parse | codegen | 10 (10–10) | 100 | 2,027 | 791.456 |

Konuk saati 10 ms adımlıdır. 0 tık, kısa işlemin ölçüm sırasında tık
sınırını geçmediğini gösterir. 72 işlevli 5.412 B kaynak 28.139 B
token, 17.467 B sözdizimi ağacı üretti. Tablodaki süreler bu
çıktıların aktarımını da kapsar.

```sh
python3 tests/qemu/dalga52_kemgu_kahin.py build/kemgu --olc --tekrar 3
python3 tests/qemu/dalga52_kemgu_kahin.py build/codegen --olc --tekrar 3
```

Ham satırlar `build/dalga52/15-{kemgu,codegen}.log` altında.
