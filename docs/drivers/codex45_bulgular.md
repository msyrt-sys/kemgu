# Dalga 45 bulguları

## C45-001 — Öz derleyicide modüller arası aynı ad farklı ariteye bağlanıyor

C derleyicisi modül içindeki özel işlevi seçiyor. Öz derleyici, aynı adı taşıyan ve yalnız tipi üzerinden kullanılan başka bir modülün genel işlevini hesaba katarak geçerli çağrıya `T010 3 52` veriyor. İlk ara takımın Düzenle derlemesinde renk tarayıcısının özel `du_sozcuk(b)` çağrısı bu biçime denk geldi. Yeni tampon işlevi `du_imlec_sozcugu` adıyla bağlandı.

Aşağıdaki üç kaynağı `build/dalga45/c45001` altında kaydedin.

`a.kem`
```kemgu
genel yapı Tampon { genel deger: tam32; }
genel işlev sozcuk(t: &Tampon,b: tam32) -> tam32 { ver t.deger+b; }
```

`b.kem`
```kemgu
kullan build::dalga45::c45001::a::{ Tampon };
işlev sozcuk(a: tam32) -> tam32 { ver a+1; }
genel işlev boya(t: &Tampon) -> tam32 { ver sozcuk(t.deger); }
```

`main.kem`
```kemgu
kullan build::dalga45::c45001::a::{ Tampon };
kullan build::dalga45::c45001::b::{ boya };
işlev main() -> tam32 { değişken t: Tampon=Tampon {deger:41}; ver boya(&t); }
```

`build/kemgu --llvm build/dalga45/c45001/main.kem` çıkış 0 ile IR üretti. `build/codegen --llvm build/dalga45/c45001/main.kem` çıkış 1 ile `T010 3 52` verdi. Genel işlev farklı ad aldığında iki derleyici de IR üretti ve iki program da 42 ile çıktı.

## C45-002 — Alt süreç yükünde çekirdeğin canlı yığını büyüyor

Dalga 43'ün dört saatlik yükünde çekirdek canlı yığını C ve öz derleyicide sırasıyla 1.571.559 ve 1.711.317 bayt/saat arttı. Dalga 45'in kısa yerel tekrarında QMP örnekleri çalışma sonunda yalnız masaüstü sürecini ve sabit boş fiziksel çerçeve sayısını gösterdi. Yığındaki canlı bayt sayısı ise SSH veya HTTPS istemcisi sonlandığında bazı turlarda 65.584 bayt arttı. Örneğin öz derleyicide 49,966–53,646 saniye arasında tek SSH turunda canlı çekirdek yığını 2.410.992'den 2.476.576 bayta çıktı, çekirdeğin kalıcı bölgesinin kullanımı 1.290.192 baytta kaldı.

Ölçüm `kem_bump - __heap_start` farkından `kem_bos` serbest listesindeki blokları çıkarıyor. Artış `kem_heap` üzerinden görülebiliyor, ancak bu ölçüm tutulan bloğun çağrı yerini belirlemiyor. Disk ve ağ etkinliği, kendi QEMU imajları ve yerel SSH/HTTPS eşleri ile tekrarlandı. Kısa ayırıcı günlüğü `build/dalga45/06-ayir-vt.csv`. Dört saatlik koşum için `make -f tests/drivers/Makefile.drivers dalga45-bellek`.

Dalga 45'in dört saatlik tekrarında çekirdek canlı yığın eğimi C'de 1.527.048,8, öz derleyicide 1.535.335,1 bayt/saat çıktı. İlk 10 dakikadan sonra çekirdeğin kalıcı bölgesi C'de 1.281.352, öz derleyicide 1.287.872 baytta sabit kaldı. Her örnekte bir masaüstü süreci var ve boş fiziksel çerçeve sayısı sabit. Bu koşumda bellek sınırlarını karşılayan masaüstü bölgesi ölçümleri ayrı tutuldu. Ham günlük `build/dalga45/06-bellek-uzun.log`.

## C45-003 — Öz derleyicide negatif sabitin 64 bit küresele yazılması

`build/dalga45/c45003/main.kem` içeriği

```kemgu
küresel değişken sonuc: tam64 = 0;
işlev main() -> tam32 {
    güvensiz {
        sonuc=-5;
        eğer sonuc== -5 { ver 42; }
    }
    ver 1;
}
```

C ve öz derleyicide `--llvm` çıkışı 0. C derleyicisinin IR dosyası `clang -x ir -c` ile çıkış 0 verdi. Öz derleyicinin IR dosyasında `store i64 %2, ptr @sonuc` satırı, `%2` değerinin türü `i32` olduğu için çıkış 1 verdi. Müzik sürücüsünün hata kodları `tam32` alanında saklanıyor ve sistem çağrısının dönüşünde `tam64` değerine dönüştürülüyor.

## C45-004 — x86 kullanıcı ELF'i metin eşitliği yardımcısını bulamıyor

`build/dalga45/c45004/main.kem` içeriği

```kemgu
işlev kullanici_main(argc: tam64,argv: tam64) -> tam64 {
    eğer argc>1 ve sis_argv(argv,1)=="a" { ver 42; }
    ver 0;
}
```

Normal kullanıcı ELF'i derleme yolu `tests/qemu/surec_elf.py` ile C ve öz derleyicide IR ve nesne üretti. İki koşumda da `ld.lld` çıkış 1 ile `undefined symbol: kdl_metin_esit` bildirdi. Bilimsel işlev adları, girdi içindeki baytlarla karşılaştırılıyor. İki koşumun ham tanısı `build/dalga45/c45004/karsilastirma.log`.

## C45-005 — Öz derleyicide işaretçi alanına boş dizi ataması

`build/dalga45/c45005/main.kem` içeriği

```kemgu
yapı Pencere {
    genel ad: Dizi<tam32>;
}

işlev main() -> tam32 {
    değişken dizi: Dizi<tam32> = [1];
    değişken pencere: Pencere = Pencere {ad:dizi};
    güvensiz {
        değişken p: *Pencere = (&değişken pencere) olarak *Pencere;
        (*p).ad=[];
    }
    ver dizi_boyut(pencere.ad);
}
```

C derleyicisinde `--llvm` çıkış 0. Öz derleyicide çıkış 1 ve `T014 10 17` tanısı var. Boş dizi `Dizi<tam32>` türü belirtilen yerel değişkene alındığında iki derleyici de IR üretti. Uygulama yuvası başlığını yenilerken bu biçim kullanılıyor. Ham çıktılar `build/dalga45/c45005/` altında.
