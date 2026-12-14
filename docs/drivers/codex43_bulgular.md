# Dalga 43 bulguları

## C43-001 — Öz derleyici piksel yazarken geçici bölge açıyor

```kemgu
işlev yaz(adres: tam64, deger: tam32) -> tam32 {
    güvensiz {
        değişken p: *tam32=adres olarak *tam32;
        *p=deger;
    }
    ver deger;
}
işlev main() -> tam32 { ver 0; }
```

`build/kemgu --check --mimari x86_64-none` ve `build/codegen --check --mimari x86_64-none` örneği kabul ediyor. Aynı mimari için `--llvm` çıktılarında `yaz` gövdelerinin ilgili satırları aşağıda.

```llvm
; C
store volatile i32 %6, ptr %5
%7 = load i32, ptr %1
ret i32 %7

; Öz
%3 = call ptr @kdl_bolge_olustur()
; ...
store volatile i32 %8, ptr %7
%9 = load i32, ptr %1
call void @kdl_bolge_serbest(ptr %3)
ret i32 %9
```

Eski çizim yolu, `pnc_satir_parcasi` içindeki döngüden bu işlevi piksel başına çağırıyordu. `term_gorunum` ve `konsol_gecmis_hucre` IR'ında da öz derleyici ek bölge çağrıları üretiyor. Görünen aralıkları birleştiren çizim, gizli piksellerin çağrılarını ortadan kaldırıyor. Geriye kalan piksel yazma ve kırpma sınırı güncelleme işlevleri geçici bölge kullanmadan çalışıyor.

Ham IR ve örnek `build/dalga43/c43-001*` altında. Aşama ölçümleri [ilerleme kaydında](codex43_ilerleme.md).

## C43-002 — Büyük ELF okumaları sonrasında çekirdek yığını büyüyordu

Tohum 43 ile karışık QEMU iş yükü, her SSH ve HTTPS istemcisi yüklemesinin ardından canlı çekirdek belleğinde artış ölçtü. Boş fiziksel çerçeveler ve bekleyen süreç sayısı sabitti. C koşumunda altı ağ aracı yüklemesi sonrasında canlı çekirdek belleği 2.827.072 bayttan 8.893.968 bayta çıktı. Öz derleyicide beş yüklemede 3.427.344 bayttan 9.953.328 bayta çıktı.

`ks_elf_aktar` içindeki ham blok okuması, ELF verisini süreç çerçevelerine kopyaladıktan sonra geçici dizileri çağıranın bölgesinde bırakıyordu. Ham aktarım artık kendi bölgesini bırakıyor. Aynı iş yükünde C ile altı yükleme 361.040 bayt, öz derleyiciyle beş yükleme 360.960 bayt canlı çekirdek belleği artışı verdi. Kalan artış için dört saatlik örnekleme ayrıca kaydediliyor.

Geçici bölgenin bırakılmasını kaldıran mutasyon QEMU'da iki derleyicide de açıldı. Canlı yığın C koşumunda iki yüklemede 3.117.104 bayt, öz derleyicide bir yüklemede 2.264.000 bayt büyüdü. Kapı her iki koşumu reddetti.

Kısa yeniden üretim komutu `make -f tests/drivers/Makefile.drivers dalga43-yuk DALGA43_SURE=120 DALGA43_ARALIK=10 DALGA43_DURAK=1`. Ham günlükler `build/dalga43/yuk-duman-5.log`, `build/dalga43/yuk-ham-gecici-3.log` ve `build/dalga43/yuk-mut.log` altında. Günlükler koşuma ait CSV yolunu bildiriyor.

## C43-003 — Uygulama oturumunda canlı masaüstü yığını artıyor

Ham ELF aktarımı düzeltildikten sonra yoğun iş yükünde öz derleyici ile 21 yazı düzenleme, 21 kopyalama ve 21 pencere açıp kapatma tamamlandığında kalıcı masaüstü bölgesindeki kullanılan alan 45.800 bayttan 1.053.720 bayta çıktı. SSH ve HTTPS 21'er kez çalıştı. Fiziksel çerçeve sayısı değişmedi. Bölge artışını tek başına açıklayan bir çağrı belirlenmedi.

Arka tamponu en çok 256 satırla sınırlamak, tam ekran masaüstünün başlangıç canlı yığınını C derleyicisinde 4.186.512 bayttan 1.524.112 bayta, öz derleyicide 4.252.128 bayttan 1.589.728 bayta indirdi. Dört saatlik koşumda kalıcı masaüstü bölgesindeki kullanılan alan C ile 2.283.640, öz derleyiciyle 2.984.936 bayta ulaştı. İlk 10 dakika çıkarıldığında canlı masaüstü yığınının eğimi sırasıyla +551.118 ve +716.370 bayt/saat. Çekirdeğin canlı yığını da sırasıyla +1.571.559 ve +1.711.317 bayt/saat arttı. Boş fiziksel çerçeveler ve örnek anındaki süreç sayısı her iki koşumda sabit kaldı.

## C43-004 — QMP okuyucusu sayfa sınırında duruyordu

Sıklaştırılmış iş yükünde kullanıcı yığınının bir bölge kaydı iki sanal sayfaya yayıldı. Dalga 42 okuyucusu tek bir 4 KiB sayfa varsaydığı için ölçümü durdurdu. Ortak okuyucu artık her parçanın sayfa tablosunu ayrı çeviriyor. Ayrı fiziksel adreslere eşlenen iki 4 KiB ve iki 2 MiB sayfa üzerinde, sınırın her iki yanından sekizer bayt okuma denetimi geçti. İlk hata günlüğü `build/dalga43/yuk-yogun.log` altında.
