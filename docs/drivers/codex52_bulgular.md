# Codex Dalga 52 bulguları

## C52-001 · Kapsamlı ondalık dönüştürme

Konak çalışma zamanı doğru yuvarlama için `strtod` ve 15–17 hanelik
biçimleme kullanıyor. Konukta en çok 15 anlamlı hane ve −99 ile +99
arasındaki bilimsel gösterim üssü işleniyor. Daha geniş bir sayı için her
iki konuk ELF'i de `kemgu: ondalik bicim siniri` ile çıkış 1 veriyor.

Küçük örnek: `işlev main() -> tam32 { değişken e: kesirli64 = 1.2345678901234567; ver 0; }`.
Konakta `build/codegen --parse kaynak.kem` ile AST üretilir. Konuk
kâhininde aynı örnek `/ev/veri/hane.kem` olarak bulunur. Bu, konuk
çalışma zamanının uygulama sınırıdır. Ölçüm kayıtları
`build/dalga52/03-olcum-{kemgu,codegen}.log`.

## C52-002 · ARM64 EFI bellek haritası

Dalga 51'deki C51-001, Spark'ta iki ELF ile tekrarlandı. 128 MiB
EDK2 konuğu sağlam B yuvasını seçip `EFI HATA ARM AllocateAddress`
verdi. Başarısız tahsis sağlam yuvanın ESP baytlarını değiştirmedi.
Yükleme aralığı `0x40080000` adresinden başlıyor. Yazılım haritası
`0x400f0000–0x40170000` ve `0x40330000–0x40430000` aralıklarını
Runtime Services kodu, `0x40170000–0x40330000` aralığını Runtime
Services verisi olarak bildirdi.

256 MiB ile iki derleyicide de B yuvasının kalıcılaşması ve bozuk
B sonrasında A'ya geri dönüş geçti. 128 MiB'da bu EDK2 ile açılış
için çekirdek yükleme yerleşiminin değiştirilmesi gerekiyor.
`tests/qemu/dalga51_arm.py` içindeki isteğe bağlı `--efi-128`
bu yazılım sürümünün tanısını denetler.
Ham kayıtlar `build/dalga52/16/efi-*.log`.

## C52-003 · QEMU TCG işlemcisinde MWAIT C1

Dalga 51'deki C51-002, `dalga51-acpi` ile iki derleyicide tekrarlandı.
`max,monitor=on` ve sağlam FFH C1 SSDT ile rapor `_CST durum 2` ve
`_PSS durum MHz 2 800 2500` verdi. CPUID denetimi gerekli C1 MWAIT
yeteneğini bulamadı. Her iki koşu `AP MWAIT yok HLT` raporladı.
MWAIT sayacı sıfır, QMP'de en az üç vCPU HLT'deydi. MWAIT yolunun
çalışma zamanı ölçümü C1 desteğini bildiren bir işlemci gerektiriyor.
Ham kayıt `build/dalga52/16/acpi.log`.

## C52-004 · ARM64 SMP konak çekişmesi

CPU 12 ve 13 iki yük konuğu ile %100 meşgulken sekiz vCPU'lu KVM
bilet kilidi iki derleyicide 16.384 işi tamamladı. Sıralama ve yerel
sayaçlar uyumlu, kayıp sıfırdı. Aynı yükte sekiz vCPU'lu TCG için
PPI konuk aralıkları C'de 54,8–65,8 Hz, self-host'ta 27,7–33,2 Hz
oldu. DTB, QMP ve seri kayıtları eşleşti.

KVM asal eleğinde iki derleyici Python ile aynı 2.063.689 sonucu ve
aynı dört alt toplamı verdi. Üçer örnek üzerinden tek/dört vCPU
hızlanması C'de 1,227×, self-host'ta 1,189× ölçüldü. Yükte her ikisi
1,50× altında kaldı, normal takımın eşiği korundu.
Ham kayıtlar `build/dalga52/16/smp-*.log`.

[Dalga 51 bulguları](codex51_bulgular.md)
