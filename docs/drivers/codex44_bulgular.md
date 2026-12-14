# Dalga 44 bulguları

## HDA RIRB eşik bildirimi

QEMU 8.2.2'de RIRB yanıt eşiği 1 iken ikinci CORB komutu, ilk yanıt bildirimi temizlenene kadar ilerlemedi. İlk ölçümde sırasıyla CORBWP 2 ve RIRBWP 1 okundu. RIRB yanıt bildirimi etkinleştirilip her tüketilen yanıtta W1C ile temizlenince komutlar ilerledi. Denetleyicinin genel kesme maskesi keşif sırasında kapalı kalır. [QEMU 8.2.2 HDA modeli](https://github.com/qemu/qemu/blob/v8.2.2/hw/audio/intel-hda.c)

Bayt dizisi halinde QMP `pmemsave` okuması aynı 32 bit sınırındaki farklı HDA kayıtlarını ayrı ayrı okumadı. Kâhin MMIO kayıtlarını doğru erişim genişliğiyle `xp`, konuk RAM'inde duran DMA halkalarını `pmemsave` ile okur.

## HDA kayıt kesmelerinin birikmesi

İlk paralel QEMU regresyonunda HDA kesmeleri birikti. Dört yuvalı kayıt halkası tekil ölçümü geçti, sürücü takımındaki yükte taştı. Kayıt artık istenen süre için bir DMA tanımlayıcısı, kesme işlenene kadar kullanılmak üzere ikinci bir tanımlayıcı ayırıyor. Çekirdek akışı durdurup DMA konumunu doğruladığında kaydı kopyalıyor. Paralel ölçüm ve üç tekil tekrar iki derleyicide de 9.600 stereo çerçeveyi birebir doğruladı. Günlükler `build/dalga44/son-driverlar-ilk.log`, `kayit-sonlu-paralel.log` ve `kayit-sonlu-tek1.log`–`kayit-sonlu-tek3.log` altında.

## QEMU S3 uyanışında aygıt ve oturum durumu

QEMU q35 uyanışta işlemciyi ve aygıtları sıfırlar. OVMF düşük bellekteki FACS uyanış vektörüne döner. KEMGU bu vektörden EFI açılışına geçer, GOP, NIC ve xHCI'yi yeniden kurar ve diske kaydedilen pencere yerleşimini yükler. Bellekte çalışan süreçler ve kaydedilmemiş belgeler geri gelmez. Bu yol QEMU TCG ile sınırlandırıldı. [QEMU 8.2.2 PC modeli](https://github.com/qemu/qemu/blob/v8.2.2/hw/i386/pc.c) [EDK II S3 uyanış aktarımı](https://github.com/tianocore/edk2/blob/master/UefiCpuPkg/Universal/Acpi/S3Resume2Pei/S3Resume.c)

## USB çıkarma sayacı ve ses göstergesi

Çıkarma sayacının 48. biti, masaüstünün aynı sözcüğe yazdığı ses düzeyinin ilk bitiyle çakışıyordu. Durum ve ses ayarı çiziciye ayrı değerler olarak veriliyor. Sınır kâhini sayaç 7 ile başlayan test çekirdeğine tek güvenli çıkarma uygular. Bu yolla taşıma olayı ses çizimini değiştirmeden 8'e ulaşır. Ardışık USB takma denemelerinde QMP aygıt eklemeyi kabul ettiği halde konuk bağlantı sayacı bazı denemelerde 2 veya 3'te kaldı. QMP kayıtları ve konuk günlükleri `build/dalga44/usb-ses-sayac.log` ve `usb-ses-port.log` altında.

## ARM virt PSCI yokluk fikstürü

QEMU 8.2.2 virt açılışı, verilen DTB'deki `/psci` düğümünü kendi düğümüyle değiştiriyor. Düzenlenen DTB bu yüzden ilk denemede SYSTEM_OFF çağrısını engellemedi. Yokluk kâhini ikinci koşumda yalnız kapatma yoluna boş DTB adresi veren bir test çekirdeği kullandı. Olumlu kapı QEMU'nun verdiği DTB ve gerçek PSCI çağrısıyla çalıştı. [QEMU 8.2.2 DTB yükleme kodu](https://github.com/qemu/qemu/blob/v8.2.2/hw/arm/boot.c)
