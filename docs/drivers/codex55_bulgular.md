# Dalga 55 bulguları

## Dalga 54 kayıtlarının yeniden sınanması

[Önceki ölçüm](codex54_bulgular.md). Spark, 18 Aralık 2026.
`make -f tests/drivers/Makefile.drivers` ile hedefler ayrı seçildi.
Kayıt dizini `build/d55/`.

### C53-002 açık · C1 MWAIT

`dalga51-acpi` ile C ve self-host konuklarında tablo yokken
`_CST yok`, bozuk SSDT ile `_CST gecersiz`, sağlam FFH tablosu
ile `_CST durum 2` ve `_PSS durum MHz 2 800 2500` görüldü.
Spark x86 TCG, `max,monitor=on` ile de `AP MWAIT yok HLT`
yolunu seçti. MWAIT yerine HLT çalıştı. Donanım yeteneklerini
doğrulayan CPUID yaprak 5 koşulları korunuyor. C1 alt durumunu
sunan bir konukta sayacın arttığı hâlâ gösterilmeli (13.log).

### Model tanıma

`dalga54-olcum` beşer açılış çiftinde model tanıma açık ve
kapalı çekirdeklerin sırasını dönüşümlü seçti (13.log).

| Araç | Toplam açılış farkı medyanı | Tanıma payı medyanı | En çok |
| --- | ---: | ---: | ---: |
| C | +%7,29 | %0,00739 | %0,00770 |
| Self-host | +%5,00 | %0,00744 | %0,00758 |

İç sayaçlarla ölçülen tanıma işlemi %1 sınırının altında.
Toplam açılış için aynı sınır doğrulanamadı. Çiftler arasında
−%8,66 ile +%37,39 fark ölçüldü. Tüm farkı SMBIOS okumalarına
bağlamak için yeterli veri yok.

### Fiziksel doğrulama bekleyenler

I219-LM PHY ve flash, AMT SOL, G6 DSP ürün yazılımı, xHCI
BIOS sahipliğini devralma ve gerçek port gücü açık kalıyor.
QEMU'daki ses deneyi PCI kimlik ve sınıf okumalarını değiştiriyor.
İki sanal USB denetleyicisinde de USBLEGSUP yeteneği yok.
[Açılış kaydı](../../belgeler/G6_Mini_Donanim.md) bu ayrımı açıklar.

### C53-001 kapalı · kesirli32

`dalga53-llvm` ile iki konukta da beş IR ve üç tanı geçti
(13-llvm.log). Önceki kayıttaki `kesirli32 = 0.1` ve sınır değerler
konakla aynı çıktıyı verdi. ARM64 kontrolü bölüm 10'da geçti.

## C55-001 kapandı · kullanıcı aracı işlev imzası

`dalga55-ir` içindeki imza.ll bir `void @is(ptr %rho, i32 %a0)`
tanımlayıp `call i32 @is(ptr %0)` kullanır. İlk sürümde C ve self-host
ile kurulan ir.elf bu çağrıyı çıkış 0 ve 4.217 baytla kabul etti.
Dönüş türü için kullanılan ilk basamak sıfır olunca parametre sayısı
ayırt edilemiyordu. Dönüş türü artık bir fazlasıyla kodlanıyor.
İki araç hatalı çağrıyı çıkış 1 ile reddetti, dosya oluşmadı.
Doğru imzalı eş program ikisinde de 42 döndürdü (m15.log, 15.log).

## Son durum

Yeni derleyici kusuru gözlenmedi. C55-001 kullanıcı aracında düzeltildi.
Son iki yerel takım çıkış 0 ile tamamlandı. Her iki raporda çekirdek
önbelleği ve ARM ağ kapıları süre bütçelerini, APIC ve çok süreç çocuk
birleşik süre bütçelerini aştı. İkinci koşuda ARM MCS ilerleme kapısı
74,654 sn ile geçmiş medyanın 1,61 katı sürdü. Ölçüm tavanları değiştirilmedi.

İki günlükteki 18 büyük harfli ATLANDI satırının 12'si artımlı
derleme sayacı, biri Lean denetiminin açıklaması. Beşi RAM en çok
1 GiB olduğu için üst bellek deneyinin yapılmadığını bildiriyor.
Dalga 55 korpusu her iki takımda iki derleyiciyle çalıştı.
