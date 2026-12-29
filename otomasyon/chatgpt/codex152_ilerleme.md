# Dalga 152 · Uzun kapılar

Yerel `codex/dalga152`, taban `50799fad`. Başlangıç 29.12.2026 05.50 TSİ.
Paylaşımlı ARM64 konakta x86_64 yazılım öykünmesi, bağımsız make çağrısı
başına bir iş, en çok iki QEMU. Hazır derleyici için yerel make
çağrılarında `-o selfhost/konak.kem` kullanıldı. Kurulum kapısı kendi
geçici klonunu boş build ve boş ev diziniyle kurar.

## A · Ölçüm

[Kaynak satırları, tekrar gerekçeleri ve ölçüm tablosu](../../docs/drivers/codex152_olcum.md).
İlk iki bağımsız soğuk çağrı aynı çekirdeği üretti. Kabuk14 ilk yarıda
iki ELF hazırlık çağrısı 592,93 sn sürdü. İkinci yarıda 44 isabetle
2,08 sn. İki yarının her birinde 5 açılış, 5 boşta gözlem ve 6.070
etkin saatli bekleme var. Kaynak-çocuk yarılarında toplam 10 açılış,
1.000 çocuk ve 2.010 CSV kaydı var.

### C152-001 · Konukta LLVM üretimi

`make -j1 -o selfhost/konak.kem calistir_bm_x86_boru` tabanda 202 sn
sonra çıkış 2 verdi. Dolu, zincir, yon, abi, betik, metin geçti.
Altıncı açılışta `/ev/bin/kemgu.elf --llvm /ev/veri/kat.kem > /ev/kat.ll`
için beklenen `KABUK_HAZIR` yerine `kemgu: kaynak okunamadi (sinir 1 MiB)`
geldi. `build/surec.k4XMQa/surec.fat` içindeki /VERI/kat.kem bağımsız
FAT okuyucusunda 91 bayt, SHA-256 değeri
`24c4fabfc5ac974b4473fe7e170f69b89f57bd708eb22dcf361d070bad04bea3`.

```kem
işlev kat(x: tam32) -> tam32 { ver x * 3 + 1; }
işlev main() -> tam32 { ver kat(14)-1; }
```

Bu, C147-001'in tekrarı. Dört vCPU'lu boru 157 sn, 5 açılış ve
6 senaryoyla geçti. Bu tarifte Dalga 54 çağrısı yok. Tek işlemcili
yolun sonraki aşamaları ölçülemedi. Derleyici ve kâhin beklentisi korundu.
