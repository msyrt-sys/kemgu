# Dalga 31 bulguları

## C31-001 — Değişken başvurudan salt okunur başvuruya çağrı

```kemgu
yapı Kayit { n: tam32; }
işlev oku(r: &Kayit) -> tam32 { ver r.n; }
işlev cagir(r: &değişken Kayit) -> tam32 { ver oku(r); }
işlev main() -> tam32 {
    değişken r: Kayit=Kayit {n:0};
    ver cagir(&değişken r);
}
```

- `build/kemgu --check build/d31-c31-001.kem`: `T001`, 3:55,
  «arguman tipi parametre tipi ile uyumsuz».
- `build/codegen --check build/d31-c31-001.kem`: `OK`.
- VFS kimlik yardımcısı çağıranların mevcut `&değişken KabukDisk`
  türünü alıyor. Yardımcı diski değiştirmeden uid ve gid değerlerini kopyalıyor.

## RAID-1 aygıt çıkarma

QEMU 8.2.2, durdurulmuş ARM `virt` konuğunda VirtIO-MMIO
`device_del` isteğini «Bus 'virtio-mmio-bus.31' does not support
hotplugging» ile reddetti. RAID-1 kâhini x86 Q35'in PCIe kök
yuvalarında gerçek aygıt çıkarma ve geri takmayı ölçtü.

## ARM arşiv uzantısı

ARM FAT kâhininde `IN.ZIP` iki derleyicide «arsiv son blok»
hatası verdi. Ortak arşiv dağıtıcısı büyük harfli uzantıyı
tar biçimi olarak açıyordu. Türkçe dosya adları için kullanılan
karşılaştırıcı ASCII `I` harfini noktasız `ı` ile eşlediği için
ZIP ve GZ uzantıları ASCII olarak karşılaştırılıyor. ARM ZIP
okuma/yazma ve x86 ZIP yazma kapıları geçti.
