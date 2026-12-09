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
