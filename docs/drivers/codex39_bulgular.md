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

## 15 — HTTPS aktarım ölçümü

Her hücre 8.388.608 açık gövde baytı aldı. OpenSSL her bağlantı noktasında
yalnız bir şifre takımına izin verdi. x86_64 TCG'de komut süresi FAT32'ye
yazmayı, ARM64 KVM'de konuk süresi bellek gövdesine yazmayı içerir. Bu süreler
farklı sanallaştırma kipleri ve çıktı yolları kullandığından mimariler arası
hız karşılaştırması için kullanılamaz. x86_64 öz derleyici ölçümü sırasında
mutasyon konuğu da çalışıyordu.

| Mimari | Derleyici | Şifre takımı | Süre (sn) | MiB/sn | Ağ (%) | AEAD (%) | TLS kopyası (%) |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| x86_64 | kemgu | AES_128_GCM | 13.123 | 0.610 | 11.8 | 74.9 | 5.2 |
| x86_64 | kemgu | CHACHA20_POLY1305 | 13.649 | 0.586 | 11.8 | 75.6 | 5.1 |
| x86_64 | codegen | AES_128_GCM | 74.403 | 0.108 | 9.6 | 82.4 | 5.2 |
| x86_64 | codegen | CHACHA20_POLY1305 | 48.101 | 0.166 | 15.2 | 72.4 | 8.1 |
| arm64 | kemgu | AES_128_GCM | 2.313 | 3.459 | 19.5 | 75.5 | 1.8 |
| arm64 | kemgu | CHACHA20_POLY1305 | 0.821 | 9.741 | 30.2 | 56.2 | 5.1 |
| arm64 | codegen | AES_128_GCM | 6.651 | 1.203 | 13.3 | 78.4 | 3.3 |
| arm64 | codegen | CHACHA20_POLY1305 | 3.323 | 2.408 | 31.7 | 51.7 | 6.5 |

AEAD açma, kayıt doğrulaması ve iç kayıt ayrıştırması sekiz hücrede
ölçülen en uzun aşamaydı (%51,7–82,4). OS ve HTTP işi kalan süreye dahildir.

Konak deseninin SHA-256 değeri `f0a31680e13bdbe466b4bafbc68bfa7c6cd9edb8be38cc0957bdf29cef32e108`.
x86_64 FAT dosyalarının özetleri eşleşti. ARM64 konuk gövdesinin her baytını
desenle karşılaştırdı. Ham süreler `build/dalga39_bolum15.log` dosyasındadır.

## C39-002 — İçe aktarılan ARM64 sayaç modülü

`arm_sayac.kem`:

```kemgu
genel çıplak işlev sayac() -> tam64 {
    değişken v: tam64=0;
    güvensiz { satıriçi_asm { mimari:arm64 şablon:r#"isb
mrs $0, cntvct_el0"# çıktı("=r",&v) bozulan("~{memory}") } }
    ver v;
}
```

`arm_sayac_giris.kem`:

```kemgu
kullan build::dalga39_tani::arm_sayac::{ sayac };
işlev main() -> tam32 { ver sayac() olarak tam32; }
```

`build/kemgu --llvm --mimari arm64 build/dalga39_tani/arm_sayac_giris.kem`
IR üretti (çıkış 0). Eşdeğer `build/codegen` çağrısı `AS001 3 17`
bildirdi (çıkış 1). Ölçüm konuğu mimariye ait sayaç işlevini TLS test
modülüne taşıyıcı alanı üzerinden veriyor.

## C39-004 — ARM64 `sabitsüre<mantıksal>` dönüş ABI’si

```kemgu
işlev sifir_mi(x: sabitsüre<dtam32>) -> sabitsüre<mantıksal> {
    ver x==sabitsüre_olustur(0 olarak dtam32);
}
işlev main() -> tam32 {
    eğer ifşa(sifir_mi(sabitsüre_olustur(0 olarak dtam32))) { ver 0; }
    ver 1;
}
```

`--llvm --mimari arm64` ile C `define i1 @sifir_mi`, öz derleyici
`define i32 @sifir_mi` üretti. Aynı fark birleşik ARM imajına giren üç
ChaCha20-Poly1305 işlevinde görüldü. Teslim koşumunda
`calistir_baremetal_diff` farkı yakaladı.

ChaCha20-Poly1305 aritmetiği ve etiket denetimi, sabit genişlikli dönüşleri
olan ortak çekirdekte çalışır. TLS bu çekirdeği çağırır. Eski şifreleme API'si
aynı imzalarla aritmetiği ortak çekirdeğe iletir. Birleşik stdlib testlerinin
çağırdığı yardımcılar da bu giriş noktalarından erişilebilir.

## C39-003 — Kesilip kopyalanan dinamik dizide işaretsiz TLS baytı

```kemgu
kullan drivers::ag::tls_bayt::{ tls_okur,tls_sayi,tls_kes };
işlev main() -> tam32 {
    değişken b: Dizi<dtam8> = [0,208];
    değişken o: TlsOkur = tls_okur(b,0,2);
    değişken m: Dizi<dtam8> = tls_kes(&değişken o,2);
    o=tls_okur(m,0,2);
    eğer tls_sayi(&değişken o,2)==208 { ver 0; }
    ver 1;
}
```

`bash otomasyon/chatgpt/dogrula.sh build/dalga39_tani/tls_bayt.kem` C
çalıştırmasını geçti. Öz derleyiciyle `HATA[self çalıştır] ... exit=1`
görüldü. TLS ağ okuyucusu her baytı genişlettikten sonra `&255` ile
sınırlar. Bu değişiklik OpenSSL'in 208 baytlık biletini iki derleyicide de
işler.
Örnek, `main` üzerindeki D-951 ile birleştirmeden sonra eski okuyucuyla da
iki derleyicide geçti. Okuyucudaki maske ağ baytının genişliğini açıkça belirtir.
