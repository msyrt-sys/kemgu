# Dalga 21 ölçümleri

## Taban

2026-12-02T17:31:57+03:00 tarihinde temiz 39b59f2c üzerinde önce `make -j10`, sonra `make -j10 --output-sync=target test_tumu_olcum` yürütüldü. Takım çıkış kodu 2.

```text
=== ZAMAN RAPORU: duvar saati 27 dk 21 sn · 225 kapı · kapı toplamı 4 sa 05 dk 27 sn · derleme/diğer 00 dk 36 sn ===
       08 dk 27 sn  %30.9  calistir_bm_x86_ag_saglamlik_self_aktarim
       07 dk 35 sn  %27.7  calistir_bm_x86_cok_surec_cocuk  ⚠ BÜTÇE (455.223 sn > 408 sn)
       07 dk 09 sn  %26.1  calistir_bm_x86_ekran_fare
       06 dk 44 sn  %24.6  calistir_bm_x86_dosyalar
       06 dk 33 sn  %23.9  calistir_kem_os_pc_matris_gpt  🔴
       06 dk 32 sn  %23.9  calistir_kem_os_pc_matris_mbr
       06 dk 17 sn  %23.0  calistir_bm_x86_tftp_teshis
       06 dk 05 sn  %22.2  calistir_bm_x86_kaynak_editor
       05 dk 47 sn  %21.2  calistir_bm_x86_ps2_irq_self
       05 dk 46 sn  %21.1  calistir_bm_x86_kaynak_cocuk
       05 dk 39 sn  %20.7  calistir_bm_x86_v1_tam
       05 dk 25 sn  %19.8  calistir_bm_x86_klavye16
       05 dk 18 sn  %19.4  calistir_bm_x86_duzenle
       05 dk 16 sn  %19.2  calistir_bm_x86_tcp_kayip
       05 dk 13 sn  %19.1  calistir_bm_x86_apic
       01 dk 58 sn  % 7.2  calistir_bm_x86_disk_hata  ⚠ BÜTÇE (118.175 sn > 102 sn)
       01 dk 38 sn  % 6.0  calistir_bm_x86_smp_tlb  🔴
       01 dk 34 sn  % 5.7  calistir_bm_x86_pci16  ⚠ BÜTÇE (94.054 sn > 84 sn)
       01 dk 18 sn  % 4.8  calistir_bm_x86_ag_pc  🔴
       00 dk 10 sn  % 0.6  calistir_gorev_rho  bütçe yok
       00 dk 01 sn  % 0.0  calistir_kapi_yuzey  bütçe yok
       00 dk 00 sn  % 0.0  calistir_smp_mcs_test_arm  bütçe yok
       00 dk 00 sn  % 0.0  calistir_kapi_kayit  bütçe yok
  başarısız: calistir_bm_x86_ag_pc calistir_bm_x86_smp_tlb calistir_kem_os_pc_matris_gpt
  disk: build 4.1G · boş 148 GiB
Disk build: önce 2887680 B, sonra 4322979840 B, büyüme +4320092160 B
Geçici dizin: önce 0, sonra 5, yeni 5
  yeni: build/nic.XwvamJ
  yeni: build/surec.483tjG
  yeni: build/surec.ofGKYJ
  yeni: build/surec_gunluk.Fkbyiy
  yeni: build/surec_gunluk.j71vuT
```

Temiz tabandaki ağ matrisinin 4 numaralı hücresinde (`usb-net`, SATA, 512 MiB) `paket guncelle` komutu 0 ile çıktı. Aynı komut sırasında seri günlükte `KABUK HATA ahci MSI zaman asimi; yoklama` görüldüğü için kapı 1 ile çıktı. Aynı kod üzerinde `make calistir_bm_x86_ag_pc` tekrarı sekiz hücreyle geçti. İlk aşımın zamanlama kökü ölçülemedi.

İlk koşumda başarısız olan hedefler: `calistir_bm_x86_ag_pc`, `calistir_kem_os_pc_matris_gpt`, `calistir_bm_x86_smp_tlb`.

GPT matrisinin SATA/PS2 hücresinde beklenen komut metnindeki `yazilabilir` framebuffer kaydında `yazilabillir` oldu. Aynı matrisin bir başka turunda oluşturulması beklenen dosya bulunamadı. SMP TLB kapısında testin kullanıcı programı çıktı verirken seri bekleyici henüz tamamlanmamış komutu değerlendirdi. Ürün koduna bu alanlarda değişiklik yapılmadan ayrı koşulan `calistir_bm_x86_smp_tlb` ve `calistir_kem_os_pc_matris_gpt` hedefleri 0 ile çıktı.

## Bölüm 1 — Gerçek cihazdaki asenkron olay

Kaynak `belgeler/donanim/hp_x360_11/acilis_tani9.txt`. Tür 32, yuva 2, uç 1, kod 27 komut tamamlanmasından önce geldi. İki derleyicinin iki kayıtlı izinde 3’er enjeksiyon uygulandı. İki aktarım örneğinde yabancı sayacı 1, port olayında 0. Her ek olayın iki DMA okuması ve sonraki ERDP yazısı izde karşılaştırıldı. İlk koddaki atlama koşulunun tek örneği kapatıldı.

```text
CHATGPT_DOGRULA OK tests/drivers/usb/d21_asli.kem
HATA[C çalıştır] tests/drivers/usb/xhci_qemu_model_test.kem exit=11
xhci olay kimligi tur=32 yuva=2 uc=1 kod=27 bekl tur=33 yuva=2
```

## Bölüm 2 — Sekiz xHCI olay türünü ayırt et

xHCI olay dağıtıcısında 32–39 türleri iki kayıtlı izde sınandı. Tür 37 kod 21 ayrıntılı hata üretti. Aynı olayı tüketip atlayan sabotajda test 37 ile çıktı.
HATA[C çalıştır] tests/drivers/usb/xhci_qemu_model_test.kem exit=37

## Bölüm 3 — Kök port bağlantısını ölçerek bekle

Kök portlar ortak saatle örneklendi. USB2 için 100 ms kesintisiz CCS, USB3 için U0 beklendi. 150 ms’de bağlanan aygıt 250 ms’de hazır oldu. Yoklama beklemesi kaldırılınca geç aygıt bulunamadı. Tarama, kayıtlı xHCI izini korumak için kabuk yürütücüsünde çalışıyor.
build/d21/3/sonra.log:ACILIS_MEDYAN host=472.4 konuk=468.9 esik=650.0 cekisme=3
build/d21/3/sonra.log:ACILIS_MEDYAN host=596.8 konuk=593.2 esik=650.0 cekisme=3
build/d21/3/once.log:ACILIS_MEDYAN host=318.8 konuk=315.4 esik=650.0 cekisme=3
build/d21/3/once.log:ACILIS_MEDYAN host=447.5 konuk=442.0 esik=650.0 cekisme=3
HATA[C çalıştır] tests/drivers/usb/xhci_port_bekleme_test.kem exit=1

## Bölüm 4 — USB uçlarının halkalarını ve HID arayüzlerini ayrı kullan

Aynı aygıttaki altı ucun DCI ve DMA adresleri bağımsız sınandı. BOT/ECM yerleşimi korundu. HID beklemeleri arayüz protokolünü kullanıyor. İki IN halkasını aynı adrese yöneltmek kapıyı kırdı. QEMU’da hub arkasında CCID ve ses aygıtları takılıyken klavyeden önyükleme diski okundu.
HATA[C çalıştır] tests/drivers/usb/xhci_cok_uc_test.kem exit=1
İlk denemede OVMF hub arkasındaki GPT ESP'yi FS0 olarak eşledi, fakat iç kabuğa döndü. Yalnız hub açılışı fikstürüne STARTUP.NSH eklendi. Betik aynı ESP'deki EFI dosyasını çalıştırdı. Konuk aygıt yolunu usb0p1 olarak doğruladı. QMP aygıt bağlamlarında CCID'nin iki IN halkası farklıydı.

## Bölüm 5 — On USB donanım bileşimini gerçek QEMU ile sına

İki xHCI denetleyicisinde on USB topolojisi her iki derleyiciyle çalıştı. Her hücrede klavye girdisi ve önyükleme bölümü doğrulandı. CCID tanımlayıcısının HID sanılması ve iki IN halkasının çakışması ayrı ayrı yakalandı. Ara tam takım kırmızı döndü. Ayrı koşumlar ve kök nedenler bulgulara işlendi.
USB_MATRIS 1 nec-usb-xhci derinlik=2 kok_depo=1 usb-ccid usb-mouse 6.06 sn
USB_MATRIS 0 qemu-xhci derinlik=1 kok_depo=0 usb-ccid usb-audio 10.89 sn
USB_MATRIS 2 qemu-xhci derinlik=2 kok_depo=1 usb-tablet usb-serial 5.97 sn
USB_MATRIS 3 nec-usb-xhci derinlik=1 kok_depo=1 usb-wacom-tablet usb-audio 6.23 sn
USB_MATRIS 4 qemu-xhci derinlik=1 kok_depo=0 usb-mtp usb-mouse 10.94 sn
USB_MATRIS 5 nec-usb-xhci derinlik=2 kok_depo=1 usb-net usb-serial 6.40 sn
USB_MATRIS 6 nec-usb-xhci derinlik=1 kok_depo=0 usb-tablet usb-ccid 11.16 sn
USB_MATRIS 7 qemu-xhci derinlik=1 kok_depo=0 usb-wacom-tablet usb-mtp 10.86 sn
USB_MATRIS 8 nec-usb-xhci derinlik=1 kok_depo=1 usb-mouse usb-serial 6.04 sn
USB_MATRIS 9 qemu-xhci derinlik=1 kok_depo=1 usb-net usb-audio 5.98 sn
USB_MATRIS 1 nec-usb-xhci derinlik=2 kok_depo=1 usb-ccid usb-mouse 6.40 sn
USB_MATRIS 0 qemu-xhci derinlik=1 kok_depo=0 usb-ccid usb-audio 11.39 sn
USB_MATRIS 2 qemu-xhci derinlik=2 kok_depo=1 usb-tablet usb-serial 6.23 sn
USB_MATRIS 3 nec-usb-xhci derinlik=1 kok_depo=1 usb-wacom-tablet usb-audio 6.40 sn
USB_MATRIS 4 qemu-xhci derinlik=1 kok_depo=0 usb-mtp usb-mouse 12.16 sn
USB_MATRIS 5 nec-usb-xhci derinlik=2 kok_depo=1 usb-net usb-serial 6.92 sn
USB_MATRIS 7 qemu-xhci derinlik=1 kok_depo=0 usb-wacom-tablet usb-mtp 11.20 sn
USB_MATRIS 6 nec-usb-xhci derinlik=1 kok_depo=0 usb-tablet usb-ccid 11.29 sn
USB_MATRIS 9 qemu-xhci derinlik=1 kok_depo=1 usb-net usb-audio 5.83 sn
USB_MATRIS 8 nec-usb-xhci derinlik=1 kok_depo=1 usb-mouse usb-serial 5.86 sn
calistir_arm_smp.tek.rc = 0
calistir_arm_zaman_orani.tek.rc = 0
calistir_bm_x86_ag_iki.tek.rc = 0
calistir_bm_x86_ag_pc.tek.rc = 0
calistir_bm_x86_disk.tek.rc = 0
calistir_bm_x86_dosyalar.tek.rc = 0
calistir_bm_x86_kaynak_editor.tek.rc = 0
calistir_bm_x86_klavye16.tek.rc = 0
calistir_bm_x86_msi.tek.rc = 0
calistir_bm_x86_smp_surec_boru.tek.rc = 0
calistir_bm_x86_smp_surec_dosyalar.tek.rc = 0
calistir_bm_x86_smp_surec_hesap.tek.rc = 0
calistir_bm_x86_usb_ag.tek.rc = 0
calistir_kem_os_pc_matris_gpt.tek.rc = 0
calistir_kem_os_pc_matris_mbr.tek.rc = 0
calistir_x86_usb_matris.tek.rc = 0

QEMU PenPartner pcap kaydında VID:PID 056a:0000, arayüz 03/01/02 idi. SET_PROTOCOL(boot) isteği 21 0b sıfır değerinde STALL verdi (TRB yuva=4, uç=1, kod=6). Bu kaleme göreli fare için SET_PROTOCOL gönderilmesi engellendi. İzokron ses ve kalem takılı kalırken USB klavyeden pwd çalıştı. İki kat hub arkasında OVMF bu diskle “No mapping found” bildirdi. İki kat hub hücrelerinde klavye alt hub'da ve depo kökteydi; tek kat hücrelerde hub arkasından da önyükleme doğrulandı.

İlk ara takımda TCP kapısının ekran aynası “ag tcp olcekk kapat” gösterdi. Konak tarafındaki iki QMP çağrısı arasında tuş tekrarı oluştu. Yazı girdisinin basıp bırakma zamanlaması QEMU sanal saatine taşındı, konukta iki HID raporu veya PS/2 halka tüketimi beklendi. GPT matrisi ve aynı TCP ölçek testi bağımsız tekrarda geçti. İkinci takımda değişmemiş ARM TCG dört-vCPU PPI kapısı seri 68.6–71.3 Hz, host 40.7–90.3 Hz ölçtü (eşik 75–125 Hz).
Düzenleyici tekrarında bağımsız PSF gliflerinin QMP ekran görüntüsünden çözümü “/diskler/usb0p2/notlar/olcum.txtttttt  1:1” verdi. Gerçek hedef dosyanın içeriği o sırada “aa” idi. Dosya yöneticisi turu kapatırken “HATA bilinmeyen komut” yazdı. Elle basıp bırakan diğer metin yardımcıları da aynı sanal tuş vuruşunu kullanacak şekilde birleştirildi.

18.54.52–19.24.29 arasındaki tam takım 29 dk 37 sn sürdü, rc=2 ve 16 kırmızı make hedefi verdi.

Üçüncü ara takımda PS/2 taşma ölçümünün Enter bırakması üretici halkasına geldiğinde tüketici girdisay komutu gereği 12 sn duruyordu. Yeni test yardımcısının 8 sn içinde tüketim beklemesi her iki derleyicide yeniden üretildi. Enter için iki PS/2 baytının yayımlanması bekleniyor. Taşma, kayıp adedi ve gerçek HID doğrulamaları korunuyor.

İki NVMe hatasında kayıtlı neden CQ1 MSI-X bekleyişinin 500 ms sınırıydı. MSI kapısında vektör 66 için önce “NVME YOL MSI-X CQ1”, ardından zaman aşımı ve yoklama satırı gözlendi. Ağ matrisinde aynı hata satırından sonra “indir tamam 881” basıldı. Testler kayda geçen geri dönüşü haklı olarak kırmızı saydı. ARM saat kapısında konuk 97,22 Hz, konak 68,05 Hz ölçüldü; sekiz vCPU PPI turunda konuk 18,46–22,90 Hz aralığındaydı.
Ayrıca tablo matrisinde GPT 4-vCPU ve 2-vCPU NVMe çalışmalarında, MBR 2-vCPU SATA yazımında aynı bekleme sonunda yoklamaya geçildi. MBR USB/PS2/256M hücresinde OVMF aygıtı başlattığını bildirdi, gözlem süresinde KABUK_HAZIR görülmedi. Bu hücrenin seri izi tek başına önyüklemenin hangi adımda kaldığını belirlemiyor.
USB Ethernet ve iki konuklu ağ kapılarında sırasıyla indir ve cd serileri hatayla döndü. Aynı yardımcıları kullanan SMP boru testinin ekran aynasında gerçek girilen dosya adı “izzzzzzzzzz.txt” idi. Boru ve HTTP konsolları ortak sanal tuş zamanlamasına geçirildi.
SMP süreç ve USB matrisi koşumlarında 15 sn sınırı tetiklendiğinde bir kayıtta OVMF USB EFI yüklemekteydi; hub matrisinde çekirdek ACILIS_TSC bellek adımına ulaşmıştı. Kabuk hazırlığı beklenirken seri çıktısı ilerlerse süre bu ilerlemeye göre izleniyor (15 sn sessizlik, toplam 45 sn). Ayrı 650 ms çekirdek açılış kapısı kendi eşiğini koruyor. Disk yazma kapısında görülen beklenmeyen ek satır yine CQ1 zaman aşımıydı.
Tam koşumun disk bulgusunu bağımsız olarak ürettim. Eski çekirdek ile yalnız QEMU NVMe okumaları 1 IOPS'a sınırlandığında dosya okuması sırasında MSI-X zaman aşımı görüldü (rc=1). İstek için sınırlı kesme beklemesi 2 saniyeye çıkarıldı. Aynı dosya, iki derleyicinin her biriyle 8 ve 1 IOPS'ta üçer fiziksel okumayla tamamlandı. Vektör 66'nın sayacı ilerledi ve IOAPIC pin sayıları sabit kaldı (rc=0).
Tekil tekrarların her biri ayrı make çağrısıdır. Saat 19.34’te aynı makinede başka bir çalışma ağacında bağımsız bir -j10 tam takım da çalışıyordu; bu tekrarlar için konağın boş olduğu varsayılmadı.
Bağımsız klavye tekrarında PS/2 taşma deneyi 1600 basış, 1022 tüketim ve 578 kayıpla geçti. USB düzen deneyinde AltGr bilerek basılı tutulduğunda test yardımcısı sekiz sıfır bayt beklediği için her iki derleyicide takıldı. Önceki Enter’ın HID kullanım kodu ve vuruştan önceki rapor artık ayrı izleniyor. Böylece AltGr basılıyken tuş, eski değiştirici durumuna dönebiliyor.
Bu düzeltmeden sonra klavye16 iki derleyiciyle geçti. 8042 kapalı USB turunda ön plan sürecinde Enter bırakması 31 kez doğrulandı; heap farkı sıfırdı.

## Bölüm 6 — USB kök portunun alt aygıtlarını güvenle ayır

USB disk ve klavye söküp takma, SCSI READ(10) sürerken diski sökme ve hub ile alt ağacını ayırma senaryoları C ve self-host derleyicilerinde geçti (6 × 2). İmajın kirli biti 1 kaldı. Shift basılıyken USB klavye ayrıldıktan sonra PS/2’den, yeniden bağlandıktan sonra USB’den komut çalıştı. Hub değişim bildirimi engellendiğinde kapı kırmızı oldu. Sökme sırasında okuma 1,003 sn’de zaman aşımıyla kabuğa döndü ve bağımsız kontrolde sökülen disk konuk envanterinde kaldı.
USB_CIK 1 boşta depo, kirli bit korundu 1
USB_CIK 2 aynı depo yeniden bulundu
USB_CIK 3 USB klavye çıkarıldı, PS/2 kullanılabilir
USB_CIK 4 yeniden takılan klavyeden komut
USB_CIK 5 dosya okunurken çıkarıldı, kabuk geri geldi
USB_CIK 6 hub ve alt aygıtları ayrıldı
USB_CIK 1 boşta depo, kirli bit korundu 1
USB_CIK 2 aynı depo yeniden bulundu
USB_CIK 3 USB klavye çıkarıldı, PS/2 kullanılabilir
USB_CIK 4 yeniden takılan klavyeden komut
USB_CIK 5 dosya okunurken çıkarıldı, kabuk geri geldi
USB_CIK 6 hub ve alt aygıtları ayrıldı

Gerçek QEMU önce hub EP0 isteği beklerken kök port bağlantısının kesildiğini gösterdi (beklenen tür 32, yuva 1, dönüş evresi 85). Fiziksel CCS sıfırsa bekleyen denetim aktarımı iptal ediliyor. Alt yuvalar en derinden başlayarak kapatılıyor. Çıkarılan neslin kirli dosya sistemi eşitlenmiyor. Yeni kapının 240 sn toplam süresi ve sonlandırma için 10 sn ek süresi var.

Mutasyonda boştaki sökülmüş dosyaya erişim “usb bellek cikarildi” yerine “usb zaman asimi” verdi. Aynı bozulmuş çekirdekte READ(10) izinden sonra diski ayırınca BOT kendi zaman aşımını uyguladı. Süresiz askıda kalma gözlenmedi. Hostun çıkardığı depoyu hâlâ “USB 2 46f4:0001 8” olarak sayan konuk, envanter karşılaştırmasını bozdu.

## Bölüm 7 — FADT kaynaklı DSDT sınırını ve güç yollarını doğrula

FADT’nin işaret ettiği DSDT adresi, boyu ve UEFI bellek türü açılışta kaydediliyor. Sentetik 96 KiB tablo ve Q35’in 24 PCI köprüsü için ürettiği 94.029 baytlık gerçek DSDT işlendi. Her iki derleyiciyle ikinci açılış ve S5 kapanışı QMP üzerinden doğrulandı. 64 KiB sınırına dönünce saf test exit=1 verdi. PM1 yazımı kaldırılınca çalışan konuk kapanma süresini aştı.
DSDT_KAPI adr=509861888 boy=94029 tip=9 FADT RESET ve S5 SHUTDOWN
DSDT_KAPI adr=509861888 boy=94029 tip=9 FADT RESET ve S5 SHUTDOWN
ACPI_S5 OK DSDT=259497984 uzunluk=8424 guest-shutdown rc=0
ACPI_S5 OK DSDT=259497984 uzunluk=8424 guest-shutdown rc=0

FADT içindeki X_DSDT ya da 32 bit DSDT adresi, işlem sırasında UEFI bellek tanımıyla karşılaştırılır. Ayrılmış (0), ACPI Reclaim (9) ve ACPI NVS (10) tanımlarında en fazla 512 KiB tek tanım içinde okunur. Tür 0 izni yalnız doğrulanmış FADT adresine bağlıdır. Başlık, uzunluk, imza ve sağlama toplamı denetimleri korunur. 4 GiB üstü için 4 KiB sayfa eşlemesi hazırlandı. Yüksek adres için sentetik sınır deneyi var. HP’nin fiziksel DSDT harita türü ve boyu sonraki donanım açılışından alınacak. [ACPI 6.5 §5.2](https://uefi.org/specs/ACPI/6.5/05_ACPI_Software_Programming_Model.html) · [UEFI 2.10 §7.2](https://uefi.org/specs/UEFI/2.10/07_Services_Boot_Services.html)

QEMU 8.2.2, -acpitable ile 98.304 baytlık AML dosyasını 65.535 bayt sınırında reddetti. Q35’in kendi AML üreticisinde 240 olası CPU ile 28.978 bayt, 12 PCI köprüsüyle 53.077 bayt ve 24 köprüyle 94.029 bayt gerçek DSDT ölçüldü. Son konukta QMP fiziksel bellek okuması ve ACPI_DSDT satırı aynı adres ve boyu verdi.

## Bölüm 8 — İlk çekirdek adımlarında GOP istisna ekranını kur

Stub GOP bilgilerini ve son devri bildiriyor. İlk IDT BSS temizliğinden önce kurulur. Konukta #UD tetiklenince altı satırlık GOP ekranı ile seri iletinin vektör, hata, RIP, CR2 ve adım alanları doğrulandı. Tanı açıkken normal açılış satırları ekrana çizildi. IDT geciktirilince ilk adım testi kırmızı oldu.
ERKEN_GOP 1 GOP renkleri ve seri kayıt geçti
ERKEN_GOP 2 GOP renkleri ve seri kayıt geçti
ERKEN_GOP 3 GOP renkleri ve seri kayıt geçti
ERKEN_GOP 4 GOP renkleri ve seri kayıt geçti
ERKEN_GOP 0 GOP renkleri ve seri kayıt geçti
ERKEN_GOP 1 GOP renkleri ve seri kayıt geçti
ERKEN_GOP 2 GOP renkleri ve seri kayıt geçti
ERKEN_GOP 3 GOP renkleri ve seri kayıt geçti
ERKEN_GOP 4 GOP renkleri ve seri kayıt geçti
ERKEN_GOP 0 GOP renkleri ve seri kayıt geçti

GOP RGBX/BGRX ve BitMask renkleri fiziksel kanal maskelerine göre paketlenir. Portatif C kapısı RGB565 ile kanalları yer değiştirmiş bir 32 bit maskeyi denetler. QEMU standart VGA ölçümünde çerçeve tamponu PCI'nin 32 bit BAR'ındadır. 4 GiB üstü çerçeve tamponunda fiziksel görüntü alma doğrulaması henüz yoktur.
QEMU `query-pci` ile VGA, secondary-vga ve bochs-display için 16 MiB BAR0, virtio-vga için 8 MiB BAR0 ölçüldü. Dördünde de BAR0 32 bit. virtio-vga'nın 64 bit BAR2'si 16 KiB. Bu ölçümle yüksek adresli bir GOP görüntüsü elde edilmedi. İlk C derleyicisi koşumunda tanı yazıcısı RDI’yi değiştirdiği için seri baytları bozuldu. Dört #UD ekranı yine doğruydu. Çağrıda RDI saklanarak düzeltildi.
IDT adım 1 sonrasına taşındığında firmware #UD kaydı var, KEMGU hata ekranı rengi 0 piksel.

## Bölüm 9 — Açılış günlüğünü önyükleme diskinin veri bölümünde döndür

2 GiB'a büyütülmüş USB imajı altı defa açıldı. İki derleyicide açık oturuma özgü damga klavyeden girildi ve dört önceki günlüğün baytları bağımsız FAT okuyucusuyla denetlendi. Her kapanıştan sonra fsck ve FSInfo denetimleri geçti. Aygıt kimliği koşulu kaldırıldığında yabancı veri bölümlerini içeren seçim testi exit=2 verdi. Panikte kesilmiş bir disk yazımıyla yarışmamak için son güvenli açılış kaydı korunur.
HATA[C çalıştır] tests/drivers/fs/acilis_verisi_test.kem exit=2
FSCK kayit0 rc=0
ACILIS_KAYDI tur=1 boy=1965 USB=2GiB
FSCK kayit1 rc=0
ACILIS_KAYDI tur=2 boy=1967 USB=2GiB
FSCK kayit2 rc=0
ACILIS_KAYDI tur=3 boy=1965 USB=2GiB
FSCK kayit3 rc=0
ACILIS_KAYDI tur=4 boy=1964 USB=2GiB
FSCK kayit4 rc=0
ACILIS_KAYDI tur=5 boy=1965 USB=2GiB
FSCK kayit5 rc=0
ACILIS_KAYDI tur=6 boy=1965 USB=2GiB
FSCK kayit0 rc=0
ACILIS_KAYDI tur=1 boy=1964 USB=2GiB
FSCK kayit1 rc=0
ACILIS_KAYDI tur=2 boy=1967 USB=2GiB
FSCK kayit2 rc=0
ACILIS_KAYDI tur=3 boy=1965 USB=2GiB
FSCK kayit3 rc=0
ACILIS_KAYDI tur=4 boy=1965 USB=2GiB
FSCK kayit4 rc=0
ACILIS_KAYDI tur=5 boy=1965 USB=2GiB
FSCK kayit5 rc=0
ACILIS_KAYDI tur=6 boy=1965 USB=2GiB

C21-001. İkinci açılışta self-host çekirdeğinin ürettiği `/kayit/acilis.txt` ve `/kayit/acilis.1.txt` aynı 11 baytlık `ACILIS~1TXT` adını taşıdı. `fsck.fat -n` bu iki dizin girdisini saptayıp 1 döndü. QEMU tanısında aday ve mevcut ad aynıydı (`IZ_AD ACILIS~1TXT / ACILIS~1TXT | . | .. | ACILIS~1TXT`). Aynı FAT dizin sektörünü bağımsız konak testinde kullanan iki derleyici doğru `ACILIS~2TXT` adını seçti. Çıplak çekirdeğin self-host LLVM çıktısında `var_mi` tanımı üç işaretçi (`rho`, ad, mevcut) alırken iki çağrısı yalnız ad ve mevcut işaretçilerini aktarıyordu. USB HID sürücüsünde de `var_mi` adlı, bölge parametresi almayan bir yardımcı var. Yalnız FAT yardımcısının adını `fat_kisa_ad_kullanimda` yapmak self-host çekirdeğinin her iki çağrısına da `%rho` eklemesini sağladı. Derleyici kaynaklarında değişiklik yapılmadı. İki farklı isimli dosyanın 8.3 kısa ad çakışmasını bağımsız fsck ve ayrı oturum damgaları sınadı.

## Bölüm 10 — Önyükleme veri bölümünü kalıcı /ev olarak bağla

Önyükleme diskinin temiz veri bölümü /ev olarak yazılabilir bağlandı. İki açılış arasında kullanıcı dosyası korundu, FSInfo sayacı onarıldı. Kirli veri bölümünün SHA256 değeri aynı kaldı. Salt okunur bağlama mutasyonunda yazma KEMGU kabuğunda reddedildi. Ara takım rc=2, 6 kırmızı hedefin her biri bağımsız tekrarda rc=0.
KALICI_EV tur=1 kirli=0
KALICI_EV tur=2 kirli=0
KALICI_EV tur=3 kirli=1
KALICI_EV tur=1 kirli=0
KALICI_EV tur=2 kirli=0
KALICI_EV tur=3 kirli=1

`/ev` kalıcılık kapısında yazılan dosya ham FAT imajında 6 bayt (`Kalici`), `cat` çıktısında 7 bayttı (satır sonu dahil). İkinci açılıştan önce iki FSInfo kopyasındaki boş küme sayacı 0xffffffff yapıldı. Kapatınca Python tüm FAT girişlerini yeniden saydı ve iki FSInfo kaydıyla karşılaştırdı. Üçüncü açılışta iki BPB kirliydi. Dosya okundu, yazma reddedildi ve veri bölümünün tamamında SHA256 aynı kaldı.

USB önyükleme diski çıkarıldığında konuk normal kapandı ve önce `UYARI kapanis kaydi veri bolumu ayrildi` iletisini verdi. Sağlamlık kâhini, tam seri akışta bu uyarının da gelmesini sökme hücrelerinde doğrulayacak şekilde güncellendi.

x86 SMP sağlamlık kâhininde C çekirdeği ilk dört karma işlem için `kem_bump` sabitliğini sağlayamadı. Kontrol ve eşik korundu. Gerçek NVMe/ICMP/PS2 trafiğini QMP ile tekrar ölçtük. Bölüm 10 çekirdeğinde 2.436.240 baytlık tepe dördüncü işlemde 2.501.824 oldu. Aynı DMA ve test koduyla önceki bölümün kabuk ve VFS kaynakları kullanıldığında 2.305.072 baytlık tepe beşinci işlemde 2.370.656 oldu. Her ikisinde fark 65.584 bayt. 48 kez `echo sabit` çalıştırılan ayrı kontrolde tepe 2.436.240 baytta kaldı. Güncel çekirdekte 48 karma işlem ve ardından 32 fiziksel okuma, 32 PS/2 IRQ, 21 ICMP yanıtı boyunca 31.030 boş fiziksel çerçeve korundu. QMP durdur/oku/sürdür ile ölçülen kullanım (tepe eksi serbest liste) başlangıçta 1.845.760, sonda 1.714.560 bayttı. Dört işlem toplandı ve tüm CPU’lar panikte durdu. Bu ölçümler, tepe işaretçisinin bir tahsis bloğunda ilerlemesiyle kalıcı çerçeve kaybını ayırt eder. Uzun dönem tahsis davranışının tamamı bu deneyde ölçülmedi.


FSInfo okumalarını tek DMA çerçevesinde birleştiren deneyde kalıcılık kapıları geçti ama C çekirdeği aynı dördüncü işlemde 65.584 bayt daha istedi. Bu deneme geri alındı. NVMe komut girdileri de dahil, boyu önceden bilinen sıfırlanmış dizileri hazırlayan `bayt_sifir` kapasiteyi sıfırdan art arda büyütüyordu. Başlangıçta n elemanlık yer ayırıp aynı n sıfırı ekleyince mevcut, değiştirilmemiş SMP kapısının C ve self-host turları geçti. C çekirdeğinde başlangıç ve bitiş tepesi 2.370.656, self-host'ta 3.542.368 bayt. İkisinde de 32 NVMe okuması ile 32 ayrı MSI-X, 32 PS/2 kesmesi ve 21 ICMP yanıtı doğrulandı. Fiziksel çerçeveler ve bütün panik kontrolleri geçti.

Son karma ölçümünde dört NVMe grubunun her birinin sonunda tepe 1.986.864 baytta kaldı. Dördüncü ICMP yanıtından sonra 2.052.448 bayta geçti; 31.031 boş çerçeve değişmedi. Önceden ayrılmış ağ çerçevelerinde bayt okuma/yazma, sağlama ve kopyalama yardımcıları geçici bölge açmadan çalıştırıldı. Mevcut test hem C (1.986.864 bayt), hem self-host (3.345.488 bayt) çekirdeğinde 32 MSI-X, 32 klavye IRQ, 21 ICMP ve aynı başlangıç/bitiş tepesini gördü.

Açılış zamanlaması için kirli-bit, FSInfo ve FAT yazma sırasını koruyarak BPB/FSInfo sektörleri bağlama önbelleğinde tutuldu. Yeni oluşturulan günlük dizininde eski kopyalar aranmadı. Sabit boylu tampon ve FAT sektör kopyalama döngülerinde geçici bölge kurulumu kaldırıldı. x86 DMA okuyucusu hizalı 64 bit okumaları azalan sırada yapmaya devam ediyor. QEMU zamanlama eşiği ve sayaçlar korundu. İlk tekil self-host tekrarında 772,6 ms görüldü. Son ölçümler:
ACILIS_MEDYAN host=543.1 konuk=475.3 esik=650.0 cekisme=13
ACILIS_MEDYAN host=635.8 konuk=552.1 esik=650.0 cekisme=13
İlk tekil ARM SMP tekrarının bağımlılığında QMP bağlantısı aynı ARM imajı üretilirken sıfırlandı. Ortak imaj üretiminden sonra ayrı tekrarda TCG ve KVM turları geçti.

Ara takım 37 dk 58 sn, rc=2.
`calistir_arm_smp`. ARM TCG sekiz işlemcili konukta PPI sıklığı 51,4–61,7 Hz, alt sınır 75 Hz. Tek başına tekrar rc=0.
`calistir_arm_smp_paralel`. Dört çekirdekli ARM ölçümünde hızlanma 1,036 kat, alt sınır 1,5 kat. Tek başına tekrar rc=0.
`calistir_bm_x86_saglamlik`. Önyükleme diski sökülünce kapanış günlüğü yazılamadı. Konuk bunu bildirip kapandı. Kâhinin tam seri beklentisine yalnız sökme hücrelerinde bu uyarı eklendi. Tek başına tekrar rc=0.
`calistir_bm_x86_belge15`. Belgedeki yardım satırında eski --yazilabilir yazımı kalmıştı. Bölüm 10 komutunun yardımıyla tablo eşleştirildi. İki çağırma biçimi desteklenir. Tek başına tekrar rc=0.
`calistir_bm_x86_smp_saglamlik`. C çekirdeğinde dört karma disk/ICMP komutundan dördüncüsü kem_bump tepe işaretçisini 65.584 bayt yükseltti. QMP serbest-liste ölçümü ve bir önceki bölümün çekirdeği ile karşılaştırma aşağıda. Tek başına tekrar rc=0.
`calistir_bm_x86_acilis_suresi`. Self-host için ilk medyan konak 881,5 / konuk 637,0 ms (15 eşzamanlı başka QEMU). 1.201 sn sonra 19 başka QEMU varken 787,3 / 658,8 ms. Eşik ikisi için de 650 ms. Tek başına tekrar rc=0.
Takım sürerken 20 mantıksal işlemcide yük ortalaması 30,79 (1 dk), 31,31 (5 dk) olarak örneklendi. Aynı anda bu worktree’de 12, konakta toplam 26 QEMU süreci gözlendi. Eşikler korundu.

## Bölüm 11 — x86 makine, RAM, SMP, GOP ve seri portsuz açılışı ölç

On yeni hücrede QMP belleğinden çekirdek sayısı, UART varlığı, ELF sayfalarının sahipliği, kgun ve klavye çıktısı ölçüldü. GOP üç farklı OVMF PlatformConfig ayarıyla ve screendump boyuyla doğrulandı. Seri port algılamasını sürekli açık yapan sabotaj COM1 bulunmayan hücreyi kırdı.

Önceki kapıların hücreleri

| Kapı | Aygıt | Disk | RAM | Klavye / tablo |
|---|---|---|---|---|
| ag_pc_matris | e1000 | usb | 256 MiB | USB |
| ag_pc_matris | e1000e | nvme | 512 MiB | USB |
| ag_pc_matris | igb | sata | 256 MiB | USB |
| ag_pc_matris | virtio-net-pci | usb | 512 MiB | USB |
| ag_pc_matris | usb-net | sata | 512 MiB | USB |
| ag_pc_matris | hub | nvme | 256 MiB | USB |
| ag_pc_matris | e1000e | sata | 1024 MiB | USB |
| ag_pc_matris | virtio-net-pci | nvme | 256 MiB | USB |
| pc_matris | varsayılan | usb | 256M | ps2 / mbr |
| pc_matris | varsayılan | usb | 1G | ps2 / gpt |
| pc_matris | varsayılan | usb | 1G | usb / mbr |
| pc_matris | varsayılan | usb | 4G | usb / gpt |
| pc_matris | varsayılan | nvme | 1G | ps2 / mbr |
| pc_matris | varsayılan | nvme | 4G | ps2 / gpt |
| pc_matris | varsayılan | nvme | 4G | usb / mbr |
| pc_matris | varsayılan | nvme | 256M | usb / gpt |
| pc_matris | varsayılan | sata | 4G | ps2 / mbr |
| pc_matris | varsayılan | sata | 256M | ps2 / gpt |
| pc_matris | varsayılan | sata | 256M | usb / mbr |
| pc_matris | varsayılan | sata | 1G | usb / gpt |
| donanim_kahin | PCI + ACPI + GOP | USB | varsayılan | gpt |
| donanim_kahin | PCI + ACPI + GOP | USB | varsayılan | mbr |

PlatformConfig iki UINT32 içerir. Değişkenin GUID ve öznitelikleri EDK II PlatformDxe ile doğrulandı. [EDK II PlatformConfig](https://github.com/tianocore/edk2/blob/master/OvmfPkg/PlatformDxe/PlatformConfig.c)

QEMU ölçümünde ELF segmentlerinin kapsadığı adreslerde LoaderData görüldü. Gerçek ASUS firmware’i bu sabit aralıkları ayırmış olabilir. Ayrıma ilişkin stub çıktısı ve erken istisna ekranı gerçek makinede kaydedilmelidir.
PC21 0 q35 6G cpu=1 GOP=(800, 600) COM1=1 i8042=1 harita=135 ELF=2000000-3de4000 4.79s
PC21 1 q35 6G cpu=2 GOP=(1024, 768) COM1=1 i8042=0 harita=129 ELF=2000000-3de4000 4.93s
PC21 2 q35 512M cpu=8 GOP=(1280, 800) COM1=1 i8042=1 harita=126 ELF=2000000-3de4000 5.24s
PC21 3 pc 512M cpu=1 GOP=(1024, 768) COM1=1 i8042=1 harita=132 ELF=2000000-3de4000 5.00s
PC21 4 pc 1G cpu=2 GOP=(800, 600) COM1=1 i8042=1 harita=133 ELF=2000000-3de4000 5.02s
PC21 5 q35 512M cpu=1 GOP=(1024, 768) COM1=0 i8042=0 harita=131 ELF=2000000-3de4000 4.88s
PC21 6 q35 512M cpu=2 GOP=(800, 600) COM1=0 i8042=1 harita=126 ELF=2000000-3de4000 5.07s
PC21 7 pc 1G cpu=1 GOP=(1280, 800) COM1=0 i8042=1 harita=133 ELF=2000000-3de4000 4.88s
PC21 8 q35 6G cpu=1 GOP=(1280, 800) COM1=0 i8042=0 harita=133 ELF=2000000-3de4000 4.85s
PC21 9 q35 1G cpu=4 GOP=(1024, 768) COM1=1 i8042=0 harita=127 ELF=2000000-3de4000 5.07s
PC21 0 q35 6G cpu=1 GOP=(800, 600) COM1=1 i8042=1 harita=135 ELF=2000000-3e43000 5.03s
PC21 1 q35 6G cpu=2 GOP=(1024, 768) COM1=1 i8042=0 harita=129 ELF=2000000-3e43000 5.40s
PC21 2 q35 512M cpu=8 GOP=(1280, 800) COM1=1 i8042=1 harita=126 ELF=2000000-3e43000 5.87s
PC21 3 pc 512M cpu=1 GOP=(1024, 768) COM1=1 i8042=1 harita=132 ELF=2000000-3e43000 5.13s
PC21 4 pc 1G cpu=2 GOP=(800, 600) COM1=1 i8042=1 harita=133 ELF=2000000-3e43000 5.42s
PC21 5 q35 512M cpu=1 GOP=(1024, 768) COM1=0 i8042=0 harita=131 ELF=2000000-3e43000 5.14s
PC21 6 q35 512M cpu=2 GOP=(800, 600) COM1=0 i8042=1 harita=126 ELF=2000000-3e43000 5.86s
PC21 7 pc 1G cpu=1 GOP=(1280, 800) COM1=0 i8042=1 harita=133 ELF=2000000-3e43000 5.14s
PC21 8 q35 6G cpu=1 GOP=(1280, 800) COM1=0 i8042=0 harita=133 ELF=2000000-3e43000 5.14s
PC21 9 q35 1G cpu=4 GOP=(1024, 768) COM1=1 i8042=0 harita=127 ELF=2000000-3e43000 5.51s

Her PT_LOAD için çekirdeğin fiziksel aralığı tamamen bir EFI LoaderData tanımı içinde kaldı. 6 GiB bellekli üç hücrede 4 GiB sınırının üstünde EFI ConventionalMemory de bulundu. Bu sonuç OVMF'nin bu imajı belirtilen adreslerde ayırabildiğini gösteriyor. Fiziksel firmware bu aralığın bir kısmını önceden ayırırsa AllocateAddress başarısız olabilir. ASUS için bellek haritası ya da erken hata kodu henüz yok. COM1 yoklaması zorla başarılı sayılınca seri kablosuz beşinci indeksin QMP UART durumu denetimi düştü. Bu QEMU koşumunda hata bekleme süresi dolmadan ölçüldü.

## Bölüm 12 — USB ağ yapılandırmasını seç ve bağlantı kopuşunu sına

Tüm USB yapılandırmalarından ilk geçerli ECM seçildi. QEMU usb-net üzerindeki yapılandırma istekleri USB pcap kaydından okundu. e1000e, igb ve usb-net indirmeleri sırasında set_link uygulandı, yeniden DHCP ve ping ölçüldü. İlk yapılandırmaya sabitlemek ECM kapısını kırdı.
AG_DAYANIKLILIK e1000e 43 çerçeve TCP b'indir hata -100' DHCP ve ping geçti
AG_DAYANIKLILIK igb 46 çerçeve TCP b'indir hata -100' DHCP ve ping geçti
AG_DAYANIKLILIK usb-net 1153 çerçeve TCP b'indir bayt 1048576' DHCP ve ping geçti
AG_DAYANIKLILIK e1000e 34 çerçeve TCP b'indir hata -100' DHCP ve ping geçti
AG_DAYANIKLILIK igb 40 çerçeve TCP b'indir hata -100' DHCP ve ping geçti
AG_DAYANIKLILIK usb-net 1153 çerçeve TCP b'indir bayt 1048576' DHCP ve ping geçti
Ethernet eşine trafik yerel datagram soketinden gitti. Pcap'ta eş/konuk/test yayın adresi dışı IPv4 hedefi yoktu. RTL8153 ve AX88179 fiziksel donanımları bu koşumda doğrulanmadı. Modele ve firmware’e göre üretici protokolü veya başka yapılandırma gerekebilir. Bir sonraki fiziksel testte tüm yapılandırma tanımlayıcıları ve ECM bağlantı bildirimleri kaydedilmeli.

QEMU usbmon kaydında RNDIS yapılandırması 67 bayt ve bConfigurationValue=2, CDC-ECM yapılandırması 80 bayt ve bConfigurationValue=1 idi. Konuk tanımlayıcı dizini 1 için de GET_DESCRIPTOR gönderdi ve SET_CONFIGURATION(1) seçti. Aynı iki kayıt C ve self-host durum makinelerinde RNDIS → ECM ve ECM → RNDIS olarak yeniden oynatıldığında iki sıra da ECM seçti. İlk yapılandırma ile sınırlandırılan gerçek QEMU çekirdeği USB ağ kirasını alamadı ve 25 saniyelik sınırda kırmızı oldu.

e1000e ile igb bağlantı kaybında TCP indirmesi konukta -100 ile bitti ve taşıyıcı geri gelince DHCP otomatik yenilendi. usb-net hücresinde TCP aktarımı tamamlandı ve imajda 1 MiB dosyanın her baytı eşteki kaynakla karşılaştırıldı. Bu modelde geri bağlantının ardından DHCP kabuk komutuyla yeniden istendi. USB için kendiliğinden kira yenileme bu koşumla kanıtlanmadı.

## Bölüm 13 — UEFI kökünü yalnız doğrulanmış açılış aygıtına bağla

UEFI kökü yalnız aygıt yolunda bildirilen bölümle tekil eşleşmede bağlandı. Eşleşme olmayınca tek FAT32 dahi otomatik kök olmadı. USB ve iki yabancı disk, görünmeyen önyükleme taşıyıcısı ve tek yabancı ESP sınandı. Yabancı disk özetleri aynı kaldı. İlk FAT32'yi seçen sabotaj kök kapısını kırdı.
COK_DISK usb NVMe ESP ve SATA SHA256 aynı
COK_DISK iki-yabanci NVMe ESP ve SATA SHA256 aynı
COK_DISK tek-yabanci NVMe ESP ve SATA SHA256 aynı
COK_DISK usb NVMe ESP ve SATA SHA256 aynı
COK_DISK iki-yabanci NVMe ESP ve SATA SHA256 aynı
COK_DISK tek-yabanci NVMe ESP ve SATA SHA256 aynı

Disk okuyucusu ilk normal koşumda kim.txt içeriğini üç bayt, hex 55 53 42 olarak verdi. Kabukta yaz komutu satır sonu eklemediği için ham dosya beklentisi buna göre düzeltildi.
Eski UEFI kabuk fikstürü EFI uygulamasını vvfat diskinden açıyor, farklı bir NVMe FAT32 bölümünü kök bekliyordu. Gerçek önyükleme seçimi düzeldiğinde bu varsayım kırıldı. Geçerli kabuk turlarında EFI ve örnek dosyalar artık aynı NVMe ESP üzerinde. Eksik ve bozuk ELF negatif kontrolleri ayrı firmware diskinde kaldı. Konuk blok yazma sayacı ve SHA256 korunuyor.

## Bölüm 14 — RTC yüzyılını ve FAT32 zaman damgasını doğrula

RTC BCD/ikili, 12/24 saat, çift örnek, UIP ve FADT Century yazmacı kapılandı. Konuk saatini 2031-06-15'e sabitleyen QEMU ile ham FAT dizin damgası karşılaştırıldı. BCD çözümü kaldırılınca tarih kapısı kırmızı oldu. Mevcut yazıcı başarılı RTC okumasında gerçek saati, okuma hatasında 1980-01-01 varsayılanını kullanıyordu. HP'deki 2016-05-12 tarihinin nedeni donanım RTC ölçümü olmadan belirlenemiyor.
RTC_FAT 2031-06-15T10:20:35 2031-06-15T10:20:34 fark 1.0
RTC_FAT 2031-06-15T10:20:35 2031-06-15T10:20:35 fark 0.0

QMP fiziksel bellek okumasında Q35 FADT tablosunun 108. baytı 0x32 idi. Konuğun kullandığı CMOS yüzyıl yazmacı aynıydı. BCD dönüşümü kaldırıldığında aynı FADT doğrulaması geçti, ardından konuk dosyayı yazarken “RTC yili FAT tarih araligi disinda” dedi. Bu nedenle bozuk zaman damgası diske girmeden kapı kırmızı oldu.

## Bölüm 15 — Komut tamamlamasını ve kalıcı kabuk geçmişini ekle

Kabukta oklarla gezilen geçmiş 32’den 64’e çıkarıldı ve /ev/.gecmis üzerinden ikinci açılışta geri yüklendi. Tab yerleşik komutları ve yolları tamamladı. Her iki derleyicide USB ve PS/2 klavyelerle sonsuz kullanıcı süreci Ctrl+C ile durdu. Ctrl+C kaldırılınca altı saniyelik kapı kırmızı oldu. Ara takım 35 dk 34 sn, rc=2; 14 kırmızı hedef düzeltmelerden sonraki ayrı koşumlarda geçti.

- `calistir_arm_smp` — Konuk PPI hızları tam takımda 74,47–90,25 Hz aralığındaydı; iki pencere arasındaki sapma kapıyı düşürdü. Bağımsız tekrar rc=0.
- `calistir_kapi_kapsam` — Bölünmüş PC matrisine eklenen pc21_matris kâhini sayım aracında SUREC_SENARYO dalına düşerek KeyError verdi. Sayım her yeni hücrenin makine, RAM, vCPU, çözünürlük, COM1 ve PS/2 özelliklerini iki derleyici için kaydediyor. Eski çağrıların tamamı korundu. Bağımsız tekrar rc=0.
- `calistir_arm_smp_paralel` — İlk dört çekirdekli hızlanma 1,308 kat çıktı; eşik 1,5 kat. Bağımsız tekrar rc=0.
- `calistir_bm_x86_ag_saglamlik_c_aktarim` — Statik IPv4 ayarına rağmen Intel bağlantı kenarı DHCP başlatıp etkin TCP bağlantısını sildi. Tekrar bekleyen konak 8 saniyede zaman aşımına uğradı. Elle adreslenmiş Intel bağlantısında adres ve retransmisyon durumu korunuyor; DHCP ile kurulmuş arayüz yeniden kira alıyor. Bağımsız tekrar rc=0.
- `calistir_bm_x86_ag_saglamlik_self_aktarim` — Statik IPv4 ayarına rağmen Intel bağlantı kenarı DHCP başlatıp etkin TCP bağlantısını sildi. Tekrar bekleyen konak 8 saniyede zaman aşımına uğradı. Elle adreslenmiş Intel bağlantısında adres ve retransmisyon durumu korunuyor; DHCP ile kurulmuş arayüz yeniden kira alıyor. Bağımsız tekrar rc=0.
- `calistir_bm_x86_tcp_verim_c_olcekli` — 64 MiB aktarımı sonunda QMP’de tepe 1.658.944 → 1.724.528 oldu. Kullanılan miktar 1.264.752 bayta döndü, 45.479 boş çerçeve değişmedi. Intel tanımlayıcı bit işlemleri ve sonraki atlama hesabı geçici bölge açmadan çalışıyor. Bağımsız tekrar rc=0.
- `calistir_bm_x86_tcp_verim_c_olceksiz` — 64 MiB aktarımı sonunda QMP’de tepe 1.658.944 → 1.724.528 oldu. Kullanılan miktar 1.264.752 bayta döndü, 45.479 boş çerçeve değişmedi. Intel tanımlayıcı bit işlemleri ve sonraki atlama hesabı geçici bölge açmadan çalışıyor. Bağımsız tekrar rc=0.
- `calistir_bm_x86_guc` — İkinci derleyici koşumunda ortak dizinin kabuk ESP’sinde önceki 1.381.640 baytlık çekirdek kalmıştı (SHA256 3deec199c41c…). Beklenen ELF 1.778.952 bayttı (90891b7296ed…). Her açılışın ESP’sine ilgili çekirdek konuyor. Bağımsız tekrar rc=0.
- `calistir_bm_x86_kabuk_tahliye` — 150 aynı komut boyunca self-host tepe işaretçisi 3.148.800 → 3.345.552 bayt oldu. Satır düzenleyicisi her sona eklenen karakterde diziyi baştan kopyalıyordu; artık sona yazarken mevcut kapasiteyi kullanıyor. Bağımsız tekrar rc=0.
- `calistir_bm_x86_nic_matris` — DHCP kapalıyken bağlantı geri geldiğinde sayaç fazladan bir gönderim ve 342 bayt gösterdi (3/744 yerine beklenen 2/402). Intel bağlantı geçişinde elle kapatılan DHCP seçimi de korunuyor. Bağımsız tekrar rc=0.
- `calistir_bm_x86_tcp_kayip` — TCP kayıp ve yeniden iletim senaryosunda başlangıç ve bitiş heap/boş çerçeve eşitliği kırıldı. Aynı veri yolundaki 64 MiB ölçümünde geçici bölge blokları ayrıca QMP ile sayıldı. İki testin de mevcut eşikleri korundu. Bağımsız tekrar rc=0.
- `calistir_bm_x86_ag_iki` — İki ARM konuğu KVM’den rc=0 ile çıktı; TCP oturumu beklenirken seri çıktıda [43] AG TCP HATA görüldü. Aynı konakta bu sırada bir dakikalık yük 41,00 idi. Neden ayırımı için tek hedef yeniden çalıştırıldı. Bağımsız tekrar rc=0.
- `calistir_bm_x86_smp_bellek` — Tek vCPU ve 50 çalıştırmada C çekirdeğinin kabuk tepesi 1.921.280 → 2.125.328 bayta ulaşıp iki blok sınırını aştı; self-host 3.148.800 → 3.279.968 ve sıfır süreç heap artışı ile geçti. Sona karakter ekleme gereksiz satır kopyasından arındırıldı. Bağımsız tekrar rc=0.
- `calistir_bm_x86_acilis_suresi` — TCG açılışında çekişme sayacı 15 ve 12 iken iki host medyanı 651,9 ve 662,4 ms, ilgili konuk medyanları 567,0 ve 559,3 ms idi (sınır 650 ms). Eşik korunuyor. Bağımsız tekrar rc=0.

KEMGU satır düzenleyicisinde oklarla gezinme ve 16 öğelik geçmiş zaten vardı. x86 kabuğu bu düzenleyiciyi 64 öğe ile kullanıyor. C ve self-host saf kontrolde 65 benzersiz komuttan sonra yukarı ok ile en eski “1” ve aşağı ok ile en yeni “64” geri geldi. Eski QMP denemesinde Ctrl ve C ayrı ayrı bırakılırken bir sonraki harf için eski HID raporu bekleniyordu. Tek sanal Ctrl+C akoru ve sıfır HID bırakma raporu sonrasında aynı çekirdekte echo ve ikinci açılışta geçmişten geri çağırma geçti.

64 MiB TCP aktarımında QMP serbest listesi ve fiziksel çerçeveler de okundu. İlk çekirdekte ısınma sonunda heap tepesi 1.658.944, aktarım sonunda 1.724.528 bayt çıktı. Her iki anda kullanım 1.264.752 bayt, boş fiziksel çerçeve 45.479 idi. Düzeltmeli C çekirdeği ile aynı deneyde tepe her iki uçta 1.593.328 bayt, serbest bloklar 328.576 bayt, kullanım 1.264.752 bayt ve boş çerçeveler 45.479 ölçüldü. 64 MiB SHA256 9de7fd40017b1af57ae88b1b75ce0efe74b9b464b7a71009ae1b0dfccdb1b814. Eski NIC pcap kaydındaki iki DHCP Discover çerçevesinin kaynak MAC’i 52:54:00:17:00:02, UDP hedefi 67 idi; ikinci paket DHCP kapatıldıktan sonra gönderilmişti.

C çekirdeğinde komut sonuna karakter ekleme ve yinelenen komut metnini yeniden kullanma ayrı ayrı denendi; 50 ELF çalıştırmada iki blok sınırı hâlâ aşılıyordu. Konukta her fiziksel raporda oluşturulan geçici tuş olayları dizisi kaldırıldı. Kabuk artık en çok 20 HID olayı ile bir yazılımsal tekrarı ayrı, yeniden kullanılan bir tamponda saklıyor; ön plan sürecinin ham tamponu teslim edilecek olayları değiştirmiyor. Bu tek değişiklikle C çekirdeğinin aynı 50 çalıştırmada başlangıç ve bitiş tepe değerleri 1.855.696 baytta kaldı; süreç heap artışı sıfır. 150 çalıştırmada yalnız tampon değişikliği yeterli olmadı. Art arda aynı komut girildiğinde önceki UTF-8 metnini yeniden kullanan satır düzenleyicisi ile 150 çalıştırmada C çekirdeği 1.855.696 → 1.986.864 bayt, 45.479 sabit boş çerçeve ve sıfır süreç heap artışı gösterdi. İki blok sınırı korundu.

Son olay tamponu değişikliğini içeren C çekirdeğinde Ctrl+C tüketicisi ikinci kez devreden çıkarıldı. Konuk çalışan süreçte kaldı ve kâhin yine altı saniyede durdu. Mutasyon ikilileri ve nesneleri ayıklandı.

Ayrı bir C/OVMF kontrolünde QMP ile 65 farklı echo komutu girildi. Kapanıştan sonra bağımsız FAT okuyucusu .gecmis içinde tam 64 satır, ilk satırda “echo 01” ve son satırda “echo 64” buldu. İkinci açılış ve kapanış içeriği aynen korudu; fsck rc=0.

Açılış süresi kapısının yüksüz self-host ölçümü ilk olarak 665,7 ms oldu. Blok önbelleğinin bağımsız sektör kopyası kapasitesini baştan ayırınca 660,7 ms ölçüldü. GPT CRC32 aynı IEEE polinomunun dört bitlik kalanlarıyla hesaplandı ve iki derleyicide disk testleri geçti. Beş yüksüz açılışta self-host medyanı 649,8 ms oldu. Son bağımsız `make calistir_bm_x86_acilis_suresi` koşumunda C için konak/konuk 541,1/485,1 ms, self-host için 630,2/554,6 ms ölçüldü. Kabul sınırı 650 ms.

## Bölüm 16 — Gerçek makine tanı imajını ve Spark kılavuzunu hazırla

Tanı imajı derlendi. QEMU dağıtım imajının kopyasını açtı. ESP ayarı, erken GOP ekranı, günlük ve fsck ölçüldü. Spark USB yazma ve okuma komutları kılavuzda belgelendi. Negatif kontrolde imajın bir kopyasında yalnız AYAR.TXT içindeki tani=1 baytı 0 yapıldı; QEMU normal kabuğa ulaştı ve tanı işareti denetimi kırmızı oldu.
FSCK tani-urun rc=0
TANI_IMAJ OK komut satırı, GOP pikseli ve kalıcı açılış günlüğü

## Bölüm 17 — Fiziksel makine sonuçlarını ve aygıt kapsamını belgele

HP ve ASUS fiziksel sonuçları ile D-879’un dokuz maddesi yol haritasına işlendi. Kökü bilinmeyen ASUS durumu ve gerçek USB Ethernet ölçümleri açık bırakıldı. Bu belge bölümünde tarif edilmiş bir sabotaj bulunmuyor.
Belgedeki yerel bağlantılar doğrulandı. Bir kopyada donanim/hp_x360_11/acilis_tani9.txt bağlantısı bozulunca denetim kayıp dosyayı bildirdi ve rc=1 döndü.

## Bölüm 18 — Sabotaj ölçümlerini ve kapı yüzeyini kayda geçir

## Dalga 21

| Bölüm | Değişiklik | Kapı | Gözlenen sonuç |
|---:|---|---|---|
| 1 | Stopped/farklı yuva atlamasını kaldır | xhci_qemu_model_test | Kırmızı, HATA[C çalıştır] tests/drivers/usb/xhci_qemu_model_test.kem exit=11 |
| 2 | Host Controller Event hatasını tüketip geç | xhci_qemu_model | Kırmızı, HATA[C çalıştır] tests/drivers/usb/xhci_qemu_model_test.kem exit=37 |
| 3 | Geciken port beklemesini kaldır | kök port zamanlaması | Kırmızı, HATA[C çalıştır] tests/drivers/usb/xhci_port_bekleme_test.kem exit=1 |
| 4 | Aynı yöndeki iki halkayı çakıştır | xhci_cok_uc | Kırmızı, HATA[C çalıştır] tests/drivers/usb/xhci_cok_uc_test.kem exit=1 |
| 5 | 0x21 için HID sınıf denetimini kaldır | x86_usb_matris | Kırmızı, KABUK HATA usb hid boyu |
| 5 | İki IN ucunu aynı DMA halkasına bağla | x86_usb_matris | Kırmızı, AssertionError: ('IN halkaları çakışıyor', 4, [66453568, 66453568]) |
| 6 | Hub değişim olayını yok say | x86_usb_cikar_tak | Kırmızı, AssertionError: ('cat /diskler/usb0p1/iz.txt', b'HATA usb zaman asimi KABUK_HAZIR ') |
| 7 | DSDT üst sınırını 65536 bayta indir | acpi_dsdt | Kırmızı, HATA[C çalıştır] tests/drivers/acpi/dsdt_alan_test.kem exit=1 |
| 7 | PM1 port yazımını kaldır | bm_x86_kapat | Kırmızı, subprocess.TimeoutExpired: Command '['qemu-system-x86_64', '-M', 'q35', '-m', '256M', '-vga', 'std', '-display', 'none', '-no-reboot', '-drive', 'if=pflash,format=ra |
| 8 | Erken IDT yüklemesini ilk adımdan sonraya taşı | x86_erken_gop | Kırmızı, AssertionError: erken_gop.py:29 kos.<locals>.<lambda>: 20 sn sınırı, süreç rc=None, son durum=None |
| 9 | Veri seçiminde aygıt eşitliğini kaldır | acilis_verisi | Kırmızı, HATA[C çalıştır] tests/drivers/fs/acilis_verisi_test.kem exit=2 |
| 10 | /ev bağını salt okunur yap | x86_kalici_ev | Kırmızı, AssertionError: ('yaz not.txt Kalici', b'KEMGU-OS kabuk v0 DISK USB KABUK_HAZIR /ev KABUK_HAZIR HATA bolum salt okunur KABUK_HAZIR ', b'KEMGU-OS kabuk v0 DIS |
| 11 | COM1 karalama sınamasını sürekli başarılı yap | x86_pc_genis | Kırmızı, AssertionError |
| 12 | USB yapılandırmasını birinciye sabitle | x86_ag_dayaniklilik | Kırmızı, AssertionError: ag_dayaniklilik.py:53 kos.<locals>.<lambda>: 25 sn sınırı, süreç rc=None, son durum=False |
| 13 | Aygıt yolu yerine ilk FAT32 bölümünü seç | x86_kok_guvenligi | Kırmızı, AssertionError: b'KEMGU-OS kabuk v0 DISK NVMe KABUK_HAZIR ' |
| 14 | RTC BCD dönüşümünü atla | x86_rtc_fat | Kırmızı, AssertionError: ('yaz saat.txt Deneme', b'KEMGU-OS kabuk v0 DISK USB KABUK_HAZIR HATA RTC yili FAT tarih araligi disinda KABUK_HAZIR ', b'KEMGU-OS kabuk v0 DIS |
| 15 | Ön plan Ctrl+C tüketicisini kaldır | x86_kabuk_gecmisi | Kırmızı, AssertionError: kabuk21_kahin.py:32 kos.<locals>.<lambda>: 6 sn sınırı, süreç rc=None, son durum=False |
| 16 | Üretilen imaj kopyasında tani=1 yerine tani=0 yaz | x86_tani_imaji erken seri satırı | Kırmızı, AssertionError: KIRMIZI: kabuk açıldı, beklenen TANI ACILIS kaydı yok |

17–20. bölümler için görev metni ayrı bir ürün sabotajı tarif etmiyor. Bu bölümlerin imaj, harita, regresyon ve belge kontrolleri ilerleme kaydında yer alır.
  🔴 belgeler/KAPI_YUZEY_HARITASI.md bayat: python3 tools/kapi/yuzey_haritasi.py --yaz

## Bölüm 19 — Üç normal takımın ve stres takımının sürelerini kaydet

| Tur | İş | Süre | Çıkış | Konak yükü (1 dk, baş/son) |
|---|---:|---:|---:|---:|
| 1 | 10 | 2216.3 sn | 2 | 14.4 / 11.6 |
| 2 | 10 | 1978.6 sn | 2 | 2.5 / 5.6 |
| 3 | 10 | 1838.9 sn | 2 | 2.0 / 5.9 |
| 4 | 20 | 1835.2 sn | 2 | 2.9 / 3.6 |

=== ZAMAN RAPORU: duvar saati 27 dk 21 sn · 225 kapı · kapı toplamı 4 sa 05 dk 27 sn · derleme/diğer 00 dk 36 sn ===

| Yeni kapı | -j10 #1 | -j10 #2 | -j10 #3 | -j20 |
|---|---:|---:|---:|---:|
| calistir_x86_acilis_kaydi | 52.13 sn | 63.74 sn | 83.79 sn | 124.01 sn |
| calistir_x86_ag_dayaniklilik | 62.34 sn | 76.09 sn | 88.53 sn | 82.40 sn |
| calistir_x86_dsdt | 31.37 sn | 36.91 sn | 54.56 sn | 74.80 sn |
| calistir_x86_erken_gop | 43.67 sn | 53.10 sn | 71.09 sn | 111.03 sn |
| calistir_x86_kabuk_gecmisi | 39.72 sn | 48.54 sn | 55.66 sn | 90.27 sn |
| calistir_x86_kalici_ev | 36.42 sn | 49.53 sn | 57.48 sn | 94.08 sn |
| calistir_x86_kok_guvenligi | 32.30 sn | 41.27 sn | 52.41 sn | 80.95 sn |
| calistir_x86_pc_genis | 122.71 sn | 128.56 sn | 110.47 sn | 251.16 sn |
| calistir_x86_rtc_fat | 22.50 sn | 29.88 sn | 38.25 sn | 57.29 sn |
| calistir_x86_tani_imaji | 16.10 sn | 17.89 sn | 20.69 sn | 24.05 sn |
| calistir_x86_usb_cikar_tak | 37.10 sn | 43.81 sn | 54.52 sn | 90.10 sn |
| calistir_x86_usb_cok_uc | 42.25 sn | 33.14 sn | 41.75 sn | 71.75 sn |
| calistir_x86_usb_matris | 78.33 sn | 69.07 sn | 88.81 sn | 141.14 sn |

- Tur 1, `calistir_bm_x86_cok_surec_hesap`. Hesap 552 zaman diliminde tamamlandı. Seri kayıtta kapanış geçmişini yazarken USB zaman aşımı görüldü. Konuk kirli FAT bağını koruyarak kabuğa döndü, QEMU beş saniyede kapanmadı. Bağımsız tekrar rc=0.
- Tur 1, `calistir_bm_x86_cok_surec_cocuk`. C çekirdeğinde ilk ELF açılırken konuk USB zaman aşımı verdi. Self-host ile on açılış tamamlandı. Bağımsız tekrar rc=0.
- Tur 1, `calistir_kem_os_pc_matris_mbr`. C ile SATA/PS2/4 GiB/4 vCPU hücresinde QEMU zaman aşımı oldu. Matrisin öteki hücreleri ilerledi. Bağımsız tekrar rc=0.
- Tur 1, `calistir_bm_x86_ag_iki`. Pcap kayıtlarında 1 MiB iki yönde eksiksizdi. ARM diskinde yalnız ilk 17 sektör eşleşti. Bağımsız tekrar rc=0.
- Tur 2, `calistir_bm_x86_http`. Sekizinci yerel HTTP istemcisine yanıt başlığı gelmeden konuk FIN gönderdi. Self-host pcap kaydında sekiz GET ve sıfır yanıt baytı vardı. Bağımsız tekrar rc=0.
- Tur 3, `calistir_bm_x86_ag_iki`. ARM ve x86 arasında 1 MiB her iki yönde içerik doğrulamasından geçti. ARM virtio diskinde ilk farklı bayt 670.208 (1.309 sektör) çıktı. Bağımsız tekrar rc=0.
- Tur 4, `calistir_arm_smp`. TCG/GICv2 ve sekiz vCPU ile seri/QMP 50,4–74,2 Hz, konak/QMP 49,3–79,3 Hz ölçüldü. Kapının aralığı 75–125 Hz. Bağımsız tekrar rc=0.
- Tur 4, `calistir_arm_smp_paralel`. Dört ARM KVM sürecinde hızlanma 0,927 kat çıktı. Kabul eşiği 1,50 kat. Bağımsız tekrar rc=0.
- Tur 4, `calistir_bm_x86_ag_iki`. İki yönde de 1 MiB TCP içeriği doğru. ARM diskinde ilk farklı bayt 843.776. QMP d0 üzerinde 1.658 yazma, sıfır başarısız ve sıfır geçersiz yazma ölçtü. Bağımsız tekrar rc=0.

=== ZAMAN RAPORU: duvar saati 04 dk 01 sn · 1 kapı · kapı toplamı 04 dk 01 sn · derleme/diğer 00 dk 00 sn ===
       04 dk 01 sn  %100.0  calistir_x86_usb_cikar_tak  ⚠ BÜTÇE (241.000 sn > 240 sn)
  disk: build/d21/19 8.1M · boş 293 GiB

| Tur | Tamamlanan farklı kapı | Kırmızı kapı | Yeni x86 kapıları, geçen/toplam |
|---:|---:|---:|---:|
| 1 | 237 | 4 | 13/13 |
| 2 | 237 | 1 | 13/13 |
| 3 | 237 | 1 | 13/13 |
| 4 | 237 | 3 | 13/13 |

İlk -j10 turunda çok süreçli hesap kapısı sonuç ve çıkış kodu doğrulamasını geçti. Self-host çekirdeğinin dördüncü açılışında 552 zaman dilimi ölçüldü. Saklanan seri kayıt ardından `UYARI gecmis usb zaman asimi`, `UYARI kapanis kaydi veri bolumu ayrildi`, `HATA FAT32 kesik yazma; kirli bayrak korundu` ve yeni bir `KABUK_HAZIR` gösterdi. Kapanış kodunu bekleyen konak beş saniyede zaman aşımına uğradı. Konuğun hesap sonucunu üretmesi ile USB yazımının tamamlanması ayrı ayrı gözlendi. BOT tamamlamasının neden gelmediğini bu seri kayıt tek başına açıklamıyor.

Aynı turdaki çocuk süreç kapısında C çekirdeği ilk kullanıcı ELF’ini USB’den açarken seri hatta `HATA usb zaman asimi` yazıp kabuğa döndü. Bu açılışta gerçek bir QMP sökme işlemi yoktu. Self-host tarafında on açılışın hepsi 100 çocuk, dosya tanımlayıcısı yalıtımı ve kapanış denetimlerini geçti. Bu hata ilk kapıdaki gibi hesap doğrulaması veya beş saniyelik QEMU kapanış süresiyle sınırlı değil.

MBR PC matrisinde C çekirdeğinin SATA/PS2/4 GiB/4 vCPU hücresinde QEMU süre sınırı doldu. Aynı matris sonraki hücrede aynı seri dosyasını yeniden kullandığı ve istisnanın yalnız ilk 350 karakterini yazdığı için bu hücrenin son konuk mesajı ayırt edilemedi. İlk turdan sonra kapanış kâhini beş saniyeyi koruyarak süre aşımına ilgili açılışın son 230 seri baytını ekleyecek şekilde düzeltildi.

İki konuk ağ kapısında ARM KVM yine `[43] AG TCP HATA` verdi. Her iki konuğun bağımsız pcap kaydında FIN/ACK tamamlandı. ARM→x86 ve x86→ARM yönlerinde 1.048.576’şar bayt aynı SHA256 değerini verdi (`a4a3ec30d6388244ded06c36c1c7f501ee42fd7940c04350c6e367a644220313`). Aynı oturumun sıfırdan hazırlanmış ARM virtio-blk imajında LBA 256’dan başlayarak yalnız ilk 17 sektör beklenen veriyle eşleşti. İlk farklı bayt 8.704’tü. `arm_ag_akisi_sur` TCP kapanışından sonra `arm_ag_kaydet` sonucunu döndürüyor. Ölçülen hata bu oturumda ARM diske kayıt sırasında çıktı. Disk durum baytı ile used.idx yoklama zaman aşımı seri kayıtta ayrı raporlanmadığı için bu ikisi arasındaki neden henüz açık.

İkinci -j10 turunda HTTP sunucu kapısının C koşumu sekiz eşzamanlı istemciyle geçti. Self-host sunucusunda yerel pcap sekiz ayrı GET isteği ve her bağlantıda sıfır HTTP yanıt baytı gösterdi. Sekizinci akışta tam başlık 0,060 sn’de geldi, konuk 1,156 sn’de SYN-ACK’i yineledi, 34,351 sn’de veri olmadan FIN gönderdi. Konuğun seri kaydındaki son satır `HTTP dinliyor 9131` idi. Konuk alım halkası ile TCP durumunun hangisinin bu paketleri işleyemediğini bu kayıttan ayırmak mümkün olmadı.

Üçüncü -j10 turunda disk karşılaştırması iki konuklu ağ kapısında ilk farklı baytı doğrudan 670.208 olarak verdi. Tam 1.309 sektör beklenen içerikteydi. ARM pcap akımları iki yönde yeniden 1 MiB ve aynı a4a3ec30… SHA256 ile doğrulandı. Birinci turda 17, üçüncü turda 1.309 sektör yazılabilmesi başarısızlığın sabit bir ağ paketine ya da sabit bir LBA’ya bağlı olmadığını gösteriyor.

-j20 turunda her iki akımın 1 MiB SHA256 değeri yine a4a3ec30… çıktı. ARM imajında 1.648 doğru sektörün ardından ilk farklı bayt 843.776 idi. QMP d0 sayacı 1.658 yazma işlemi / 848.896 bayt, sıfır başarısız ve sıfır geçersiz yazma bildirdi. Virtio isteği başına kullanılan konuk bekleme döngüsünün bitişi ile used.idx yayım sırasını ayırt etmek için aynı olayda konuk dönüş kodu ve vring başları gerekir.

## Bölüm 20 — Dalga 21 mimari, test ve donanım belgelerini tamamla

Mimari, test altyapısı, ağ ve USB olay belgeleri güncellendi. Her bölümün çalıştırılan kapıları, sabotajları ve süreleri ilerleme ve bulgu dosyalarında toplandı.
Belgedeki yerel bağlantılar doğrulandı. Bir kopyada KEMGU_OS_Sabotaj_Envanteri.md bağlantısı bozulunca denetim kayıp dosyayı bildirdi ve rc=1 döndü.

### Kalan donanım ölçümleri

| Açık soru veya varsayım | Ayırt edecek ölçüm |
|---|---|
| HP’de S5’i hangi DSDT özelliği engelledi? | Yeni tanı imajıyla `ACPI_DSDT` adresini, uzunluğunu ve UEFI tipini kaydedip `kapat` sonrasında güç durumunu gözleyin. Q35’te 94.029 baytlık DSDT, yüksek adres için de sentetik harita sınandı. |
| ASUS’ta EFI devir satırından sonra nerede duruluyor? | Stub’un son satırı, GOP tanımı, istisna ekranındaki RIP ve ADIM ile varsa açılış günlüğünü birlikte alın. Sabit çekirdek adreslerinin firmware yerleşimiyle çakışması bir varsayımdır. |
| 4 GiB üzerindeki GOP tamponuna gerçek ekran erişilebiliyor mu? | Stub’un bildirdiği fiziksel taban ve maske ile görünür renkleri aynı donanım açılışında karşılaştırın. Standart QEMU VGA 32 bit BAR kullandı. |
| HP’de FAT dosya tarihi neden 2016-05-12 göründü? | Aynı açılışta firmware saatini, kabuğun `saat` çıktısını ve ardından yazılan dosyanın ham FAT damgasını alın. |
| RTL8153/AX88179 hangi arayüzü ve bağlantı bildirimini sunuyor? | Adaptör örneğinin sürümüyle birlikte yapılandırma ve arayüz tanımlayıcılarını, kablo kopup geri geldiğinde bildirimi ve DHCP sonucunu kaydedin. QEMU usb-net kira yenilemesi kabuk komutuyla ölçüldü. |
| Veri bölümü hazır olmadan oluşan bir istisna diskte bulunabilir mi? | Erken istisna için GOP fotoğrafı ve seri kayıt alın. Kalıcı günlük için veri bölümünün doğrulanmış ve yazılabilir olması gerekir. |
