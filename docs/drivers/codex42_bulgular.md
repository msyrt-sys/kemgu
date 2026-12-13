# Dalga 42 bulguları

## C42-001 — Sonuç içindeki eksi sabitinin genişliği

```kemgu
işlev durum() -> sonuç<tam64,metin> {
    ver tamam(-1);
}
işlev main() -> tam32 {
    eşleş durum() { hata(e)=>{ ver 1; } tamam(v)=>{ eğer v == -1 { ver 0; } } }
    ver 2;
}
```

- `build/kemgu --check build/dalga42/c42-001.kem` çıkış 1, satır 2 için `T020` ve dönüş tipi uyuşmazlığı.
- `build/codegen --check build/dalga42/c42-001.kem` çıkış 0, `OK`.
- Açılış kodu `tam64` olarak tanımlanmış bir yerel değeri `tamam` içine alır. Ham çıktılar `build/dalga42/c42-001-c.log` ve `build/dalga42/c42-001-self.log` altında.
