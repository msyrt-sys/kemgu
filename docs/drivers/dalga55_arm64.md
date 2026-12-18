# ARM64 konuk kod üretimi fizibilitesi

**Karar.** Aynı tamsayı alt kümesi ARM64 için uygulanabilir. Bu
koşumda ARM64 konuğu LLVM metnine kadar doğrulandı. Konukta ARM64
makine kodu ve yeni ELF üretilmedi.

[Model B deneyi](../../tests/qemu/dalga53_arm_llvm.py) KVM'de C ve
self-host ile oluşturulan araçları ayrı ayrı çalıştırdı. Araç ELF'leri
622.312 ve 648.048 bayt. Aşağıdaki üç küçük program için konuk IR'ı,
konakta `build/codegen --llvm --mimari arm64` ile üretilen metinle
aynı. x86_64 ile fark hedef satırı ve işlevlerin `noredzone` niteliği.

| Kaynak | Kaynak B | ARM64 IR B |
| --- | ---: | ---: |
| cg5_gcd | 159 | 7.399 |
| cg5_fib | 126 | 7.096 |
| cg6_i64param | 131 | 6.824 |

## Taşıma sırası

1. IR okuma, türler, SSA yuvaları ve dal hedefleri ortak kalabilir.
   Hedef satırını ve işlev niteliklerini mimariye göre doğrulamak,
   x86 komut üretimini ayrıştırmadan ayırmak gerekir.
2. [ARM64 kullanıcı bağlayıcısındaki](../../linker/user-aarch64.ld)
   giriş 0x54000000. Mevcut deney PT_LOAD sonunu 0x540f0000 ile
   sınırlıyor ve yazılabilir yürütülebilir segmenti reddediyor.
   EM_AARCH64, dört baytlık komutlar, hizalı yığın, dönüş adresinin
   korunması ve ARM kullanıcı SVC katmanı gerekli. Yükleme sonrası
   komut önbelleği eşlemesini mevcut yükleyici yapmalı.
3. [MiniFS deneyi](../../tests/qemu/dalga52_arm_token.py) dört
   baytlık ad ve 512 bayttan kısa kaynak kullanıyor. Ölçülen IR
   bu tek sektöre sığmaz. İlk denemede çevirici IR'ı aynı süreçte
   bellekten alabilir. ELF için ayrı çok sektörlü alan ve yükleme
   öncesi sınır denetimi gerekir. Ayrı 64 KiB IR, 260 KiB ELF ve
   164.096 bayt çalışma tablosunun ön uçla toplam bellek tüketimi
   ayrıca ölçülmeli.
4. İlk uçtan uca kapı EBOB örneğinin dönüşünü ve çıktı baytlarını
   konakla karşılaştırmalı. Yanlış mimari, kesik segment ve taşan
   dal uzaklığı ayrı ret örnekleridir.

Tekrar için `make calistir_kem_os_arm` ardından her iki derleyiciyle
`PYTHONPATH=tests/qemu:tests/drivers/disk python3 -B tests/qemu/dalga53_arm_llvm.py build/kemgu`
ve aynı komutun `build/codegen` biçimini çalıştırın.
