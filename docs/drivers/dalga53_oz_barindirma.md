# Dalga 53 · Konukta LLVM IR üretimi

`kemgu.elf --llvm` var olan self-host sürücüsünün `llvm_ana`
işlevini çağırır. Konuk hedefi `x86_64-unknown-none-elf`.
Konak karşılaştırması aynı hedefle yapılır.

```sh
build/codegen --llvm --mimari x86_64-none kaynak.kem
make -f tests/drivers/Makefile.drivers dalga53-llvm
```

C derleyicisiyle hazırlanan kullanıcı ELF'i 650.424 B, self-host
derleyicisiyle hazırlanan ELF 675.200 B oldu. Her ELF üç yükleme
segmentiyle bağlandı. Kâhin iki ELF'te de bir tamsayı programını,
bir Türkçe tanımlayıcıyı ve bir `kesirli64` sabitini bayt bayt
denetledi. Eksik dosyada, tip hatasında ve sözdizimi hatasında
çıkış 1 ve tanı geldi. Konak tip ve sözdizimi tanılarıyla metin aynıydı.

`kesirli32` sabit yuvarlama yolu yazılım aritmetiği gerektirir.
Bağlayıcıda görülen yerleşikler `metin_kesirli_gecerli`,
`metin_kesirli`, `kesirli_metin` ve `__adddf3` gibi on
yazılım aritmetiği işlevidir. Konuk bu yola girerse tanı verip
çıkış 1 ile durur. Hedeflenen küçük IR örnekleri bu yolu kullanmaz.

Binary64 sözcük dönüşümü için aynı C yordamı konak kâhinine ve
iki x86_64 kullanıcı ELF'ine bağlanır. Kâhin Python'un `float()`
ve `repr()` gidiş dönüşünü kullanır. Metin baytları KEMGU
konak biçiminin 15–17 hanelik `%g` kuralını izler. Bu kuralın
tam sayı ve üs yazımı Python'un `repr()` yazımından farklıdır.

## 7. Konuk ve konak performansı

Spark'ta x86_64 TCG konuğunda her satır üç koşumun medyanıdır.
Kaynak okuma ve IR çıktısı ölçüme dahil. Konuk süresi 10 ms
tıklardan hesaplandı. Konak süresi süreç ve ölçüm aracının
başlatılmasını da kapsar. Konuk heap üst noktası ile konak
tepe RSS'i farklı bellek ölçüleridir.

| Kaynak | ELF derleyicisi | IR (B) | Konuk tık (aralık) | Konuk (ms) | Konuk heap (B) | Konak (ms) | Konak tepe RSS (KiB) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 53 B | kemgu | 6.456 | 4 (3–5) | 40 | 791.552 | 1,995 | 2.244 |
| 53 B | codegen | 6.456 | 3 (3–5) | 30 | 791.552 | 1,616 | 2.180 |
| 4.703 B | kemgu | 17.274 | 32 (31–32) | 320 | 1.316.288 | 8,266 | 2.724 |
| 4.703 B | codegen | 17.274 | 32 (32–32) | 320 | 1.316.288 | 5,566 | 2.724 |

```sh
python3 tests/qemu/dalga53_llvm.py build/kemgu --tekrar 3
python3 tests/qemu/dalga53_llvm.py build/codegen --tekrar 3
```

Önceki 72 işlevli ayrıştırma fikstüründe `değer` anahtar sözcüğü
tanımlayıcı olarak kullanılmıştı. IR ölçümü aynı ölçekte geçerli
bir fikstür ve bir `main` işlevi kullanır. Konak RSS'i GNU
`time` ile doğrudan ölçülür. Python sürecinden `wait4` ile
alınan ilk ölçüm, disk imajı hazırlığında ayrılan belleği de
saydığı için tablodan çıkarıldı.
