# Dalga 25 bulguları

## C25-001 — Yalnız desende bulunan metin sabiti

C derleyicisi bir metin sabiti yalnız `eşleş` deseni içinde kullanıldığında
LLVM üretimini durduruyor. Self-host LLVM üretiyor. Ölçülen iki komut
`build/kemgu --llvm build/dalga25-probe/metin_esles.kem` ve
`build/codegen --llvm build/dalga25-probe/metin_esles.kem`.

```kemgu
işlev main() -> tam32 {
    değişken kip: metin = "1024x768";
    eşleş kip {
        "800x600" => { ver 0; }
        _ => { ver 1; }
    }
}
```

C rc=1 ve `metin literal kayitsiz`. Self-host rc=0 ve 6772 bayt LLVM.
Ekran kipi komutu mevcut `bm_esit` karşılaştırmasını kullanıyor.

## Çevre ve kalan kapsam

- Bölüm 4 ve 6. Konakta `mcopy` ve `mdir` yok. Gerçek QEMU diskleri
  Python FAT okuyucusu ve `fsck.fat` ile doğrulandı.
- Bölüm 8. Dikey USB tekerleği QEMU GOP kareleriyle doğrulandı. Yatay HID
  kaydırma için aygıt raporu işleme ve kullanıcı arabirimi desteği açık.
- Bölüm 11. UEFI devir alanı etkin GOP kipini taşıyor. QEMU standart
  VGA BGA üzerinden canlı kip değişiyor. Firmware GOP kip tablosunun
  çekirdeğe aktarımı açık.
- Bölüm 15. QMP ile ARM KVM'nin dört vCPU'sunda dört eşzamanlı EL0
  bağlamı, iki derleyicide ayrı ayrı doğrulandı. Seri kabuğun
  deneysel SMP süreç zamanlayıcısı ile `top` bütünleşmesi açık.
- Bölüm 16. ARM virtio-mmio ağ envanteri seri kabukta yer alıyor.
  ARM USB envanteri ve seri kabuktan x86 ile ortak aktarım komutu açık.
- Başarım. Bölüm 1–3 ölçüm tabloları ilerleme dosyasında. Host yükü ve QMP
  tuş gecikmesi özellikle milisaniyelik kabuk ölçümlerine yansıyor.
