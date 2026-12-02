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
