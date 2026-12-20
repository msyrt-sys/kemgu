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

## Deney koşulları

- ARM64 QEMU virt üzerinde PL011 konsol ve 00:03.0 konumunda
  pci-serial-2x kartı, x86_64 üzerinde COM1 konsol ve COM2 telsiz
  kullanıldı. Deneyde fiziksel Pi, radyo ve uçuş denetleyicisi yok.
  57600 bit/sn maliyeti 8N1 hesabıdır. Soket zamanlaması gerçek
  telsizin kapasite veya gecikme garantisi sağlamaz.
- İki kipin sıra davranışı Dalga 66 ile aynıdır. PSK deneyi kayıpları
  atlayabilir. OTP'de imleçler ayrışırsa yeni bir defter çifti gerekir.
  İmza saat denetimi için konuk saatleri UTC olmalıdır.
- Dosya içeriğini okuyan Python FAT kâhini kısa dizin adını GIZLI
  biçiminde bekliyor. Başlangıçtaki KeyError bu katmandaydı.
- Dalga 67 ve 66 aynı sürücü haritası yolunu iki farklı satırda
  eşlediğinden Git'in otomatik birleşimi seçici tarafından reddedildi.
  Her iki kapıyı içeren satır korundu. `calistir_kapi_secici` ve
  `calistir_kapi_yuzey` geçti. 2107 KEMGU dosyası kapsandı.
- Genel `test-drivers` hedefi görevde dışlanan SSH kimliği üreten
  eski hedefleri de çağırır. Bu nedenle özel sürücü kapısı
  `make -f tests/drivers/Makefile.drivers test-dalga69` kullanıldı.
