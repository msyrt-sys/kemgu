# Dalga 39 bulguları

## Şifreleme kapıları

- NIST CAVP ECDSA doğrulama verisi yerel makinede bulunmadı. Bölüm 3 kapısı, sabit RFC 6979 imzası ve konak OpenSSL sonuçlarıyla çalışır.
- SHA-384 yeni stdlib dosyasındadır. SHA-512 sıkıştırma adımlarını paylaşmak için mevcut stdlib uygulamasında değişiklik gerekirdi. Dalga kapsamı mevcut stdlib dosyalarını açık kusur düzeltmeleriyle sınırlıyor.

## C39-001 — Karışık tamsayı tipli karşılaştırma tanısı

```kemgu
sabit SINIR: tam32 = 524288;
işlev denetle(boy: tam64) -> mantıksal { ver boy>SINIR; }
işlev main() -> tam32 { eğer denetle(1) { ver 1; } ver 0; }
```

`build/kemgu --check` satır 2'de T001 bildirdi. `build/codegen --check` aynı üç satır için `OK` verdi. Güven deposu sınır karşılaştırması `SINIR olarak tam64` biçimini kullanır.
