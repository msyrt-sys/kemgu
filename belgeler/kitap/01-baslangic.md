# İlk program

Aşağıdaki metni UTF-8 olarak `build/merhaba.kem` dosyasına kaydet.
`main` programın giriş noktasıdır. `yazdir_metin` bir satır yazar.
`ver 0;` işletim sistemine başarı bildirir.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    yazdir_metin("Merhaba");
    ver 0;
}
```
```cikti
Merhaba
```
