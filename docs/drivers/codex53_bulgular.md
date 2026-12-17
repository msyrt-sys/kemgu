# Codex Dalga 53 bulguları

## C53-001 · Konuk LLVM sürücüsünde kesirli32 sabiti

En küçük kaynak `işlev main() -> tam32 { değişken x: kesirli32 = 0.1; ver 0; }`.
`build/kemgu --llvm --mimari x86_64-none` ve aynı seçeneklerle
`build/codegen` konakta çıkış 0 ve `store float` içeren IR üretiyor.

`make -f tests/drivers/Makefile.drivers dalga53-llvm`, aynı kaynağı
konuğa `/ev/veri/kesir32.kem` olarak koyar. C ve self-host ELF'leri
`kemgu: kesirli32 sabit donusumu desteklenmiyor` tanısını ve çıkış 1'i
verir. Kullanıcı ABI'sinde eksik olan yol yazılım kayan nokta
aritmetiği ile `metin_kesirli`, `metin_kesirli_gecerli` ve
`kesirli_metin` dönüşümlerini kullanır. Tanıdan önce IR bildirimlerinin
bir ön eki çıkmış olabilir. Çıkış kodu bu dosyanın durumunu belirtir.

Çıkış kodu 0'a çevrilen iki mutasyon tanı kâhini tarafından reddedildi.
Konak IR'ı ve konuk kayıtları `build/dalga53/14/` altında.

## C53-002 · QEMU TCG'de C1 MWAIT ölçüm koşulu

C52-003, `make -f tests/drivers/Makefile.drivers dalga51-acpi` ile
C ve self-host imajlarında tekrarlandı. QEMU `max,monitor=on` ve
sağlam FFH C1 SSDT ile `_CST durum 2` ve `_PSS durum MHz 2 800 2500`
raporlandı. Her iki imaj `AP MWAIT yok HLT` yolunu kullandı. CPUID
C1 MWAIT yeteneğini bildirmediği için MWAIT sayacı sıfır kaldı.

Olumsuz ACPI şekli bozuk `_CST` ve `_PSS` tablolarını reddetti.
Çalışma zamanı C1 MWAIT ölçümü ilgili CPUID bitini sunan bir
x86 koşucusu gerektiriyor. Kayıt `build/dalga53/14/acpi.log`.

## Dalga 52'nin diğer kayıtları

- C52-001. 10.205 ondalık ve binary64 örneği tekrar geçti. Konuk
  C ve self-host ELF'leri geniş ondalık aralığını kullanıyor.
- C52-002. Yeni ARM EFI yerleşiminde 128 MiB açılış ve B yuvasından
  dönüş iki derleyicide doğrulandı. Dalga 53 bölüm 3 ve 11 kayıtları.
- C52-004. Normal çekişme matrisi iki derleyicide ayrı ayrı 30/30
  geçti. %100 yüklü iki CPU ile ARM aşırı abonelik taramasındaki 20
  başlatmanın 18'i tamamlandı. Süre sınırına ulaşan iki çalışmada da
  bilet sırası ve sayaç eşitliği doğrulandı. Ağır yük sonuçları
  [bölüm 15'te](codex53_ilerleme.md#15-smp-yük-taraması) yer alıyor.

[Dalga 52 bulguları](codex52_bulgular.md)
