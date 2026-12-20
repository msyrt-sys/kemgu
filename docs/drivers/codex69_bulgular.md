# Dalga 69 bulguları

## C69-001 · İç içe dizinin indeksi

Aşağıdaki dosya için `bash otomasyon/chatgpt/dogrula.sh build/d69/mini.kem`
C denetimi ve çalıştırma rc=0, öz denetim OK, öz LLVM bağlama adımı
`defined with type 'i8' but expected 'i32'` (kdl_dizi_al_ptr).
Testte döngü dizisini açıkça Dizi<tam32> bildirince iki yol da geçti.

```kemgu
işlev main() -> tam32 {
    değişken p: Dizi<Dizi<dtam8>> =[];
    değişken i: tam32=0;
    iken i<2 {
        değişken y: Dizi<dtam8> =dizi_olustur(1);
        dizi_ekle(p,y);
        i=i+1;
    }
    için j: [1,0] {
        değişken h: Dizi<dtam8> =p[j];
        eğer dizi_boyut(h)!=0 { ver 1; }
    }
    ver 0;
}
```
