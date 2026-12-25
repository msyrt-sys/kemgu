# Dalga 101 · H3 ve H5

## A · Eşzamanlı erişimler

[Dalga 99 dosya envanteri](codex99_bulgular.md) üzerine taban a49e41cb.
UEFI kabuğunu test/bm_x86_uefi_harness.sh içindeki RT listesi, heap bağı ve
`--tahliye --mimari x86_64-none` ile, ARM OS'yi kem_os_comb listesi,
ARM heap bağı ve `--mimari arm64` ile ölçtüm. `tools/smp_ap_erisim.py`
x86'da 110 işleve ulaştı. Dört kontrolün doğrudan başvuru sayıları
4, 9, 2 ve 2. AP'den erişilen kontrol ve bölge parametreli işlev sayısı sıfır.

Aşağıda aynı aracın grafiğine IRQ ve dil görevi kökleri eklendi.
IRQ için zaman, APIC, PS/2, disk ve IPI girişleri, görev için trampolin,
başlatma, birleştirme, kanal gönderme/alma ve ayırıcı girişleri kullanıldı.
ARM AP kökü kem_arm_ap. Ulaşılan işlev sayıları ARM'de 112/34/57,
x86'da 110/26/97 (AP, IRQ, görev). 514 küresel adın 78'i bu kümelere
girdi. [Tam başvuru dizini](codex101_erisim.md) kalan adayları da gösterir.
İşlev adresini almak gerçek çağrıdan daha geniş bir küme verir. Dolaylı
çağrı hedefleri ve sabit adresler eksik kalabilir. Çizgi erişim kanıtı
bulunmadığını gösterir. Kapılar ilgili yolu çalıştırır, yarışsızlık ispatı sunmaz.

|Alan veya halka|Yazar → okur|ARM64|x86|Kapı (calistir_ önekiyle)|
|---|---|---|---|---|
|KG_PSP, KG_OLU, KG_AKTIF, KG_G1/G2|kurucu, görev ve zaman IRQ → zamanlayıcı, ana görev|kurulumda IRQ maskesi, sayaçlar açık|aynı|bm_arm_gorev_bellek, bm_x86_gorev_bellek|
|KG_PSP+1024, görev başına dört sözcük|kg_baglam_degis → seçilen görev|IRQ maskesi|IRQ maskesi|bm_arm_gorev_bellek, bm_x86_gorev_bellek|
|görev kaydı +32/+40|trampolin → birleştir|bitti yayını IRQ maskeli|aynı|bm_arm_gorev_bellek, bm_x86_gorev_bellek|
|kanal baş, son ve hücreler|gönderici ve alıcı → karşı uç|açık, tek üretici denetlenmiyor|aynı|bm_arm_gorev_bellek, bm_x86_gorev_bellek (tek çift)|
|kas_kayitlar +128 ve kas_ppi_iz satırları|yerel PPI → BSP|çekirdek başına sayaç, yayın/edinme|—|arm_smp|
|AP iş yuvası|kas_is_ver → kem_arm_ap|yayın/edinme, ikinci dağıtıcı açık|—|arm_smp_kilit|
|AP kayıt sayfası ve iş nesli|BSP → AP, tamamlanma ters yönde|—|açık, tek dağıtıcı varsayımı|bm_x86_smp_kilit|
|TLB ve IPI istekleri|başlatıcı → IPI, onay ters yönde|çekirdek başı, eşzamanlı dağıtıcı açık|aynı|arm_smp_tlb, bm_x86_smp_tlb|
|süreç hazır kuyruğu ve bağlam|dağıtıcı ve AP → işçi|KAP_KUYRUK, sahiplik için açık|kxs_smp_isci, açık|arm_smp_surec, bm_x86_smp_surec|
|PS/2 iki halka|IRQ1/12 → kabuk|—|BSP'ye yönlendirme, tek tüketici açık|x86_usb_cikar_tak|
|VirtIO blok ve ağ virtqueue|sürücü ve aygıt → karşı taraf|DMA bariyeri, çok görev açık|aynı|kem_os_arm, kem_os_x86|
|xHCI olay ve aktarım halkaları, AHCI komutları, NVMe SQ/CQ|aygıt ve kabuk → tüketici, IRQ → kesme tablosu|—|tek sürücü varsayımı açık|x86_usb_cikar_tak, usb_yuk|
|kdl_profil_tablo, kdl_dilim_etkin|LAPIC/PIT → örnekleyici ve süreç kodu|—|tek yazar açık|bm_x86_smp_tik|

### IRQ, AP ve görev köklerinden görülen küreseller

|Ad|Yazan|Okuyan|Adres/asm|ARM64|x86|Koruma|Kapı|
|---|---|---|---|---|---|---|---|
|acpi_mwait_c1|uefi_islemci_guc_kaydet|kd_donanim_bilgisi, kem_ap_giris|—|—|AP|açık|bm_x86_smp_kilit|
|av_bagli_disk|av_oturum_baslat, ko_fat_kabuk|afd_sonlandir, afd_vekil|—|AP|—|açık|arm_smp|
|bm_cevrim_us|ag_l3_kur, bm_gc_bekle, dma_frekans, surucu_init_son, uefi_apic_kur, uefi_hpet_kalibre|ag_l3_kur, ag_us, bd_baglanti_bekle, bm_gc_bekle, dma_frekans, kem_uart_bos_bekle, kis_panik_ahci_komut, surucu_init_son|—|—|AP, görev|açık|bm_x86_smp_kilit|
|ekran_panik_taban|uefi_bellek_kur_ic|ekran_panik_kur, kdl_panik|—|—|AP, görev|açık|bm_x86_smp_kilit|
|kaf_yonetim|—|av_izleme_sayac, kaf_ayir, kaf_iade, kaf_kur, kat_esle, kat_kaldir, smp_heap_ayir, smp_heap_iade|kaf_kur|AP, görev|—|açık|arm_smp|
|kah_hazir|—|kah_kilit_asimi, kah_panik|kah_vektor_kur|AP, görev|—|açık|arm_smp|
|kak_tek_sira|—|—|kak_sira_adresi|AP, görev|—|açık|arm_smp|
|kap_lapic|kap_taban_yaz|ag_intx, ag_msix, bd_msi_ac, bd_nvme_kesme, bd_zil_bekle, guc_sci_kur, hda_msi_ac, ipi_iste_alan, kabuk, kdl_xhci_irq, kem_ap_giris, kh_kur, smp_ap_bekle, smp_ap_saat_dilim, smp_ap_saat_kur, smp_baslat, smp_icr_bekle, smp_icr_yaz, smp_is_bildir|—|—|AP|açık|bm_x86_smp_kilit|
|kap_lapic_tik|kdl_apic_timer_irq|kdl_apic_timer_irq|—|—|IRQ|açık|bm_x86_gorev_bellek|
|kap_pit_tik|kdl_apic_pit_irq, uefi_apic_kur|kdl_apic_pit_irq|kap_pit_oku|—|IRQ|açık|bm_x86_gorev_bellek|
|kap_tsc_ms|uefi_apic_kur, uefi_hpet_kalibre|bd_panik_usb_aktar, bd_zil_bekle, guc_kapat, ipi_bekle, kabuk, kd_bilgi, kd_donanim_bilgisi, kd_iz_ozet, kd_saat_kaymasi, kd_sistem_durum, ks_mikrosaniye, kzs_bos_kayit, kzs_iptal, smp_baslat, smp_gecik_us, smp_icr_bekle, smp_kilit_al, uefi_apic_kur, uefi_hpet_kalibre|—|—|AP, görev|açık|bm_x86_smp_kilit|
|kas_adet|—|kah_panik_isle, kap_kos, kas_durus_yolla, kas_ipi_cagir, kas_sgi_isle, kas_tik_ornekle, kas_yerel|kas_baslat|AP, IRQ, görev|—|açık|arm_smp|
|kas_kayitlar|—|gb_eski_main, kah_panik_isle, kap_kos, kas_durus_yolla, kas_ipi_cagir, kas_sgi_isle, kas_tik_ornekle|kas_baslat|IRQ|—|açık|arm_smp|
|kas_ppi_iz|—|kas_tik_ornekle|kas_ppi_baslat, kas_ppi_ornek|IRQ|—|yayın/edinme|arm_smp|
|kem_bos|kem_heap_ayir, kem_heap_iade, kem_heap_kur|av_izleme_sayac, kd_canli_heap, kem_heap_ayir, kem_heap_iade|—|AP, görev|görev|ayırıcı kilidi / IRQ maskesi|arm_smp, bm_x86_gorev_bellek|
|kem_bump|kem_heap_ayir, kem_heap_kur|av_izleme_sayac, kem_heap_ayir, kem_heap_kullanimi, kxs_heap_iz|—|AP, görev|görev|ayırıcı kilidi / IRQ maskesi|arm_smp, bm_x86_gorev_bellek|
|kem_dil_canli|kdl_gorev_basla_kapanis, kdl_gorev_birlestir|kdl_gorev_basla_kapanis, kdl_gorev_birlestir|—|görev|görev|açık|bm_arm_gorev_bellek, bm_x86_gorev_bellek|
|kem_global_bolge|afd_vekil, arf_png_hazir, arf_tara_hazir, av_http_al, kdl_global_bolge_al, kg_baglam_degis|afd_vekil, arf_png_hazir, arf_tara_hazir, av_http_al, kdl_global_bolge_al, kg_baglam_degis|—|AP, IRQ|IRQ|IRQ bağlam takası|arm_smp, bm_x86_gorev_bellek|
|kem_gorev_no|kem_preempt_baslat, kg_baglam_degis|kdl_bolge_olustur, kdl_gorev_birlestir, kem_bolge_benim|—|AP, IRQ, görev|IRQ, görev|IRQ bağlam takası|arm_smp, bm_x86_gorev_bellek|
|kem_paktif|kem_preempt, kem_preempt_baslat|kem_gorev_bitir, kem_preempt, kem_syscall_temel|—|IRQ, görev|IRQ, görev|açık|bm_arm_gorev_bellek, bm_x86_gorev_bellek|
|kem_psayi|kem_gorev_olustur, kem_gorev_olustur_el0, kem_preempt_baslat|kem_gorev_olustur, kem_gorev_olustur_el0, kem_preempt, kgk_testi|—|IRQ, görev|IRQ, görev|açık|bm_arm_gorev_bellek, bm_x86_gorev_bellek|
|kem_son|kem_heap_kur|av_izleme_sayac, kem_heap_ayir|—|AP, görev|görev|ayırıcı kilidi / IRQ maskesi|arm_smp, bm_x86_gorev_bellek|
|kem_tah_aktif_R|kdl_tahliye_dongu_gir, kg_baglam_degis|kdl_tahliye_aktif_al, kdl_tahliye_yukselt_basla, kg_baglam_degis|—|IRQ|IRQ|IRQ bağlam takası|bm_arm_gorev_bellek, bm_x86_gorev_bellek|
|kem_tah_son_yeni|kem_tah_tasi, kg_baglam_degis|kdl_tahliye_dizi, kg_baglam_degis|—|IRQ|IRQ|IRQ bağlam takası|bm_arm_gorev_bellek, bm_x86_gorev_bellek|
|kem_tah_yigin_ust|kdl_tahliye_dongu_gir, kg_baglam_degis|kdl_tahliye_ust_al, kdl_tahliye_yukselt_basla, kg_baglam_degis|—|IRQ|IRQ|IRQ bağlam takası|bm_arm_gorev_bellek, bm_x86_gorev_bellek|
|kem_tani_canli|kabuk, main|kabuk, kem_uart_bayt, main|—|—|AP, görev|açık|bm_x86_smp_kilit|
|kem_tik|kdl_apic_timer_irq, kdl_irq_isle, kdl_kesme_isle|kdl_apic_timer_irq, kdl_irq_isle, kdl_kesme_isle|kem_tik_oku|IRQ|IRQ|açık|bm_arm_gorev_bellek, bm_x86_gorev_bellek|
|kem_timer_aralik|kdl_timer_baslat|arf_ilk_girdi, av_masa_yurut, kas_baslat, kdl_irq_isle, kdl_timer_baslat|—|IRQ|—|açık|bm_arm_gorev_bellek, bm_x86_gorev_bellek|
|kem_uart_crlf|kb_tek_komut|kem_uart_bayt|—|—|AP, görev|açık|bm_x86_smp_kilit|
|kem_uart_durum|kem_uart_efi, kem_uart_var|kem_uart_var|—|—|AP, görev|açık|bm_x86_smp_kilit|
|kem_uart_once_cr|kem_uart_bayt|kem_uart_bayt|—|—|AP, görev|açık|bm_x86_smp_kilit|
|kem_uart_pci_port|kem_uart_pci_kur|hazir, kem_uart_pci_yaz, kem_uart_son_gunluk, kis_rx_hazir, kis_rx_oku|—|—|AP, görev|açık|bm_x86_smp_kilit|
|kem_uart_port|kem_uart_efi|kem_uart_bayt, kem_uart_efi, kem_uart_ham_yaz, kem_uart_pci_kur, kem_uart_var, kis_rx_hazir, kis_rx_oku|—|—|AP, görev|açık|bm_x86_smp_kilit|
|kesme_tablo|uefi_apic_kur|ag_intx, ag_msix, bd_msi_ac, bd_msi_komut, bd_nvme_init_durdur, bd_nvme_kesme, guc_sci_kur, hda_msi_ac, kd_kesme_rapor, kdl_disk_irq, kesme_ayir, kesme_birak, kesme_geldi, kesme_kaydet, uefi_apic_kur|—|—|IRQ|açık|bm_x86_gorev_bellek|
|kg_baglam_kuruldu|kg_baglam_sifirla|kg_baglam_sifirla|—|görev|görev|açık|bm_arm_gorev_bellek, bm_x86_gorev_bellek|
|kgic_cpu|kgic_kur|kgic_eoi, kgic_iar, kgic_v2_yerel_kur|—|AP, IRQ|—|açık|arm_smp|
|kgic_dist|kgic_kur|kas_ipi_kur, kas_ppi_kaydet, kgic_sgi_gonder, kgic_v2_yerel_kur|—|AP, IRQ|—|açık|arm_smp|
|kgic_surum|kdl_kesme_kur|arf_ilk_girdi, av_masa_yurut, gb_eski_main, kas_baslat, kas_ipi_kur, kas_ppi_kaydet, kdl_timer_baslat, kem_arm_ap, kgic_eoi, kgic_iar, kgic_sgi_gonder|—|AP, IRQ|—|açık|arm_smp|
|kgun_adet|kgun_ekle|ag_gunluk_adim, kabuk, kd_gunluk, kd_log_goruntu, kd_seri_gunluk_adim, kdl_panik, kem_uart_pci_kur, kem_uart_son_gunluk, kgun_ekle, kgun_son_duzey, kis_panik_ozet|—|—|AP, görev|açık|bm_x86_smp_kilit|
|kgun_adres|kgun_kur|ag_gunluk_adim, kd_seri_gunluk_adim, kdl_panik, kem_uart_son_gunluk, kgun_duzey_oku, kgun_duzey_yaz, kgun_ekle, kgun_oku, kis_panik_ozet|—|—|AP, görev|açık|bm_x86_smp_kilit|
|kgun_bas|kgun_ekle|kgun_duzey_oku, kgun_duzey_yaz, kgun_ekle, kgun_oku|—|—|AP, görev|açık|bm_x86_smp_kilit|
|kgun_donuk|kdl_panik|kgun_ekle|—|—|AP, görev|açık|bm_x86_smp_kilit|
|kgun_dusen|kgun_ekle|kd_log_goruntu, kgun_ekle|—|—|AP, görev|açık|bm_x86_smp_kilit|
|kgun_taban|kgun_ekle|ag_gunluk_adim, kabuk, kd_seri_gunluk_adim, kgun_ekle|—|—|AP, görev|açık|bm_x86_smp_kilit|
|kgun_uzun|kgun_ekle|kgun_ekle, kgun_son_duzey|—|—|AP, görev|açık|bm_x86_smp_kilit|
|kis_ileti_aktif|kis_ileti_basla|kis_ileti_basla|—|—|AP, görev|açık|bm_x86_smp_kilit|
|kis_ileti_n|kis_ileti_basla, kis_ileti_bayt|kis_ileti_bayt|—|—|AP, görev|açık|bm_x86_smp_kilit|
|kis_panik_clb|kd_panik_esp|kis_panik_diske|—|—|AP, görev|açık|bm_x86_smp_kilit|
|kis_panik_dma|kd_panik_esp|kis_panik_diske|—|—|AP, görev|açık|bm_x86_smp_kilit|
|kis_panik_lapic|smp_baslat|kem_panik, kis_panik_gir|—|—|AP, görev|açık|bm_x86_smp_kilit|
|kis_panik_lba|kd_panik_esp|kis_panik_diske|—|—|AP, görev|açık|bm_x86_smp_kilit|
|kis_panik_port|kd_panik_esp, kis_panik_diske|kis_panik_diske|—|—|AP, görev|açık|bm_x86_smp_kilit|
|kis_panik_usb|kd_panik_esp, kis_panik_diske|kis_panik_diske|—|—|AP, görev|açık|bm_x86_smp_kilit|
|ps2_irq12_sayi|kdl_ps2_irq|kdl_ps2_irq|—|—|IRQ|açık|x86_usb_cikar_tak|
|ps2_irq1_sayi|kdl_ps2_irq|kdl_ps2_irq|—|—|IRQ|açık|x86_usb_cikar_tak|
|ps2_irq_fare|ps2_kesme_kur|ps2_halka_koy, ps2_kesme_bekle, ps2_kesme_fare_oku, ps2_kesme_fare_var, ps2_kesme_kayip, ps2_kesme_kur|—|—|IRQ|açık|x86_usb_cikar_tak|
|ps2_irq_hata|ps2_aux_yanit, ps2_halka_koy|ps2_aux_yanit, ps2_halka_koy|ps2_kesme_hata_oku|—|IRQ|açık|x86_usb_cikar_tak|
|ps2_irq_klavye|ps2_kesme_kur|ks_uyandir, ps2_halka_koy, ps2_kesme_bekle, ps2_kesme_kayip, ps2_kesme_klavye_oku, ps2_kesme_kur, ps2_tus_var|—|—|IRQ|açık|x86_usb_cikar_tak|
|smp_ap_kayitlari|smp_baslat|ipi_kutusu, kem_ap_giris, kzs_cpu, smp_alan_bos, smp_alan_kullaniyor|—|—|AP, IRQ|açık|bm_x86_smp_kilit|
|smp_bellek_kilitleri|smp_baslat|kzs_kilit, smp_bellek_kilit_al, smp_bellek_kilit_birak|—|—|AP, görev|açık|bm_x86_smp_kilit|
|smp_bos_tablo|smp_baslat|kzs_bos_kayit, smp_ap_bekle|—|—|AP|açık|bm_x86_smp_kilit|
|smp_cekirdek_sayisi|smp_kesfet_madt, uefi_apic_kur|kzs_is, smp_apic_kimligi, smp_baslat|—|—|AP|açık|bm_x86_smp_kilit|
|smp_cevrimici|smp_baslat|ipi_hepsine, ipi_kutusu, kb_tek_komut, kd_cpu_kimlik, kd_donanim_bilgisi, kd_donanim_satirlari, kd_surec_durumu, ks_adim, ks_sinyal_ilet, ks_sinyal_komut, ks_sinyalle_sonlandir, ksv_sistem_olcum, kxs_hizmet, kzs_baslat, kzs_kayit, kzs_kaynak, kzs_olcu, kzs_sec, kzs_yakinlik, smp_alan_bos, smp_cevrimici_say, smp_tlb_tamamla, uefi_apic_kur|—|—|AP, IRQ|açık|bm_x86_smp_kilit|
|smp_is_nesli|kzs_koy|kzs_koy|smp_ap_mwait, smp_is_nesli_oku|—|AP|açık|bm_x86_smp_kilit|
|smp_kilit_zaman_asimi|—|—|kilit_gecikme|—|AP, görev|açık|bm_x86_smp_kilit|
|smp_kimlik_sayfasi|smp_kesfet_madt, uefi_apic_kur|smp_apic_kimligi|—|—|AP|açık|bm_x86_smp_kilit|
|smp_lapic_periyodu|uefi_apic_kur|smp_ap_bekle, smp_ap_saat_dilim, smp_ap_saat_kur|—|—|AP|açık|bm_x86_smp_kilit|
|smp_mwait_adet|—|kd_donanim_bilgisi|smp_ap_mwait|—|AP|açık|bm_x86_smp_kilit|
|smp_zaman_kanca|kzs_baslat|kzs_baslat, smp_ap_bekle|smp_ap_is_dene|—|AP|açık|bm_x86_smp_kilit|
|vblk_dma|kem_platform_kur, uefi_bellek_kur_ic|av_tani_panik_yaz, vblk_data_oku, vblk_data_yaz, vblk_flush, vblk_gonder, vblk_kuyruk_kur, vblk_zincir|—|AP|—|açık|arm_smp, bm_x86_gorev_bellek|
|vblk_h5|vblk_h5_kapat|ab_bolumler, vblk_kuyruk_kur, vblk_yaz|—|AP|—|açık|arm_smp, bm_x86_gorev_bellek|
|vblk_h5_ilk|ab_h5_bolum, vblk_h5_kapat|vblk_yaz|—|AP|—|açık|arm_smp, bm_x86_gorev_bellek|
|vblk_h5_ret|vblk_yaz|vblk_yaz|—|AP|—|açık|arm_smp, bm_x86_gorev_bellek|
|vblk_h5_son|ab_h5_bolum, vblk_h5_kapat|vblk_yaz|—|AP|—|açık|arm_smp, bm_x86_gorev_bellek|
|vblk_h5_taban|ab_h5_bolum, vblk_h5_kapat|vblk_yaz|—|AP|—|açık|arm_smp, bm_x86_gorev_bellek|
|vblk_kilitli|vblk_gonder, vblk_kuyruk_kur|vblk_data_yaz, vblk_flush, vblk_oku, vblk_yaz|—|AP|—|açık|arm_smp, bm_x86_gorev_bellek|
|vblk_ozellikler|ko_virtio_durdur, vblk_kuyruk_kur|ab_h5_bolum, vblk_flush, vblk_kuyruk_kur, vblk_salt_okunur|—|AP|—|açık|arm_smp, bm_x86_gorev_bellek|
|vblk_reset_asimi|ko_virtio_durdur|vblk_bul, vblk_kur|—|AP|—|açık|arm_smp, bm_x86_gorev_bellek|

## B · Kayıt ve yığın

ARM64 taban koçanında 16 kesmede 65 sözcük değişti. AP kullanıcı süreçlerinin
ayrı FP çerçevesi genel IRQ yolunu kapsamıyordu. Artık genel kayıtların
altında 528 bayt var. SP ayarı, 16 çift, iki durum yazmacı, iki yükleme veya
saklama ve işleyici için iki sıfırlama ile giriş 23, çıkış 21 talimat.
x86'da 512 baytlık FXSAVE64 alanı, girişte 3, çıkışta 2 talimat kullanılıyor.
Görev değişimli PIT yolunda ayrıca genel çerçevenin adresi hesaplanıyor.
Bunlar statik talimat sayıları, çevrim ölçümü değil. Sentetik görevler de
aynı alanı başlatır. Dönmeyen paniklerde geri yükleme yok.

Deney 2²¹ tur SIMD ve skaler çift duyarlıklı toplama yapar. Başlangıçta
farklı bit desenleriyle bütün yazmaçları yükler. Kesme içinde sistem çağrısı
yapar, işleyicilerde bütün vektörleri ve durum yazmaçlarını bozar. Kesmesiz
referans ile karşılaştırma ham sözcükler üzerindendir. İç içe girişte ölçülen
SP farkı işleyicinin çağırdığı bütün işlevlerin en derin noktasını vermez.
Dil görevlerinde kesme aynı yığını kullanır. Desen taraması ilk çerçeveyi
ve kesmeyi kapsar. Alt sözcük nöbetçisi kontrol noktalarında bozulmayı
saptar. Üzerinden atlanan yazıları ya da donanımın çerçeve kuramamasını
önleyemez. Ana yığın için deney imajındaki giriş kodu, ilk çağrıdan önce 16 KiB
alanın tamamını boyar. IRQ içindeki SVC ile bu alanın ARM64'te 1744,
x86'da 1472 baytına kadar yazıldı. SVC önündeki SP farkı 1568 ve
1328 bayt. ARM64 ölçümünde D8–D15'i çağırana geri vermek için ek
64 bayt ayrıldı. Bu deney ikinci bir donanım IRQ'sunun iç içe gelmesini
sınamaz.

SMP işçisi girişinde ana ve ek işlemciler kendi yığınlarının boş kısmını
kesme maskeliyken boyar. Etkin SP'nin 128 bayt altına dokunulmaz. Bu pay
ölçüme dahildir. Çıkışta desen tamamen silinmişse konuk panik verir.
QMP, CPU başına yazılmış sonucu okur. ARM64 KVM'de 2 ve 4 CPU'da ana
işçi 1072, her AP 1056 bayt. x86 UEFI TCG'de 1304 ve 504 bayt.
Bunlar bu iş yükünde gözlenen değerlerdir. Ayrı panik IST ve EL0
yığınlarının en derin kullanımı ölçülmedi. x86 panik yolundaki mevcut
`kis_ist_denetle` alt sınır kontrolü korunuyor.

## C · Kanallar ve görevler

### C101-001 · Yerleşik kanal çok uçlu kullanımda duruyor (açık)

DT-ES-001 gönderirken yer, alırken öğe beklemeyi tanımlar. DT-ES-004 uç
yönünü denetler. İkinci üretici veya tüketici yasaklanmıyor. Çekirdek
uygulaması `runtime/kem_heap.kem` içindeki kdl_kanal_gonder/al ise sınama,
hücre erişimi ve indis yayınını ayrı ayrı yapıyor. Araya giren ikinci
görev aynı indisi görebilir. Doğrudan dil yerleşikleriyle 1/1 temiz,
1/2, 2/1 ve 2/2 her iki mimaride 12.000 kesme boyunca tamamlanmadı.
Bu sınırdaki duruş tek başına kesin kayıp sayısı vermez.

Tekrar için `python3 -B tests/qemu/dalga101.py arm --yerlesik 2 1`.
İkinci göndereni gösteren küçük program aşağıda. Ölçülen koşum,
[aynı çağrıları kullanan konuk](../../tests/qemu/dalga101_yerlesik.kem)
ile sık kesme, ayrı kayıt alanları ve gözlem sınırını da kurar.

```kemgu
işlev yol(k: kanal<tam64>, v: tam64) -> tam64 {
    değişken i: tam64=0;
    iken i<50000 { kanal_gönder(k,v+i); i=i+1; }
    ver i;
}
işlev main() -> tam32 {
    değişken k: kanal<tam64> = kanal_oluştur(257);
    eşleş görev_başlat(|| yol(k,0)) {
        tamam(a) => { eşleş görev_başlat(|| yol(k,50000)) {
            tamam(b) => { değişken i: tam64=0; iken i<100000 { kanal_al(k); i=i+1; } görev_birleştir(b); }
            hata(e) => { }
        } görev_birleştir(a); }
        hata(e) => { ver 1; }
    } ver 0;
}
```

Görev kapsamı heap kaynağını ve derleyiciyi hariç tutuyor. Çekirdekteki
`kg_kanal_*` işlevleri aynı halka işlemlerini kesme maskesi altında
çağırır. Tek BSP'de zamanlanan görevlerle sınırlıdır. Dil yerleşiklerine
otomatik bağlanmaz. Doluluk ve boşlukta yeniden deneme dışarıda yapılır.
Kapanış sonrası yeni gönderim reddedilir, kalan öğeler alınabilir. Dil
belgesinde ayrı bir kapatma işlemi yok. Her üreticinin iletileri her
tüketicide artan sırada olmalı. İki tüketicinin birleşik alım sırası da geçici
imajda maske kalkmadan önce üretici başına beklenen değerle karşılaştırılır. Her kimlik iki kayıt alanının toplamında tam bir kez aranır.

### Görev yuvası ve SMP

Önce 15 görev tutuldu. On altıncı başlatma reddedildi. Biri birleştirilince
yeni görev kurulamadı (`YENIDEN HATA`). Şimdi yalnız birleştirme PSP'yi
sıfırlar, bitmiş ama birleştirilmemiş görev yuvasını korur. Son birleştirme
sonrası tablo ana göreve döner. -7 olağan hata dönüşü olarak doğrulanır.
Panikten kurtarma ve birleştirmeden görev terk etme sınanmadı. Toplam canlı blok sayısına ek olarak her
sayısal birleştirmede bölge, ilk blok, yığın ve görev kaydının dört
adresinin de serbest listeye döndüğü doğrulanır.

ARM64'te bilet kilidi altında tek izinli semafor ve her işçinin yayımladığı
nesli bekleyen bariyer sınandı. Bilet sayıları QMP ile işçi kayıtlarının
toplamına, topoloji DTB ile QMP'ye karşı denetlenir. ARM64 üzerinde on saniye ilerleme
yoksa işçi numarası, beklediği kaynak ve tur raporlanır. Bu semafor ve
bariyer test konuğuna aittir. Aynı işçi gövdesi x86 UEFI konuğunda da kullanıldı. Orada
işlemci listesi MADT, seri günlük ve QMP ile karşılaştırılır. İki mimaride
de bilet sayısı giriş denemelerinin toplamına, kritik bölüm sayısı ise her
çekirdek için tam 100.000 başarılı izne eşit olmalıdır.

## D · Yük altında kapılar

İki turda da her QEMU ile bir `yes >/dev/null` süreci aynı mantıksal
işlemciye bağlandı. Yerel PATH sarmalayıcıları `taskset -c 7 /usr/bin/qemu-system-…`
çağırdı. Kapılar sırayla, `make -j2 calistir_<ad>` ile koştu. İki G76
kapısında ayrıca `-f Makefile -f tests/drivers/Makefile.drivers` kullanıldı.
İlk tur geliştirme sürümünde, ikinci tur ortak tuş yoluyla yapıldı.
Süreler derleme ve önkoşulları da içerir. Yalıtılmış performans kıyası yapılmadı.

|Kayıt|Kapı|1. tur (sn)|2. tur (sn)|İki turdaki gözlem|
|---|---|---:|---:|---|
|G50|bm_x86_tcp_kayip|156|127|Her ikisinde konuk 142, pcap 142. İki yönde 4 MiB ve SHA-256 eşleşti.|
|G56|x86_usb_cikar_tak|33|50|Çıkarma, PS/2 komutu ve yeniden takma tamamlandı.|
|G76|usb_yuk|59|32|Kapanış, fsck ve disk özeti geçti.|
|G76|tcp_coklu|56|28|Sekiz eşzamanlı bağlantı, dokuz FIN, sıfır etkin yuva ve kapanış.|
|G90|arm_smp|68|73|KVM sekiz işlemci dahil PPI ve topoloji kontrolleri geçti.|
|25.12|bm_x86_http|144|142|Tuş beklemesi, aralık ve gzip kontrolleri geçti.|

Her kapıda 2/2 başarı. Geçmişteki altı belirtiyi bu baskıda üretemedim.
Ürün ile test arasında neden atamıyorum. Onarım sonrası 20/20 kanıtı yok.
Tabandaki 4ac2277f zaten iki yönün tekrarlarını kapanıştan sonra sayıyor.
G90'da 5fd02d98 ile gelen ilerleme denetimi kullanıldı. S5 ve tuş zaman
sınırları değiştirilmedi.

`python3 -B tools/yuk/beklemeler.py` taramasında tests/qemu içinde doğrudan
sleep sayısı 12'den 10'a düştü. OVMF seri komutu artık her harfin yankısını
ve harita yenilenince yeni istemi bekliyor. Disk bağlanmamış OVMF kabuğunda
iki komutun yankısı gözlendi. Bu deney betiğin diskten açılmasını sınamaz.
UART akışı işareti ortak bekle ile arar. Menü ve kabuk vuruşları tus.py
üzerinden gider. Zaman aşımında PS/2 indisleri veya HID rapor artışı da
görünür. Ağ gecikme girdileri, saatli ölçümler, sayaç yoklamaları ve
Dalga 100 masaüstü yolları korundu.


## E · Kapılar ve ek havuz

`calistir_bm_arm_es101` ve `calistir_bm_x86_es101` kısa kapılardır.
`python3 -B tests/qemu/dalga101_sabotaj.py` ortak olumsuz deneyleri
koşar. Bütün bozmalar geçici imajda veya sahte sokette kalır.
`es101_8s` aynı matrisleri sekiz saat yineler. Uzun hedef
`test_dayaniklilik` altında kayıtlıdır. Paralel koşumda çalıştırılmadı.

1 kHz kesmenin ilk ısınma örneğinden sonra 512 süre alındı. ARM64'te
CNTV_CVAL ile sanal sayaç farkı, x86'da kip 2 PIT sayacının yeniden
yüklemeden sonraki evresi kullanıldı. Örnek, donanım girişinin ardından
genel ve FP kayıtları saklanınca alınır. PIT tek dönemden uzun gecikmeyi
ayırt edemez. `-icount shift=5` ile ölçülen sanal süredir. Gerçek donanım
ve konak yükü için üst sınır vermez.

|Mimari|p50 (ns)|p99 (ns)|En çok (ns)|
|---|---:|---:|---:|
|ARM64|1824|1824|1824|
|x86_64|1676|1676|1676|
