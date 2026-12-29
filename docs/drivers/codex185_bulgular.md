# Dalga 185 · ARM64 kitaplık ölçümleri

## 1. İşlemci ve dil sınırı

`make -f Makefile -f tests/drivers/mk/185-hiz.mk calistir_hiz185` hem
sayaçlı hem yalın programı çalıştırır. `llvm-objdump -d --disassemble-symbols=serit185`
yalın clang -O3 ikilisinde iki `ldr q`, `dup`, `mul`, `cmgt`, `and`, `add`,
`addv`, `sminv`, `smaxv` ve `str q` gösterdi. Seçim burada maskelenmiş
çarpıma dönüştü. Üç sınır dalı ve panik çağrısı kaldı. Bir görev kanaldan
sonucu aldı. Bir başlatma ve bir birleştirme sayıldı. Çıktı -17, 7, 2, -11, 3.

Aşağıdaki bağımsız gövdelere `işlev main() -> tam32 { ver 0; }` ekleyip
`build/kemgu --check build/deney.kem` ile sınadım. Her biri 1 döndü.
Bunlar hızlandırmada karşılaşılan mevcut kısıtlar.

**C185-001** · Şeritleri topluca işaret genişletme dönüşümü E002 verdi.

```kem
işlev gen(v: vektör<tam32, 4>) -> vektör<tam64, 4> { ver v olarak vektör<tam64, 4>; }
```

**C185-002** · Doğrudan şerit permütasyonu için denenen ad T002 verdi.

```kem
işlev kar(v: vektör<tam32, 4>) -> vektör<tam32, 4> { ver vektor_karistir(v, 1, 0, 3, 2); }
```

**C185-003** · Dizi salt okunsa da göreve taşınınca ikinci okuyucu L002 alıyor.

```kem
işlev oku(a: Dizi<tam32>) -> tam32 { ver a[0]; }
işlev hesap(a: Dizi<tam32>) -> tam32 {
    eşleş görev_başlat(|| oku(a)) {
        tamam(g) => { değişken b = oku(a); ver b + görev_birleştir(g); }
        hata(_) => { ver oku(a); }
    }
}
```
