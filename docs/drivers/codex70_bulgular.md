# Dalga 70 bulguları

- İlk incelemede 2307d043 tabanlı origin/main ve 93e31631 içinde Gizli Hat
  yoktu. Dalga 66 PR #496 açıktı. Başvuru metni ve Hibrit.java yerel
  origin/codex/dalga66 üzerinden okundu.
- JDK 25.0.5.1 özel anahtarları PKCS#8 içinde tohum olarak dışa aktarıyor.
  ML-KEM-768 için toplam 86, ML-DSA-65 için 54 bayt ölçüldü.
- Eski test-drivers toplu hedefi görevin yasakladığı e1000e, igb,
  RTL8139 ve eski yük deneylerini içeriyor. Dalga kapısı ayrı çalışıyor.

## C70-001 — rho parametresi

```kemgu
işlev ilk(rho: Dizi<dtam8>) -> tam32 { ver dizi_boyut(rho); }
işlev main() -> tam32 {
    değişken b: Dizi<dtam8> = [];
    ver ilk(b);
}
```

`build/{kemgu,codegen} --check build/c70.kem` ikisi de başarılı.
`--llvm` çıktısı `clang -x ir -c` ile derlenince C rc 1
(`redefinition of argument '%rho'`), self rc 0. Parametreye
`matris_tohumu` adı verildi. Derleyiciler değiştirilmedi.
