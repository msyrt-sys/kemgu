# Dalga 46 bulguları

## C45-002 — Uzun kabuk turu

Masaüstü tek bir kabuk komutu olarak koşarken süreç yükleme geçicileri
kabuğun açık kalan tur bölgesine yazılıyordu. QMP ölçümünde olaylarla
birlikte blok sayısı 3'ten 15'e çıktı. Ayrı ELF planı bölgesi, yerinde FAT
önbellek kopyası ve RAM dosya sistemi işlem bölgelerinden sonra kısa
kâhinde 50 SSH ve 50 indirme sonunda en yüksek değer 3 bloktu.
`codex46_ilerleme.md` ölçüm komutlarını ve uzun örnekleri içerir.

## C46-001 — Farklı modüllerdeki aynı tip adı self-host IR'ında iki kez tanımlanıyor

Üç dosyayı depo köküne göre `build/dalga46/c46_001/` altına koyun.

`mod_a.kem`

```kem
genel yapı C46Kayit { genel x: tam32; }
genel işlev c46_a() -> tam32 {
    değişken k: C46Kayit=C46Kayit {x:1};
    ver k.x;
}
```

`mod_b.kem`

```kem
genel yapı C46Kayit { genel x: tam32; }
genel işlev c46_b() -> tam32 {
    değişken k: C46Kayit=C46Kayit {x:2};
    ver k.x;
}
```

`tekrar.kem`

```kem
kullan build::dalga46::c46_001::mod_a::{ c46_a };
kullan build::dalga46::c46_001::mod_b::{ c46_b };
işlev main() -> tam32 { ver c46_a()+c46_b()-3; }
```

```sh
tekrar=build/dalga46/c46_001
for derleyici in kemgu codegen; do
    build/"$derleyici" --llvm "$tekrar/tekrar.kem" >"$tekrar/$derleyici.ll"
    clang -x ir -c "$tekrar/$derleyici.ll" -o "$tekrar/$derleyici.o"
done
```

- C bootstrap `--llvm` çıkışı 0. `%C46Kayit = type { i32 }` bir kez
  tanımlanıyor. Clang çıkışı 0.
- Self-host `--llvm` çıkışı 0. Aynı IR tip tanımı iki kez çıkıyor.
  Clang çıkışı 1 ve `redefinition of type` bildiriyor.

Masaüstü deneyi, sürücü için deponun özgün modül yolunu kullanan yalıtılmış
bir kaynak kopyasıyla sürdürüldü. Üretim kaynakları aynı tek modül yolunu
kullanır.
