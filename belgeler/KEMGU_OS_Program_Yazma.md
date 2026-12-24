# KEMGU-OS için program yazma

Önce [derleyiciyi ve QEMU'yu hazırla](KEMGU_Kurulum.md).
Aşağıdaki programlar x86_64 konuğunda çalışır. Konak programındaki
`main` yerine `kullanici_main` yaz. İlk parametre argüman sayısını,
ikincisi argüman listesinin adresini taşır. Dönüş değeri kabukta
çıkış kodu olarak görünür.

## İlk konsol programı

[ilk.kem](../test/kullanici/kilavuz/ilk.kem) bir satır yazıp
başarıyla çıkar. `kag_satir` satır sonunu ekler.

<!-- program: ilk -->
```kem
işlev kullanici_main(argc: tam64, argv: tam64) -> tam64 {
    kag_satir("Merhaba KEMGU");
    ver 0;
}
```

Depo kökünde derle. ELF dosyasını yalnız konuk çalıştırabilir.

```bash
make all
python3 tests/qemu/surec_elf.py build/ilk.elf --kaynak test/kullanici/kilavuz/ilk.kem --derleyici build/kemgu
make calistir_bm_x86_belge15
```

Son komut [kaynak dizinindeki](../test/kullanici/kilavuz/) programları
derler ve geçici USB imajının `/bin` dizinine yerleştirir. QEMU'da
`baslat ilk` komutunun `Merhaba KEMGU` yazdığını ve sıfır döndüğünü
denetler. Kendi değişikliklerini sınamak için önce
`python3 tools/kapi/program_kilavuzu.py --yaz` ile bu sayfayı güncelle.
Beklenen sonucu değiştirirsen kâhin farkı gösterir.

## Bir dosyayı stdout'a kopyalama

`argv[0]` yürütülen programın yoludur. Örnek, dosya yolunu ikinci argümandan alır. `baslat okuornek /diskler/usb0p2/notlar/günlük.txt` ile dene. Kısa okumayı işler, sıfır baytı EOF sayar ve açtığı tanımlayıcıyı kapatır.

<!-- program: okuornek -->
```kem
işlev kullanici_main(argc: tam64,argv: tam64) -> tam64 {
    eğer argc != 2 { ver 2; }
    değişken fd: tam64 = sis_ac(sis_argv(argv,1),0);
    eğer fd < 0 { ver 3; }
    değişken p: tam64 = kag_ayir(512);
    eğer p == 0 { sis_kapat(fd); ver 4; }
    değişken n: tam64 = sis_oku(fd,p,512);
    iken n > 0 {
        eğer sis_yaz(1,p,n) != n { sis_kapat(fd); ver 5; }
        n=sis_oku(fd,p,512);
    }
    sis_kapat(fd); eğer n < 0 { ver 6; } ver 0;
}
```

## Ekran ve olay

Bu örnek yeşil yazıyla bir tuş ister. Birleşik olayın ilk alanı tür, tuş olayının üçüncü veri alanı basılma durumudur. İşaretli zaman aşımı milisaniye cinsindendir. Ön plan süreci beklerken işlemci başka bir hazır sürece geçebilir.

<!-- program: olayornek -->
```kem
işlev kullanici_main(argc: tam64,argv: tam64) -> tam64 {
    değişken p: tam64 = kag_ayir(56);
    eğer p == 0 veya sis_ekran_temizle(1056832) < 0 { ver 2; }
    eğer sis_hucre(2,1,"Tuşa bas",65280,1056832) < 0 { ver 3; }
    iken doğru {
        eğer sis_olay_bekle(p,1,-1) < 0 { ver 4; }
        eğer sis_alan(p,0) == 1 ve sis_alan(p,3) != 0 { ver 0; }
    } ver 0;
}
```

## Bağlama noktaları arasında dosya aktarma

Bu örnek bir FAT32 dosyasını geçici dosya sistemine kopyalar ve orada yeniden adlandırır. İki çağrı da mutlak veya çalışma dizinine göre çözülen iki yol alır. Hedef aygıttaki yazma başarısız olursa kaynak yerinde kalır. Kaynak silinemediğinde taşıma hata döndürür ve yazılmış hedef elde kalır.

<!-- program: aktarornek -->
```kem
işlev kullanici_main(argc: tam64,argv: tam64) -> tam64 {
    eğer argc != 2 { ver 2; }
    eğer sis_kopyala(sis_argv(argv,1),"/ram/ornek.tmp") < 0 { ver 3; }
    eğer sis_tasi("/ram/ornek.tmp","/ram/ornek.txt") < 0 { ver 4; }
    ver 0;
}
```

## Ağ istemcisi ile yerel yankı isteği

`baslat yankiornek 127.0.0.1` bir ICMP soketi açar. Adresi bir DNS adıyla da verebilirsiniz. İstek kaydında sıra numarası ve milisaniye cinsinden zaman aşımı vardır. Başarılı çağrı gidiş dönüş süresini mikrosaniye cinsinden verir.

<!-- program: yankiornek -->
```kem
işlev kullanici_main(argc: tam64,argv: tam64) -> tam64 {
    eğer argc!=2 { ver 2; }
    değişken ip: tam64=kag_coz(sis_argv(argv,1));
    değişken istek: tam64=kag_ayir(16);
    eğer ip<=0 veya istek==0 { ver 1; }
    değişken fd: tam64=sis_soket(3);
    eğer fd<0 { ver 1; }
    kag_koy(istek,0,1);
    kag_koy(istek,1,1000);
    değişken sure: tam64=sis_icmp_yanki(fd,ip,istek);
    sis_kapat(fd);
    eğer sure<0 { kag_satir(tam_metin(sure)); ver 1; }
    kag_satir("Yanki alindi");
    ver 0;
}
```

## İki UDP portundan ilk hazır olanı okuma

`baslat bekleornek` 9118 ve 9119 portlarını dinler. Testte yalıtılmış sanal ağ eşi iki portu ayrı ayrı dener. Her bekleme kaydı 24 bayttır. Kayıt fd, istenen olaylar ve gerçekleşen olaylar için üç i64 alan içerir. Okuma biti 1, yazma biti 2, hata biti 4 değerindedir. Örnek beş saniye içinde gelen ilk datagramdan en çok 128 baytı standart çıktıya yazar.

<!-- program: bekleornek -->
```kem
işlev ko_datagram(a: tam64,b: tam64,p: tam64) -> tam64 {
    kag_bekleme(p,a,1);
    kag_bekleme(p+24,b,1);
    kag_satir("UDP 9118 9119 hazir");
    değişken say: tam64=sis_bekle_coklu(p,2,5000);
    eğer say==0 { kag_satir("Zaman asimi"); ver 1; }
    eğer say<0 { ver 1; }
    değişken fd: tam64=a;
    eğer (sis_alan(p,2)&1)==0 {
        eğer (sis_alan(p+24,2)&1)==0 { ver 1; }
        fd=b;
    }
    değişken n: tam64=sis_al(fd,p+48,128);
    eğer n<0 veya kag_hepsini_yaz(1,p+48,n)!=n { ver 1; }
    ver 0;
}
işlev kullanici_main(argc: tam64,argv: tam64) -> tam64 {
    değişken p: tam64=kag_ayir(176);
    eğer p==0 { ver 1; }
    değişken a: tam64=kag_dinle(9118,2,0);
    eğer a<0 { ver 1; }
    değişken b: tam64=kag_dinle(9119,2,0);
    eğer b<0 { sis_kapat(a); ver 1; }
    değişken kod: tam64=ko_datagram(a,b,p);
    sis_kapat(a);
    sis_kapat(b);
    ver kod;
}
```

## Süreci bir işlemciye bağlama

`baslat yakornek` son çevrimiçi işlemciyi seçer. Yakınlık çağrısı başarılı olduğunda süreç sonraki kullanıcı dilimini o işlemcide alır. Örnek gerçek numarayı yazdırır ve süreç için bütün işlemcileri yeniden kullanılabilir yapar. Bir işlemcili açılışta çıktı `CPU 0`, dört işlemcili açılışta `CPU 3` olur.

<!-- program: yakornek -->
```kem
işlev kullanici_main(argc: tam64,argv: tam64) -> tam64 {
    değişken adet: tam64=sis_islemci_sayisi();
    eğer adet<1 veya sis_yakinlik_ayarla(adet-1)!=0 { ver 1; }
    değişken no: tam64=sis_islemci_no();
    eğer sis_yakinlik_ayarla(-1)!=0 veya no!=adet-1 { ver 2; }
    kag_satir(metin_birlestir("CPU ",tam_metin(no)));
    ver 0;
}
```

## Pencereli program

`baslat pencere` bir pencere açar. Başlık çubuğunun altında beyaz
bir çizgi görmelisin. Bir tuşa basınca program çıkar. Program kendi
çizim alanını yönetir. Masaüstünün uygulama menüsüne kayıt gerekmez.

`pnc_ac` pencereyi masa modeline ekler. `pnc_satir` her satırın
çerçevesini çizer ve `icerik` işlevine pencereye göre satır numarasını
verir. Aynı tamponu önce ekran bilgisi, sonra tek bir piksel satırı ve
son olarak klavye olayı için kullanabilirsin. Çizim bitmeden olayı
okursan tamponun başındaki pikselleri değiştirirsin.

<!-- program: pencere -->
```kem
kullan drivers::ekran::pencere::{ Pencere, PencereMasa, pnc_masa, pnc_ac, pnc_satir };
kullan drivers::ekran::yuzey::{ yuzey_bagla, yuzey_satir_kodu, yuzey_satir_ac, yuzey_yaz };

işlev piksel(taban: tam64, x: tam32, renk: tam32) -> tam32 {
    yuzey_yaz(yuzey_satir_ac(taban), x, 0, renk);
    ver 0;
}

// Pencerenin ortasına yatay bir çizgi koy.
işlev icerik(baglam: tam64, taban: tam64, p: Pencere, y: tam32) -> tam32 {
    eğer y == p.yuk / 2 {
        değişken x: tam32 = p.x + 16;
        iken x < p.x + p.gen - 16 {
            piksel(taban, x, 0xffffff);
            x = x + 1;
        }
    }
    ver 0;
}

işlev kullanici_main(argc: tam64, argv: tam64) -> tam64 {
    değişken alan: tam64 = kag_ayir(320 * 4);
    eğer alan == 0 veya sis_ekran_bilgi(alan) < 0 { ver 1; }
    eğer sis_alan(alan, 2) < 320 veya sis_alan(alan, 3) < 200 { ver 2; }
    değişken masa: PencereMasa = pnc_masa(320, 200);
    eğer değil pnc_ac(&değişken masa, 1, 32, 24, 256, 144) { ver 3; }
    değişken satir: tam64 = yuzey_satir_kodu(yuzey_bagla(alan, 320, 320, 1, 320), 0);
    eğer satir == 0 veya sis_ekran_temizle(0) < 0 { ver 4; }
    değişken y: tam32 = 0;
    iken y < masa.yuk {
        pnc_satir(&masa, y, satir, piksel, 0, icerik);
        eğer sis_piksel_satiri(y olarak tam64, alan, 320) != 0 { ver 5; }
        y = y + 1;
    }
    iken doğru {
        eğer sis_olay_bekle(alan, 1, -1) < 0 { ver 6; }
        eğer sis_alan(alan, 0) == 1 ve sis_alan(alan, 3) != 0 { ver 0; }
    }
    ver 0;
}
```

## Hata ayıklama

Sıfırdan farklı çıkış kodunu kaynaktaki `ver` satırlarıyla eşleştir.
Argümanları, dosya yolunu ve açtığın tanımlayıcıların her dönüşte
kapatıldığını kontrol et. Çağrıların alan sıralarını ve hata kodlarını
[sistem çağrıları tablosunda](KEMGU_OS_Syscall_ABI.md) bulabilirsin.
