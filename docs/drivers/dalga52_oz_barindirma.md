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
