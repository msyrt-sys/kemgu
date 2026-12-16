# Codex Dalga 51 bulguları

## C51-001 — ARM64 EFI'de 128 MiB yükleme alanı

QEMU `virt` ve EDK2 ile 128 MiB'lık konuk, B kaydını seçtikten sonra
`EFI HATA ARM AllocateAddress` verdi. EFI bellek haritası
`0x400f0000–0x40170000` aralığını Runtime Services kodu,
`0x40170000–0x40330000` aralığını Runtime Services verisi olarak
gösterdi. İlk aralık `0x40080000`'de başlayan çekirdeğin yükleme
alanıyla kesişiyor. Yükleyici bu aralıkları koruyor ve tahsisi reddediyor.

Aynı EDK2 ile 256 MiB'da çekirdeğin bağlı olduğu adres aralığı
ayrılabildi. İki derleyicide bekleyen yuvanın kalıcılaşması ve iki
başarısız denemeden sonra geri dönüş doğrulandı. Bu nedenle ARM EFI
kapısı 256 MiB kullanıyor. Ham kayıtlar
`build/dalga51/15-arm-efi-128.log` ve `build/dalga51/12-arm2.log`.

## C51-002 — QEMU TCG'de MWAIT C1

TCG'nin `max,monitor=on` modeli ve FFH C1 içeren sağlam SSDT ile
`_CST` ve `_PSS` raporlandı. Gerekli CPUID C1 MWAIT alt durumu
bildirilmedi. İki derleyicide de HLT QMP ile görüldü ve MWAIT sayacı
sıfır kaldı. MWAIT komutunun çalışma zamanı ölçümü, gerekli C1
yeteneğini bildiren bir işlemci gerektiriyor. Ham kayıt
`build/dalga51/07-acpi-son.log`.

## C51-003 — İki konak CPU'sında ARM64 SMP ilerlemesi

CPU 16–17 ve iki yük konuğunda sekiz vCPU'lu TCG koşusunda konuk PPI
oranı C'de 44,6–54,3 Hz, self-host'ta 50,9–63,2 Hz oldu. Her iki derleyici
konuk ve QMP kayıtlarını eşleştirdi. C bilet kilidi alt koşusu 12,103 sn
sonunda 12.697 işi tamamladı. Ortak sayaç, yerel yazım ve yazılan FIFO
dizisi uyuştu, kayıp sıfırdı. Self-host örneği 16.384 işi kayıpsız
tamamladı. Aşırı abone KVM matrisindeki 20 QEMU başlatması geçti.

KVM'deki dört süreçli asal eleği iki derleyicide de Python ile aynı
2.063.689 sonucu verdi. Yük altında hızlanma C için 1,137×,
self-host için 1,245× oldu. Bu değerler 1,50× ölçüm eşiğinin altında
kaldı. Normal takımın süre sınırları korunuyor.

İki CPU'ya sabitli x86 açılış ölçümünün konak / konuk medyanları C'de
632,9 / 486,9 ms, self-host'ta 721,4 / 517,0 ms oldu. 650 ms bütçesi
yalnız ikinci derleyicinin konak ölçümünde aşıldı. Hatalı FIFO sırası,
durmuş sayaç, atlanan QEMU ve eksik medyan tarama birim
denetimlerinde reddedildi.

[Dalga 50 kök kanıtları](codex50_bulgular.md)
