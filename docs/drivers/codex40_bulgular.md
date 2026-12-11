# Dalga 40 ölçüm bulguları

## Başlangıç koşulları

- Kaynak `38d65b7f`, şube `codex/dalga40`. Başlangıçta sınıf envanteri
  122 x86 QEMU, 24 ARM QEMU, 64 derleyici ve 42 diğer kapı içeriyor.
- Spark 20 mantıksal işlemci görüyor. x86 koşucuya kayıtlı ana makine
  anahtarıyla erişim doğrulandı. Koşucu 12 işlemci, 23.047 MiB
  kullanılabilir bellek, LLVM 18.1.3, QEMU 8.2.2 ve okunabilir/yazılabilir
  `/dev/kvm` bildirdi.
- İlk yerel ölçüm sırasında Spark'ta Dalga 39'un tam takımı da çalışıyordu.
  `/proc/stat` makine genelindeki yükü ölçer. I/O beklemesi boşta süresine
  dahildir. Süre, örnekleme aralığındaki ortalama boş CPU payının saniye
  cinsinden karşılığıdır.
- Önkoşul zinciri make grafiğinde gözlenen tarif süreleriyle ağırlıklandırılır.
  Her makinenin ham kayıtları ayrı değerlendirilir. Bölünmüş duvar saati
  koordinatörün monotonik saatiyle ölçülür.

## Ölçüm tablosu

| Kip | Taban medyan | Sonuç medyan | Hedef |
| --- | ---: | ---: | ---: |
| Yalnız Spark | Ölçüm sürüyor | — | ≤ 15 dk |
| Spark + x86 koşucu | Ölçüm sürüyor | — | ≤ 9 dk |
