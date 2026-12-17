# Dalga 54 bulguları

## C53-001 · Konukta kesirli32 sabiti

[Dalga 53 kaydı](codex53_bulgular.md). En küçük kaynak aşağıda.

```kem
işlev main() -> tam32 { değişken x: kesirli32 = 0.1; ver 0; }
```

Konakta `build/kemgu --llvm --mimari x86_64-none` ve aynı seçeneklerle
`build/codegen` çıkış 0 ve bir `store float` üretti. Değişiklik öncesi
`make -f tests/drivers/Makefile.drivers dalga53-llvm` ile C ve self-host
konuk araçları çıkış 1 ve `kesirli32 sabit donusumu desteklenmiyor`
tanısını tekrarladı. Kayıt `build/d54/13base.log`.

Çözüm kullanıcı ELF'indeki eksik ABI işlevlerini tamamlıyor. Yazılım
aritmetiği sonlu binary64 sayılarda ikinin kuvvetleriyle ölçekleme,
karşılaştırma, tam temsil edilen fark ve 24 bit mantisle sınırlı.
Sınır dışındaki işlemler tanıyla durur. Konuk derleyicisinde tam bir
kayan nokta kütüphanesi veya yeni bir dil özelliği gerekmiyor.

## C53-002 · C1 MWAIT ölçümü açık

`make -f tests/drivers/Makefile.drivers dalga51-acpi` iki derleyicide
sağlam FFH C1 SSDT için `_CST durum 2`, `_PSS durum MHz 2 800 2500`
verdi. Bozuk tablo reddedildi. Spark üzerindeki x86 TCG konuklarında
`max,monitor=on` ile yine `AP MWAIT yok HLT` ve sıfır MWAIT sayacı
görüldü. İlgili CPUID yeteneğini sunan bir QEMU ortamı gerekiyor.
Bu koşumda HLT geri dönüşü sınandı. Kayıt `build/d54/13base.log`.

## Donanım sınırları

QEMU Intel I219-LM PHY, flash ve AMT ürün yazılımını benzetmiyor.
PCI seri aygıtı G/Ç BAR'ı sunuyor. MMIO yolunun adres hesabı ve
iki PCH için yazmaç politikası bağımsız girdilerle sınandı. Fiziksel
M900 ve G6 açılışı, SOL bağlantısı ve gerçek diskler denenmedi.

### Son doğrulama

C53-001 x86_64 ve ARM64 konuklarında kapandı. İki derleyicide
`0.1` konak self-host IR'ıyla birebir aynı ve çıkış 0. x86_64'te
ayrıca sekiz sınır sabiti, iki farklı eşit uzaklık durumu ve üç
olumsuz kaynak/erişim şekli denetlendi. Son kayıtlar
`build/d54/13-*.log`. Yeni bir derleyici kusuru saptanmadı.

## Model tanıma ve süre sınırı

`dalga54-olcum` son kaynaklarda tanı çalışmasının payını C ve
self-host ile sırasıyla en çok %0,00831 ve %0,00782 ölçtü. Beşer
çiftin toplam açılış medyan farkı +%0,96 ve +%2,23 oldu. Bu seri
tüm açılış için %1 sınırını iki derleyicide birden doğrulamıyor.
Gözlemlenen tekil farklar −%5,55 ile +%10,32 arasında. İlk serilerde
işaret de değişti. Bu nedenle toplam farkı doğrudan SMBIOS maliyeti
olarak yorumlamıyoruz. Kayıt `build/d54/sonolcum.log`.
