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
