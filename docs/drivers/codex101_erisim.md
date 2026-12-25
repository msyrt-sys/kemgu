# Dalga 101 · Doğrudan başvurular

[Ölçüm ve sınırlar](codex101_bulgular.md). Köklerden ulaşılamayan küreseller ayrıca listelenir. Adres/asm sütunu dolaylı yazma ya da okumayı ayırt etmez.

|Ad|Yazan|Okuyan|Adres/asm|Birim|
|---|---|---|---|---|
|EKRAN_AYNA_TABAN|uefi_bellek_kur_ic|ekran_ayna_bayt, ekran_ayna_tabani|—|x86|
|KDTB_YIGIN|—|kdtb_ebeveyn|—|ARM64, x86|
|acpi_cst|uefi_islemci_guc_kaydet|kd_donanim_bilgisi, uefi_islemci_guc_kaydet|—|x86|
|acpi_pil_durum|uefi_pil_kaydet|kd_donanim_bilgisi, ksv_masa_durum|—|x86|
|acpi_pil_var|uefi_pil_kaydet|kd_donanim_bilgisi, ksv_masa_durum|—|x86|
|acpi_pil_yuzde|uefi_pil_kaydet|kd_donanim_bilgisi, ksv_masa_durum|—|x86|
|acpi_pss|uefi_islemci_guc_kaydet|kd_donanim_bilgisi, uefi_islemci_guc_kaydet|—|x86|
|acpi_pss_alt|uefi_islemci_guc_kaydet|kd_donanim_bilgisi|—|x86|
|acpi_pss_ust|uefi_islemci_guc_kaydet|kd_donanim_bilgisi|—|x86|
|ag_arac_maske|ag_arac_var|ag_arac_var|—|x86|
|ag_arac_surumu|ag_arac_var|ag_arac_var|—|x86|
|ag_atilan|ag_adres_kuyrugunu_bosalt, ag_bekleyenleri_isle, ag_e1k_al, ag_ecm_al, ag_ip6_girdi, ag_ip_cik, ag_l3_girdi, ag_parca_girdi, ag_rtl_al, ag_udp6_yanki, ag_udp_girdi, ag_vrx, sk_udp_girdi|ag_adres_kuyrugunu_bosalt, ag_bekleyenleri_isle, ag_durumu, ag_e1k_al, ag_ecm_al, ag_ip6_girdi, ag_ip_cik, ag_l3_girdi, ag_parca_girdi, ag_rtl_al, ag_udp6_yanki, ag_udp_girdi, ag_vrx, kd_sistem_durum, sk_udp_girdi|—|x86|
|ag_ayar_dns|kd_ayar_sistem_uygula|ag_dns_bul, sk_bilgi|—|x86|
|ag_ayar_dns2|kd_ayar_sistem_uygula|ag_dns_bul, sk_bilgi|—|x86|
|ag_bar|ag_ecm_tanit, ag_pci_kur, ag_rtl_kur, ag_virtio_kuyruk|ag_adres, ag_al, ag_cozumle_ek, ag_dhcp_adim, ag_dns6, ag_dns_bul, ag_dns_s_kur, ag_donanim_gonder, ag_e1k_al, ag_intx, ag_ip6_ping, ag_ip_ayarla, ag_istatistik, ag_komut, ag_l3_kur, ag_l5_kur, ag_link, ag_msix, ag_ntp_kur, ag_parca_kur, ag_pci_link, ag_phy_bmsr, ag_phy_satir, ag_ping_iste, ag_rota_bak, ag_rota_komut, ag_rtl_al, ag_rtl_yaz, ag_tcp6_ac, ag_tcp_adim, ag_tx_yayim, ag_vrx, kb_tek_komut, kd_ayar_sistem_uygula, kd_donanim_satirlari, ksv_masa_durum, ksv_sistem_olcum, sk_ag_kayit|—|x86|
|ag_bekleyen|ag_adres_kuyrugunu_bosalt, ag_bekleyenleri_isle, ag_ip_cik|ag_adres_kuyrugunu_bosalt, ag_bekleyenleri_isle, ag_ip_cik|—|x86|
|ag_dhcp_s_ilk|ag_dhcp_s_komut|ag_dhcp_s_girdi|—|x86|
|ag_dhcp_s_ip|ag_dhcp_s_komut, ag_komut|ag_dhcp_s_girdi, ag_udp_girdi|—|x86|
|ag_dhcp_s_maske|ag_dhcp_s_komut|ag_dhcp_s_girdi|—|x86|
|ag_dhcp_s_saniye|ag_dhcp_s_komut|ag_dhcp_s_girdi|—|x86|
|ag_dma|ag_ecm_tanit, ag_pci_kur, ag_rtl_kur, ag_virtio_kuyruk|ag_donanim_gonder, ag_e1k_al, ag_ecm_al, ag_komut, ag_rtl_al, ag_rtl_yaz, ag_rx_raporla, ag_tx_yayim, ag_vrx, ag_vtx|—|x86|
|ag_dns6_baglam|ag_dns6|ag_dns6_al|—|x86|
|ag_dns_id|ag_dns_bul|ag_dns_bul, ag_udp_girdi|—|x86|
|ag_dns_ip|ag_dns_bul, ag_udp_girdi|ag_dns_bul, ag_komut|—|x86|
|ag_dns_on_son|ag_adres_kuyrugunu_bosalt, ag_dhcp_girdi, ag_dns_bul, ag_komut, kd_ayar_sistem_uygula|ag_dns_bul, ag_komut|—|x86|
|ag_dns_port|ag_dns_bul|ag_dns_bul, ag_udp_girdi, sk_port_sec|—|x86|
|ag_dns_s_adet|ag_dns_s_kur|ag_udp_girdi|—|x86|
|ag_dns_s_alan|ag_dns_s_kur|ag_dns_s_kur, ag_udp_girdi|—|x86|
|ag_dns_sonuc|ag_dns_bul, ag_udp_girdi|ag_dns_bul|—|x86|
|ag_dns_sunucu|ag_dns_bul|ag_dns_bul, ag_udp_girdi|—|x86|
|ag_dns_tcp_sunucu|ag_komut|ag_cozumle_ek, ag_dns_bul|—|x86|
|ag_dns_ttl|ag_dns_bul, ag_udp_girdi|ag_dns_bul|—|x86|
|ag_ecm_denetim|ag_ecm_tanit|ag_ecm_al|—|x86|
|ag_ecm_stat_gecit|ag_komut|ag_ecm_adres|—|x86|
|ag_ecm_stat_ip|ag_komut|ag_ecm_adres|—|x86|
|ag_ecm_stat_mac|ag_komut|ag_ecm_adres|—|x86|
|ag_ecm_stat_onek|ag_komut|ag_ecm_adres|—|x86|
|ag_ecm_veri|ag_ecm_tanit|ag_ecm_al|—|x86|
|ag_gunluk_duzey|kd_esp_ayar_kur|ag_gunluk_adim|—|x86|
|ag_gunluk_ilk|kabuk|ag_gunluk_adim|—|x86|
|ag_gunluk_ip|kd_esp_ayar_kur|ag_gunluk_adim, ksv_sistem_olcum|—|x86|
|ag_gunluk_konum|ag_gunluk_adim|ag_gunluk_adim|—|x86|
|ag_gunluk_port|kd_esp_ayar_kur|ag_gunluk_adim|—|x86|
|ag_gunluk_sonraki|ag_gunluk_adim|ag_gunluk_adim|—|x86|
|ag_ip6_aday_son|ag_ip6_aday_catisti, ag_ip6_ra_al, ag_ip6_slaac_adim|ag_adres, ag_ip6_aday_catisti, ag_ip6_girdi, ag_ip6_slaac_adim, ag_tcp6_ac|—|x86|
|ag_ip6_bekleme|ag_ip6_girdi, ag_ip6_komsu_coz, ag_ip6_komsuyu_al, ag_ip6_ping|ag_ip6_bekle, ag_ip6_girdi, ag_ip6_komsu_coz, ag_ip6_komsuyu_al, ag_ip6_ping|—|x86|
|ag_ip6_es_mac|ag_ip6_komsu_coz, ag_ip6_komsuyu_al|ag_ip6_girdi, ag_ip6_komsu_coz|—|x86|
|ag_ip6_gecerli_son|ag_ip6_ra_al|ag_ip6_girdi, ag_ip6_ra_al, ag_ip6_slaac_adim, ag_tcp6_ac|—|x86|
|ag_ip6_hedef_alt|ag_ip6_komsu_coz|ag_ip6_girdi, ag_ip6_komsuyu_al|—|x86|
|ag_ip6_hedef_ust|ag_ip6_komsu_coz|ag_ip6_girdi, ag_ip6_komsuyu_al|—|x86|
|ag_ip6_kimlik|ag_ip6_ping|ag_ip6_girdi, ag_ip6_ping|—|x86|
|ag_ip6_onek|ag_ip6_aday_catisti, ag_ip6_ra_al, ag_ip6_slaac_adim|ag_adres, ag_ip6_girdi, ag_ip6_ra_al, ag_ip6_slaac_adim, ag_tcp6_ac|—|x86|
|ag_ip6_slaac_mac|ag_ip6_ra_al|ag_ip6_girdi, ag_ip6_ra_al, ag_ip6_slaac_adim, ag_tcp6_ac|—|x86|
|ag_ip6_tercih_son|ag_ip6_ra_al|ag_adres|—|x86|
|ag_l3_alan|ag_l3_kur|ag_adres, ag_adres_kuyrugunu_bosalt, ag_bekleyenleri_isle, ag_cozumle_ek, ag_dhcp_adim, ag_dhcp_girdi, ag_dhcp_s_komut, ag_dizi_gonder, ag_dns6, ag_dns_bul, ag_donanim_gonder, ag_ecm_adres, ag_gunluk_adim, ag_ip6_ping, ag_ip_ayarla, ag_ip_buyuk_gonder, ag_ip_cik, ag_ip_sil, ag_istatistik, ag_komut, ag_l3_girdi, ag_l3_isle, ag_l3_kur, ag_l3_ping, ag_ntp_gonder, ag_parca_girdi, ag_ping_iste, ag_rota_bak, ag_rota_komut, ag_tcp6_ac, ag_tcp_girdi, ag_tcp_komut, ag_tcp_paket, ag_udp_girdi, gizli_udp, ksv_sistem_olcum, sk_ag_kayit, sk_bagla, sk_bilgi, sk_udp_cik|—|x86|
|ag_l5|ag_l5_kur|ag_dhcp_adim, ag_dhcp_girdi, ag_dhcp_s_girdi, ag_dhcp_s_komut, ag_dns_bul, ag_dns_s_kur, ag_dns_tcp_iste, ag_ecm_adres, ag_ecm_sec, ag_komut, ag_ntp_adim, ag_ntp_gonder, ag_ntp_komut, ag_pci_link, ag_udp_girdi, kd_ayar_sistem_uygula, sk_ag_kayit, sk_bilgi|—|x86|
|ag_link_zamani|ag_pci_link|ag_pci_link|—|x86|
|ag_lo_bayt|ag_ping_iste, ag_tcp_paket, sk_udp_cik|ag_durumu, ag_ping_iste, ag_tcp_paket, sk_udp_cik|—|x86|
|ag_lo_rx|ag_ping_iste, ag_tcp_paket, sk_udp_cik|ag_durumu, ag_ping_iste, ag_tcp_paket, sk_udp_cik|—|x86|
|ag_lo_tx|ag_ping_iste, ag_tcp_paket, sk_udp_cik|ag_durumu, ag_ping_iste, ag_tcp_paket, sk_udp_cik|—|x86|
|ag_mac|ag_ecm_tanit, ag_pci_kur, ag_rtl_kur, ag_virtio_kuyruk|ag_adres, ag_cozumle_ek, ag_dhcp_adim, ag_dhcp_girdi, ag_dns6, ag_dns_bul, ag_durumu, ag_ecm_adres, ag_ip6_aday_catisti, ag_ip6_girdi, ag_ip6_komsu_coz, ag_ip6_komsuyu_al, ag_ip6_ping, ag_ip6_ra_al, ag_ip6_slaac_adim, ag_ip_ayarla, ag_komut, ag_l3_kur, ag_l5_kur, ag_parca_girdi, ag_tcp6_ac, ag_tcp6_cik, ag_tcp_girdi, ag_tcp_paket, ag_udp6_yanki, ag_udp_cerceve, ag_udp_girdi, sk_bilgi, sk_udp_cik|—|x86|
|ag_model|ag_ecm_tanit, ag_pci_kur, ag_rtl_kur, ag_virtio_kuyruk|ag_al, ag_donanim_gonder, ag_durumu, ag_e1k_al, ag_ecm_adres, ag_ecm_sec, ag_komut, ag_l3_kur, ag_link, ag_msix, ag_pci_link, ag_phy_satir, ag_tcp_ac, ag_tx_hazir, ag_tx_yayim, hazir, kd_ilk_risk|—|x86|
|ag_ntp_bas|ag_ntp_gonder|ag_ntp_adim, ag_ntp_al, ag_ntp_gonder, ag_ntp_komut|—|x86|
|ag_ntp_durum|ag_ntp_adim, ag_ntp_birak, ag_ntp_gonder|ag_ntp_adim, ag_ntp_komut, ag_udp_girdi|—|x86|
|ag_ntp_gecikme|ag_ntp_al|ag_ntp_komut|—|x86|
|ag_ntp_ofset|ag_ntp_al|ag_ntp_komut|—|x86|
|ag_ntp_oto|ag_ntp_adim, ag_ntp_kur, kd_esp_ayar_kur|ag_ntp_adim, ag_ntp_komut|—|x86|
|ag_ntp_port|ag_ntp_birak, ag_ntp_gonder|ag_ntp_gonder, ag_udp_girdi|—|x86|
|ag_ntp_soket|ag_ntp_birak, ag_ntp_gonder|ag_ntp_birak, ag_ntp_gonder|—|x86|
|ag_ntp_sunucu|ag_ntp_gonder|ag_udp_girdi|—|x86|
|ag_ntp_t1|ag_ntp_gonder|ag_ntp_al, ag_ntp_gonder|—|x86|
|ag_otomatik_adres|ag_komut, kd_ayar_sistem_uygula|ag_dhcp_s_komut, ag_ecm_adres, ag_komut, ag_pci_link, kd_ayar_sistem_uygula|—|x86|
|ag_parca_aktif|ag_parca_girdi, ag_parca_sure|ag_adres_kuyrugunu_bosalt, ag_al, ag_parca_girdi, ag_parca_sure|—|x86|
|ag_parca_alan|ag_parca_kur|ag_ecm_sec, ag_parca_girdi, ag_parca_sure, ag_udp_girdi, sk_veri|—|x86|
|ag_parca_atilan|ag_parca_girdi, ag_parca_sure|ag_parca_girdi, ag_parca_satir, ag_parca_sure|—|x86|
|ag_parca_birlesen|ag_parca_girdi|ag_parca_girdi, ag_parca_satir|—|x86|
|ag_parca_giden|ag_ip_buyuk_gonder|ag_ip_buyuk_gonder, ag_parca_satir|—|x86|
|ag_pci_aday|ag_pci_kur|ag_kur, kd_pci_bag_durum|—|x86|
|ag_pci_hata|ag_kur|kd_pci_bag_durum|—|x86|
|ag_pci_secili|ag_kur|kd_ilk_risk, kd_pci_bag_durum|—|x86|
|ag_profil_acik|ag_tcp_komut|ag_al|—|x86|
|ag_profil_rx|ag_al|ag_al|—|x86|
|ag_profil_tcp|ag_al|ag_al|—|x86|
|ag_rota_adresi|ag_rota_ac|ag_rota_ac, ag_rota_sonraki, ag_rota_yollari|—|x86|
|ag_rtl_rx|ag_rtl_al, ag_rtl_kur|ag_rtl_al|—|x86|
|ag_rtl_tx|ag_rtl_kur, ag_rtl_yaz|ag_rtl_yaz|—|x86|
|ag_rx|ag_e1k_al|ag_e1k_al|—|x86|
|ag_rx_bayt|ag_ecm_al, ag_rx_raporla|ag_durumu, ag_ecm_al, ag_rx_raporla, ksv_sistem_olcum, sk_bilgi|—|x86|
|ag_rx_bildirim|ag_e1k_al, ag_rtl_al, ag_vrx|ag_e1k_al, ag_rtl_al, ag_vrx|—|x86|
|ag_rx_sayi|ag_ecm_al, ag_rx_raporla|ag_durumu, ag_ecm_al, ag_rx_raporla, kd_sistem_durum, sk_bilgi|—|x86|
|ag_sabit_kesinti_sonu|ag_pci_link|ag_pci_link|—|x86|
|ag_son_boy|ag_ecm_al, ag_rx_raporla|ag_komut|—|x86|
|ag_son_link|ag_pci_link|ag_pci_link|—|x86|
|ag_sonraki_kim|ag_ping_iste, ag_tcp_paket, ag_udp_cerceve|ag_ping_iste, ag_tcp_paket, ag_udp_cerceve|—|x86|
|ag_tcp_alan|ag_tcp_kur|ag_dis_tcp_kapat, ag_tcp_ac, ag_tcp_adim, ag_tcp_baglanti_yaz, ag_tcp_girdi, ag_tcp_yuva, sk_ag_kayit|—|x86|
|ag_tcp_bitti|ag_tcp_adim|ag_tcp_adim, ag_tcp_komut, kd_dayanim_yokla|—|x86|
|ag_tcp_canli_ms|ag_tcp_komut|ag_tcp_ac|—|x86|
|ag_tcp_dinle|ag_tcp_komut|ag_tcp_girdi, sk_ag_kayit, sk_dinle|—|x86|
|ag_tcp_dinleyen_uyg|ag_tcp_komut|ag_tcp_girdi|—|x86|
|ag_tcp_ek_alan|ag_tcp_genislet|ag_tcp_genislet, ag_tcp_yuva|—|x86|
|ag_tcp_etkin|ag_tcp_ac, ag_tcp_adim|ag_ip6_komsuyu_al, ag_tcp6_girdi, ag_tcp_ac, ag_tcp_adim, kd_dayanim_yokla|—|x86|
|ag_tcp_gecikmeli|ag_tcp_komut|ag_tcp_ac|—|x86|
|ag_tcp_hedef_boy|ag_tcp_komut|ag_tcp_adim, ag_tcp_uygulama|—|x86|
|ag_tcp_kim|ag_tcp_ac|ag_tcp_ac, ag_tcp_komut|—|x86|
|ag_tcp_nagle|ag_tcp_komut|ag_tcp_ac|—|x86|
|ag_tcp_okunan|ag_tcp_komut, ag_tcp_uygulama|ag_tcp_komut, ag_tcp_uygulama|—|x86|
|ag_tcp_olcek|ag_tcp_komut|ag_tcp_ac|—|x86|
|ag_tcp_red|ag_tcp_girdi|ag_tcp_girdi, ag_tcp_sayac_satir, kd_dayanim_yokla|—|x86|
|ag_tcp_rst|ag_tcp_adim|ag_tcp_adim, ag_tcp_sayac_satir, kd_dayanim_yokla|—|x86|
|ag_tcp_sira|ag_tcp_adim|ag_tcp_adim|—|x86|
|ag_tcp_tek_yon|ag_tcp_komut|ag_tcp_adim, ag_tcp_uygulama|—|x86|
|ag_tcp_tekrar|ag_tcp_adim|ag_tcp_adim, ag_tcp_sayac_satir, sk_bilgi|—|x86|
|ag_tcp_veri_hatasi|ag_tcp_komut, ag_tcp_uygulama|ag_tcp_komut, ag_tcp_uygulama, kd_dayanim_yokla|—|x86|
|ag_tcp_yazilan|ag_tcp_komut, ag_tcp_uygulama|ag_tcp_adim, ag_tcp_komut, ag_tcp_uygulama|—|x86|
|ag_tcp_yeniden_yokla|ag_tcp_adim|ag_kesme_bekle|—|x86|
|ag_tcp_yoklama|ag_tcp_adim|ag_tcp_adim|—|x86|
|ag_tcp_yuva_sayisi|ag_tcp_genislet|ag_dis_tcp_kapat, ag_tcp6_girdi, ag_tcp6_komsu, ag_tcp_ac, ag_tcp_adim, ag_tcp_baglanti_yaz, ag_tcp_girdi, ag_tcp_komut, sk_ag_kayit|—|x86|
|ag_tx|ag_donanim_gonder|ag_donanim_gonder, ag_tx_yayim|—|x86|
|ag_tx_bagli|ag_tcp_adim|ag_donanim_gonder|—|x86|
|ag_tx_bayt|ag_donanim_gonder, ag_ecm_gonder, ag_rtl_yaz|ag_donanim_gonder, ag_durumu, ag_ecm_gonder, ag_rtl_yaz, ksv_sistem_olcum, sk_bilgi|—|x86|
|ag_tx_bekleyen|ag_tx_hazir, ag_tx_yayim|ag_tx_hazir, ag_tx_yayim|—|x86|
|ag_tx_bildirim|ag_rtl_yaz, ag_tx_yayim|ag_rtl_yaz, ag_tx_yayim|—|x86|
|ag_tx_sayi|ag_donanim_gonder, ag_ecm_gonder, ag_rtl_yaz|ag_donanim_gonder, ag_durumu, ag_ecm_gonder, ag_rtl_yaz, ag_tcp_adim, kd_sistem_durum, sk_bilgi|—|x86|
|ag_tx_toplu|ag_tcp_adim|ag_donanim_gonder, ag_tx_hazir|—|x86|
|ag_udp_kapali|ag_udp_girdi|ag_udp_girdi|—|x86|
|ag_udp_port|ag_komut|ag_komut, ag_udp6_yanki, ag_udp_girdi, sk_ag_kayit, sk_dinle|—|x86|
|ag_udp_son_icmp|ag_udp_girdi|ag_udp_girdi|—|x86|
|ag_vcihaz|ag_virtio_kuyruk|ag_link|—|x86|
|ag_vektor|ag_ecm_tanit, ag_pci_kur, ag_rtl_kur, ag_virtio_kuyruk|ag_pci_kur, ag_satir|—|x86|
|ag_vrx_adet|ag_virtio_kuyruk|ag_vrx|—|x86|
|ag_vrx_bildir|ag_virtio_kuyruk|ag_virtio_kuyruk, ag_vrx|—|x86|
|ag_vrx_gorulen|ag_virtio_kuyruk, ag_vrx|ag_vrx|—|x86|
|ag_vtx_adet|ag_virtio_kuyruk|ag_tx_hazir, ag_vtx|—|x86|
|ag_vtx_bildir|ag_virtio_kuyruk|ag_tx_yayim|—|x86|
|ag_vtx_uretilen|ag_virtio_kuyruk, ag_vtx|ag_tx_yayim, ag_vtx|—|x86|
|ap9_aygit|ap9_birak, ap9_kur|ap9_birak, ap9_ilet|—|ARM64|
|ap9_bagli|ap9_ayir, ap9_birak, ap9_kur|ap9_ayir, ap9_bagla, ap9_komut, kd_9p_bilgi|—|ARM64|
|ap9_dma|ap9_birak, ap9_kur|ap9_ayir, ap9_ilet, ap9_komut, kd_9p_bilgi|—|ARM64|
|ap9_sahip|ap9_birak, ap9_kur|ap9_bagla, ap9_birak|—|ARM64|
|ap9_sira|ap9_ilet, ap9_kur|ap9_ilet|—|ARM64|
|arf_adres|arf_kur|arf_bayt, arf_ciz, arf_grafik_temizle, arf_ilk_acilis, arf_karakter, arf_konsol_gec, arf_kur, arf_masa_glif_alan, arf_masa_kip, arf_olcekle, arf_oturum_temizle, arf_png_ciz, arf_tara_ciz, arf_yilan_ciz, arf_yilan_durum, av_goster, av_masaustu, av_yilan|—|ARM64|
|arf_alt|arf_bayt, arf_oturum_temizle|arf_bayt|—|ARM64|
|arf_kalan|arf_bayt, arf_oturum_temizle|arf_bayt|—|ARM64|
|arf_kod|arf_bayt, arf_oturum_temizle|arf_bayt|—|ARM64|
|arf_masa_alani|arf_masa_kip, av_masa_yurut|arf_masa_kip, av_masa_yurut|—|ARM64|
|arf_masa_bildiriyor|av_masa_yurut|arf_bayt|—|ARM64|
|arf_masa_profili|av_masa_yurut|arf_masa_ciz, av_masa_yurut|—|ARM64|
|arf_profil_duzen|av_masa_yurut, avt_olaylar|arf_masa_ciz, av_masa_yurut, avt_olaylar|—|ARM64|
|arf_profil_girdi|av_masa_yurut|arf_masa_ciz|—|ARM64|
|arm_seri_taban|arm_seri_kur|arm_seri_oku, arm_seri_yaz|—|ARM64|
|av_cikti_adres|av_is_kos, av_yon_asama|av_yon_asama, ekran_cift_bayt|—|ARM64|
|av_panik_disk|av_tani_panik_kur, av_tani_panik_yaz|av_tani_panik_yaz|—|ARM64|
|av_panik_lba|av_tani_panik_kur|av_tani_panik_yaz|—|ARM64|
|av_tani_adet|av_tani_log_bayt|av_tani_acilis, av_tani_log_bayt, av_tani_panik_yaz|—|ARM64|
|av_tani_bas|av_tani_log_bayt|av_tani_acilis, av_tani_log_bayt, av_tani_panik_yaz|—|ARM64|
|av_tani_halka|gb_eski_main|av_tani_acilis, av_tani_log_bayt, av_tani_panik_yaz|—|ARM64|
|avk_mmio|avt_birak, avt_kuyruk|avt_birak|—|ARM64|
|avk_sahip|avt_birak, avt_kuyruk|avk_kur, avt_birak|—|ARM64|
|avt_sahip|avt_birak, avt_kuyruk|avt_birak, avt_kur|—|ARM64|
|bd_ahci_acilis_izin|kd_ahci_portlari, main|bd_sabit_bul|—|x86|
|bd_ic_ret|bd_yazabilir|bd_yazabilir, kd_bolum_durum|—|x86|
|bd_ic_son|bd_flush|kd_bolum_durum|—|x86|
|bd_ic_yazma|bd_sur_sinirli|bd_flush, bd_sur_sinirli, kd_bolum_durum, kd_dayanim|—|x86|
|bd_nvme_acilis_izin|kd_nvme_pencereleri, main|bd_sabit_bul, hazir|—|x86|
|bd_panik_usb_halka|bd_panik_usb_kur|bd_panik_usb_cbw, bd_panik_usb_csw, kd_panik_usb_yaz|—|x86|
|bd_panik_usb_in|bd_panik_usb_kur|bd_panik_usb_csw|—|x86|
|bd_panik_usb_nesil|bd_panik_usb_kur|bd_panik_usb_takili|—|x86|
|bd_panik_usb_nesil_adres|bd_panik_usb_kur|bd_panik_usb_takili|—|x86|
|bd_panik_usb_out|bd_panik_usb_kur|bd_panik_usb_cbw, kd_panik_usb_yaz|—|x86|
|bd_panik_usb_port|bd_panik_usb_kur|bd_panik_usb_takili|—|x86|
|bd_panik_usb_yuva|bd_panik_usb_kur|bd_panik_usb_aktar|—|x86|
|bd_panik_usb_zil|bd_panik_usb_kur|bd_panik_usb_aktar|—|x86|
|bd_usb_bas|bd_usb_konum_koy|bd_panik_usb_aktar, bd_usb_bas_al, bh_olaylar, bh_yonet_bas|—|x86|
|bd_usb_dongu|bd_usb_konum_koy|bd_panik_usb_aktar, bd_usb_dongu_al, bh_olaylar, bh_yonet_bas|—|x86|
|bd_usb_olay|bd_usb_konum_koy|bd_usb_olay_al, bd_xsur_ortak, bh_ilerlet, bh_kontrol_ayrildi, bh_olaylar, bh_yonet_bas, kd_panik_usb_yaz|—|x86|
|bd_usb_panik_mesgul|bd_sur_sinirli|bd_sur_sinirli, kd_panik_usb_yaz|—|x86|
|bd_usb_yazma|bd_sur_sinirli|bd_sur_sinirli, kd_dayanim|—|x86|
|be_alim_boy|be_baslat|ag_ecm_al, be_baslat|—|x86|
|be_bagli|ag_ecm_al, be_baslat, bh_yolu_kaldir, kd_kok_olayi|ag_ecm_al, ag_link|—|x86|
|be_kayit|be_baslat, bh_yolu_kaldir|ag_ecm_al, ag_ecm_gonder, ag_ecm_sec, be_baslat, be_tuket, bh_olaylar, bh_yolu_kaldir, kd_kok_olayi, ks_masa_bos|—|x86|
|be_kok|be_baslat|kd_kok_olayi|—|x86|
|be_paket|be_baslat|ag_ecm_gonder|—|x86|
|be_rndis|be_baslat|ag_ecm_al, ag_ecm_gonder, ag_satir, be_baslat|—|x86|
|be_zil|be_baslat|be_iste|—|x86|
|be_zlp|ag_ecm_gonder, be_baslat, be_tuket|be_tuket|—|x86|
|bh_adet|bh_kur|bh_depo_oku, bh_ilerlet, bh_olaylar|—|x86|
|bh_bas|bd_xsur_ortak, bh_ilerlet, bh_kontrol_ayrildi, bh_kur, bh_olaylar|bd_xsur_ortak, bh_depo_oku, bh_ilerlet, bh_olaylar, bh_yonet_bas|—|x86|
|bh_bildirim|kdl_xhci_irq|bh_olaylar, kdl_xhci_irq, ks_masa_bos|—|x86|
|bh_dongu|bd_xsur_ortak, bh_ilerlet, bh_kontrol_ayrildi, bh_kur, bh_olaylar|bd_xsur_ortak, bh_depo_oku, bh_ilerlet, bh_olaylar, bh_yonet_bas|—|x86|
|bh_erdp|bh_kur|bh_ilerlet|—|x86|
|bh_fare_indeks|bh_kur, kl_hidleri_sec|bh_fare|—|x86|
|bh_gorulen|bh_olaylar|bh_olaylar, ks_masa_bos|—|x86|
|bh_halka|bh_kur|bd_panik_usb_aktar, bd_xsur_ortak, bh_depo_oku, bh_halka_etkin, bh_olaylar, bh_tuket, bh_yonet_bas, kd_panik_usb_yaz|—|x86|
|bh_hub_bekliyor|bh_hub_isle, bh_tuket|bh_hub_olayi|—|x86|
|bh_kayit_sayisi|bh_gonder|bh_gonder, bh_tuket, bh_yolu_kaldir|—|x86|
|bh_kayitlar|bh_kur|bh_depo_oku, bh_durum, bh_gonder, bh_klavye_raporu, bh_kur, bh_olaylar, bh_rapor, bh_tuket, bh_yolu_kaldir, kabuk, ks_masa_bos, ksv_hid_oku|—|x86|
|bh_kesmeli|kh_kur|bh_olaylar, ks_masa_bos|—|x86|
|bh_kok_bekliyor|bh_kontrol_ayrildi, bh_tuket, kd_kok_olayi|bd_panik_usb_takili, bd_xsur_ortak, bh_hub_olayi, kabuk, kd_kok_olayi, kd_seri_bekle, kd_seri_komut|—|x86|
|bm_disk_dma_tabani|uefi_bellek_kur_ic|bm_disk_dma_al|—|x86|
|bm_dma_tabani|uefi_bellek_kur_ic|bm_dma_al, uefi_bellek_kur_ic|—|x86|
|bs_ftdi|kd_seri_sec|kd_seri_komut|—|x86|
|bs_gunluk_beklet|kd_seri|kd_seri_gunluk_adim|—|x86|
|bs_gunluk_ilk|kabuk|kabuk, kd_seri_gunluk_adim|—|x86|
|bs_gunluk_konum|kd_seri_gunluk_adim|kabuk, kd_seri_gunluk_adim|—|x86|
|bs_kayit|bh_yolu_kaldir, kd_seri_sec|bh_olaylar, bh_yolu_kaldir, bs_tuket, kabuk, kd_seri_gunluk_adim, kd_seri_komut, kd_seri_sec, ks_masa_bos|—|x86|
|bs_paket|kd_seri_sec|kd_seri_komut|—|x86|
|bs_zil|kd_seri_sec|kd_seri_gunluk_adim, kd_seri_komut|—|x86|
|dsdt_eslenen|uefi_guc_esle|uefi_s5_kur|—|x86|
|dsdt_eslenen_boy|uefi_guc_esle|uefi_s5_kur|—|x86|
|ekran_ayna_acik|ekran_ayna_ac|ekran_ayna_bayt|—|x86|
|ekran_ayna_n|ekran_ayna_ac, ekran_ayna_bayt, ekran_ayna_sifirla|ekran_ayna_bayt, ekran_ayna_uzunluk|—|x86|
|ekran_ayna_tasan|ekran_ayna_bayt|ekran_ayna_bayt|—|x86|
|ekran_ikame_derinlik|kb_ikame_yurut|kb_ikame_yurut|—|x86|
|ekran_ikame_n|ekran_cift_bayt, kb_ikame_yurut|ekran_cift_bayt, kb_ikame_yurut|—|x86|
|ekran_ikame_taban|kb_ikame_yurut|ekran_cift_bayt, ekran_cift_renkli, kb_ikame_yurut, ks_bekle, ks_bitmis_komut|—|x86|
|gizli_alici|gizli_yokla|gizli_x86_girdi|—|x86|
|gizli_dusurme|gizli_reddet|gizli_komut, gizli_reddet|—|ARM64, x86|
|gizli_etiket|gizli_reddet|gizli_komut, gizli_reddet|—|ARM64, x86|
|gizli_kimlik|gizli_reddet|gizli_komut, gizli_reddet|—|ARM64, x86|
|gizli_kip|gizli_komut|gizli_komut|—|ARM64, x86|
|gizli_kisa|gizli_reddet|gizli_komut, gizli_reddet|—|ARM64, x86|
|gizli_konum|gizli_reddet|gizli_komut, gizli_reddet|—|ARM64, x86|
|gizli_rol|gizli_komut|gizli_komut|—|ARM64, x86|
|gizli_sira|gizli_reddet|gizli_komut, gizli_reddet|—|ARM64, x86|
|gizli_son_neden|gizli_reddet|gizli_komut, gizli_sorgu|—|ARM64, x86|
|gizli_son_ret|gizli_reddet|gizli_komut, gizli_reddet, gizli_sorgu|—|ARM64, x86|
|gizli_son_sira|gizli_komut|gizli_komut, gizli_sorgu|—|ARM64, x86|
|gizli_tekrar|gizli_reddet|gizli_komut, gizli_reddet|—|ARM64, x86|
|gizli_tukendi|gizli_reddet|gizli_komut, gizli_reddet|—|ARM64, x86|
|guc_pm1a|uefi_s5_kur|guc_kapat, guc_uyut|—|x86|
|guc_pm1a_olay|uefi_guc_kur|guc_masa_durum, guc_uyut|—|x86|
|guc_pm1b|uefi_s5_kur|guc_kapat, guc_uyut|—|x86|
|guc_ps2_durum|uefi_guc_kur|guc_ps2_izin|—|x86|
|guc_reset_adr|uefi_guc_kur|guc_fadt_yaz, guc_yeniden_asama|—|x86|
|guc_reset_alan|uefi_guc_kur|guc_fadt_yaz|—|x86|
|guc_reset_deger|uefi_guc_kur|guc_fadt_yaz|—|x86|
|guc_rtc_yuzyil|uefi_guc_kur|rtc_yaz, rtc_yuzyil_oku|—|x86|
|guc_s3_facs|guc_s3_kur|guc_uyut|—|x86|
|guc_s3_vektor|guc_s3_kur|guc_s3_var, guc_uyut|—|x86|
|guc_s3a|guc_s3_kur|guc_uyut|—|x86|
|guc_s3b|guc_s3_kur|guc_uyut|—|x86|
|guc_s5a|uefi_s5_kur|guc_kapat|—|x86|
|guc_s5b|uefi_s5_kur|guc_kapat|—|x86|
|guc_sci_sayac|guc_sci_kur|guc_dugme_al, guc_dugme_var, guc_masa_durum|—|x86|
|guc_sci_son|guc_dugme_al|guc_dugme_var|—|x86|
|hda_seviye|kb_tek_komut|hda_codec_satirlari, kd_hda_pcm|—|x86|
|hda_son_ioc|hda_pcm_akis|hda_akis_raporu|—|x86|
|hda_son_lpib|hda_pcm_akis|hda_akis_raporu|—|x86|
|hda_son_msi|hda_pcm_akis|hda_akis_raporu|—|x86|
|kabuk_canli|kabuk|kabuk|—|x86|
|kabuk_tur_bolge|kabuk|kabuk_tur_bolge_oku|—|x86|
|kah_panik_kanca|av_tani_panik_kur|kah_panik_isle|—|ARM64|
|kap_etkin|—|kap_kos|kap_iade, kap_kos|ARM64|
|kap_hpet|uefi_hpet_esle|kd_saat_kaymasi, uefi_hpet_kalibre|—|x86|
|kap_hpet_fs|uefi_hpet_kalibre|kd_donanim_bilgisi, kd_saat_kaymasi|—|x86|
|kap_io1|kap_yol_kur|ag_intx, kap_ps2_ac|—|x86|
|kap_io12|kap_yol_kur|kap_ps2_ac|—|x86|
|kap_reg1|kap_yol_kur|kap_ps2_ac|—|x86|
|kap_reg12|kap_yol_kur|kap_ps2_ac|—|x86|
|kap_tsc_bas|main|kabuk, kap_damga, kd_bilgi, kd_sistem_durum|—|x86|
|kb_bildiri_adres|kb_bildir|kb_bildir, ksv_sistem_olcum|—|x86|
|kb_bildiri_boy|kb_bildir, ks_oturum_temizle|ksv_sistem_olcum|—|x86|
|kb_bildiri_sira|kb_bildir|kb_bildir, ksv_sistem_olcum|—|x86|
|kb_bildiri_uid|kb_bildir|ksv_sistem_olcum|—|x86|
|kb_havuz|kb_yeni|kb_yeni|—|x86|
|kb_usb_bozuk|kabuk|kabuk|—|x86|
|kd_acilis_fsck|kd_ev_bagla|ksv_sistem_olcum|—|x86|
|kd_dayanim_aralik|kd_dayanim|kd_dayanim, kd_dayanim_yokla|—|x86|
|kd_dayanim_sonraki|kd_dayanim, kd_dayanim_yokla|kd_dayanim_yokla|—|x86|
|kd_efi_ag_dns|kd_efi_ag_kaydet|kd_ayar_efi_ag|—|x86|
|kd_efi_ag_dns2|kd_efi_ag_kaydet|kd_ayar_efi_ag|—|x86|
|kd_efi_ag_gecit|kd_efi_ag_kaydet|kd_ayar_efi_ag|—|x86|
|kd_efi_ag_ip|kd_efi_ag_kaydet|kd_ayar_efi_ag|—|x86|
|kd_efi_ag_onek|kd_efi_ag_kaydet|kd_ayar_efi_ag|—|x86|
|kd_efi_ag_sabit|kd_efi_ag_kaydet|kd_ayar_efi_ag|—|x86|
|kd_efi_ag_var|kd_efi_ag_kaydet|kd_ayar_efi_ag, kd_ayar_kaydet|—|x86|
|kd_efi_ayar_dolu|kd_efi_ayar_degistir, kd_esp_ayar_kur|ksv_masa_ayar_yaz|—|x86|
|kd_efi_saat_dakika|kd_esp_ayar_kur|kabuk, kd_ayar_oku|—|x86|
|kd_esp_acilis_kok|kd_tani_esp|kabuk, kd_tani_esp|—|x86|
|kd_esp_asama_maskesi|acilis_asama|acilis_asama, kd_esp_asama_satirlari|—|x86|
|kd_esp_bekleyen_surucu|kd_acilis_surucu_esp, kd_esp_gunluk|kd_esp_asama_satirlari, kd_esp_gunluk|—|x86|
|kd_esp_dolu_uyarildi|kd_esp_gunluk|kd_esp_gunluk|—|x86|
|kd_esp_gunluk_tarih|kd_esp_gunluk|kd_esp_gunluk|—|x86|
|kd_esp_gunluk_var|kd_esp_gunluk|kd_esp_gunluk, kd_esp_onceki_durum, ksv_sistem_olcum|—|x86|
|kd_esp_onceki_kapanis|kd_esp_gunluk, kd_esp_onceki_durum|kd_esp_asama_satirlari, kd_ev_bagla|—|x86|
|kd_esp_otomatik_kara|kd_esp_gunluk|kd_esp_asama_satirlari, kd_pci_bag_durum, ksv_sistem_olcum|—|x86|
|kd_esp_temiz|ks_guc_tamamla|kd_esp_asama_satirlari|—|x86|
|kd_guc_dugmesi|kd_ayar_sistem_uygula|ksv_masa_guc|—|x86|
|kd_icerik_surumu|kd_bag_degisti, kd_buyuk_hedef, kd_fat_yaz_izinli, kd_kopyala_ham, kd_yaz, ksa_islem|ag_arac_var, kd_bag_degisti, kd_buyuk_hedef, kd_fat_yaz_izinli, kd_kopyala_ham, kd_yaz, ks_program_hazirla, ksa_islem, kv_bag_guncelle, kv_ext2_onbellek_oku|—|ARM64, x86|
|kd_iso_dma|kd_iso_aygit|kd_iso_aygit|—|x86|
|kd_iso_port|kd_iso_aygit|kd_iso_aygit|—|x86|
|kd_iz_ozet_istek|kb_tek_komut, kd_iz_yaz|kd_iz_yaz|—|x86|
|kd_onceki_panik|kd_panik_esp|ksv_sistem_olcum|—|x86|
|kd_pci_uart_secili|kd_pci_uart_kur|kd_pci_bag_durum, kd_sol_acilis|—|x86|
|kd_saat_dakika|kd_ayar_sistem_uygula, kd_esp_ayar_kur|kd_yerel_rtc, ksv_sistem_olcum|—|x86|
|kd_saat_hpet|kd_saat_kaymasi|kd_saat_kaymasi|—|x86|
|kd_saat_rtc|kd_saat_kaymasi|kd_saat_kaymasi|—|x86|
|kd_saat_tsc|kd_saat_kaymasi|kd_saat_kaymasi|—|x86|
|kd_tepe_sayfa|kd_sayfa_ornekle|kd_sayfa_ornekle, kd_sistem_durum|—|x86|
|kd_yedek_bildirim|kd_yedek_takvim_yurut|kd_yedek_takvim_yurut, ksv_sistem_olcum|—|x86|
|kd_yedek_yoklama|kabuk, kd_yedek_takvim_kur, kd_yedek_takvim_yurut|kd_yedek_takvim_hazir|—|x86|
|kdtb_uz_adres|—|kdtb_cpu_tara, kdtb_gicr_bolge_sayisi, kdtb_prop_ara, kdtb_ram_boyutu, kdtb_ranges_cevir, kdtb_reg, kdtb_reg_cift, kdtb_rezerve_mi, kdtb_rsv, kdtb_uyumlu_ara|—|ARM64, x86|
|kem_tah_esik_taban|kem_tahliye_esik_ayarla|kdl_tahliye_esik_ilk, kdl_tahliye_esik_sonra|—|x86|
|kem_tahliye_etkin|kdl_tahliye_etkinlestir|kem_dizi_buyume_bolgesi|—|ARM64, x86|
|kem_tahliye_sayisi|kdl_tahliye_basla|kdl_tahliye_basla|—|x86|
|kem_tahliye_yukseltme_sayisi|kdl_tahliye_yukselt_bitir|kdl_tahliye_yukselt_bitir|—|x86|
|kem_yetki_sayac|kdl_yetki_olustur|kdl_yetki_olustur|—|ARM64, x86|
|kgic_bsp_rd|kgic_kur|gb_eski_main, kas_baslat|—|ARM64|
|kh_bdf|main|kd_pci_bag_durum, kh_kur|—|x86|
|kh_durum|kh_kur|kdl_xhci_irq, kh_kur|—|x86|
|kh_iman|kh_kur|kdl_xhci_irq, kh_kur|—|x86|
|kh_onceki_bagli|main|bd_baglanti_bekle|—|x86|
|ki_alan|ki_komut|ki_dahil, ki_komut, ki_olay|—|x86|
|ki_bas|ki_komut|ki_komut, ki_olay|—|x86|
|ki_derinlik|ki_komut|ki_dahil|—|x86|
|ki_dizin|ki_komut|ki_dahil|—|x86|
|ki_dolu|ki_komut, ki_olay|ki_komut, ki_olay|—|x86|
|ki_harf_duyarli|ki_komut|ki_dahil|—|x86|
|ki_indeks|ki_komut|ki_dahil|—|x86|
|ki_kayip|ki_komut, ki_olay|ki_komut, ki_olay|—|x86|
|ki_uid|ki_komut|ki_komut|—|x86|
|kiz_adet|kiz_kaydet, kiz_kur|kd_iz_yaz, kiz_kaydet|—|x86|
|kiz_etkin_kayit|kiz_kur|kdl_syscall_isle|—|x86|
|kiz_etkin_pid|kiz_kur|kdl_syscall_isle|—|x86|
|kiz_kayip|kiz_kaydet, kiz_kur|kd_iz_yaz, kiz_kaydet|—|x86|
|kiz_pid|kiz_kur|kb_komut_tek, kdl_syscall_isle, kzs_hizmet|—|x86|
|kiz_taban|kiz_kur|kd_iz_yaz, kiz_kaydet|—|x86|
|kl_arayuz|kl_hidleri_sec|kl_usb_led|—|x86|
|kl_hid_indeksi|kl_hidleri_sec|kl_indeks|—|x86|
|kl_rapor_sayisi|ksv_hid_oku|ksv_hid_oku|—|x86|
|ks_acilis_ms|kabuk|kabuk, ksv_masa_donanim|—|x86|
|ks_guc_kapat|kabuk, ksv_masa_guc|kabuk, ksv_masa_durum|—|x86|
|ks_guc_onay|kabuk, ksv_masa_guc|ksv_masa_durum, ksv_masa_guc|—|x86|
|ks_guc_uyku|kabuk, ksv_masa_guc|kabuk|—|x86|
|ks_guc_yeniden|kabuk, ksv_masa_guc|kabuk|—|x86|
|ks_guncel_boy|kabuk, ksv_masa_ayar_yaz|kabuk|—|x86|
|ks_guncel_durum|kabuk, ksv_masa_ayar_yaz|ksv_masa_ayar_yaz|—|x86|
|ks_guncel_url|kabuk|kabuk, ksv_masa_ayar_yaz|—|x86|
|ks_masa_guncel|kd_guncel_esp, kd_guncel_uygula|kd_guncel_esp, kd_guncel_uygula, ksv_masa_durum|—|x86|
|ks_masa_kapat|kabuk, ks_masa_baslat, ksv_masa_guc|ksv_masa_durum|—|x86|
|ks_masa_muhur|ks_masa_muhurle|ks_masa_kaynak, ks_masa_muhurle|—|x86|
|ks_masa_oto|ks_masa_muhurle|ks_masa_kaynak|—|x86|
|ks_masa_pid|kabuk, ks_masa_baslat|kb_komut_tek, ks_grafik_pid, ks_masa_acik, ks_masa_baslat, ksv_kabugu_ciz, ksv_kayit_komut, ksv_masa_ayar_yaz, ksv_masa_durum, ksv_masa_guc, ksv_masa_hazir, ksv_masa_kilit, ksv_masa_ozet|—|x86|
|ks_masa_pxe|kd_ramdisk_kur|ks_masa_kaynak|—|x86|
|ks_masa_usb|kd_hub_olayi|kd_hub_olayi, ksv_masa_durum|—|x86|
|ks_masa_usb_kayip|kd_hub_olayi, kd_usb_cikar|kd_hub_olayi, kd_usb_cikar, ksv_masa_durum|—|x86|
|ks_muzik_kayit|ks_muzik_durdur, ks_muzik_yol|ks_adim, ks_masa_bos, ks_muzik_durdur, ks_muzik_oku, ks_muzik_yaz, ks_muzik_yol|—|x86|
|ks_muzik_pid|ks_muzik_durdur, ks_muzik_yol, ks_ses_kuyruk_adimi, ksv_masa_ses|kd_cal, kd_hda_pcm, kd_ses_kaydet, kd_ton, ks_muzik_adim, ks_muzik_durdur, ks_muzik_komut, ks_ses_kuyruk_adimi, ksv_masa_ses|—|x86|
|ks_muzik_sonuc|ks_muzik_adim, ks_muzik_durdur, ks_muzik_yol, ks_ses_kuyruk_adimi, ksv_masa_ses|ks_muzik_komut|—|x86|
|ks_sanal_etkin|kabuk, ks_oturum_temizle, ks_sanal_gec|ks_sanal_no|—|x86|
|ks_ses_duzey|ks_muzik_komut, ksv_masa_ses|ks_ses_kuyruk_adimi|—|x86|
|ks_ses_hata|ks_ses_kuyruk_adimi|ks_ses_kuyruk_adimi, ksv_masa_durum|—|x86|
|ks_ses_is|ks_muzik_durdur, ks_ses_kuyruk_adimi, ksv_masa_ses|ks_adim, ks_masa_bos, ks_muzik_durdur, ks_muzik_komut, ks_ses_kuyruk_adimi, ksv_masa_ses|—|x86|
|ks_ses_sahip|ksv_masa_ses|ks_ses_kuyruk_adimi|—|x86|
|ks_ses_var|ks_ses_kesfet|ksv_masa_durum, ksv_masa_ses|—|x86|
|ks_yonetim|ks_adim|ksv_baslat_argv, ksv_sinyal_gonder, ksv_surec_listesi|—|x86|
|ksv_baglam_adresi|ks_adim|ksv_vekil|—|x86|
|ksv_bolge_adresi|ks_adim|kd_ram_sahip, ksv_vekil|—|x86|
|ksv_ekran_adr|kabuk|kb_oku_tus, kd_temizle, ksv_ekran_isle, ksv_fare_koy, ksv_kabugu_ciz, ksv_masa_gop, ksv_masa_hazir, ksv_masa_ozet|—|x86|
|ksv_ekran_sahibi|ksv_ekran_isle, ksv_kabugu_ciz|ksv_ekran_isle, ksv_kabugu_ciz, ksv_tus_kuyruk|—|x86|
|ksv_fare_x|ksv_fare_koy, ksv_masa_gop|ksv_fare_koy, ksv_masa_gop|—|x86|
|ksv_fare_y|ksv_fare_koy, ksv_masa_gop|ksv_fare_koy, ksv_masa_gop|—|x86|
|ksv_hassasiyet|kb_tek_komut|ksv_hareket|—|x86|
|ksv_hazir_pid|ksv_masa_hazir|ksv_kayit_komut, ksv_masa_hazir, ksv_masa_ozet|—|x86|
|ksv_imlec_acik|ksv_ekran_isle, ksv_kabugu_ciz, ksv_masa_gop|ksv_imlec_cevir|—|x86|
|ksv_imlec_x|ksv_ekran_isle|ksv_imlec_cevir|—|x86|
|ksv_imlec_y|ksv_ekran_isle|ksv_imlec_cevir|—|x86|
|ksv_kayit_bekliyor|ksv_kayit_kapat, ksv_kayit_komut, ksv_olay|ksv_kayit_komut, ksv_olay|—|x86|
|ksv_kayit_pid|ksv_kayit_kapat, ksv_kayit_komut|ksv_kayit_komut, ksv_olay|—|x86|
|ksv_kilit_deneme|ksv_masa_kilit|ksv_masa_kilit|—|x86|
|ksv_kilit_pid|ksv_masa_kilit|ksv_masa_kilit|—|x86|
|ksv_kilit_sonu|ksv_masa_kilit|ksv_masa_kilit|—|x86|
|ksv_kilit_uid|ksv_masa_kilit|ksv_masa_kilit|—|x86|
|ksv_masa_alan|ksv_masa_ayar_yaz|ksv_masa_ozet|—|x86|
|ksv_paket_sahibi|ks_birak, ksv_paket_hedef|ks_birak, ksv_paket_hedef|—|x86|
|ksv_parlaklik|ksv_gop_parlaklik, ksv_kabugu_ciz|ksv_ekran_isle, ksv_gop_satir|—|x86|
|ksv_sunulan_piksel|ksv_ekran_isle|ksv_ekran_isle|—|x86|
|kt_aralik|kd_ayar_sistem_uygula|kd_ayar_sistem_uygula, kt_yinele|—|x86|
|kt_ilk_bekleme|kd_ayar_sistem_uygula|kd_ayar_sistem_uygula, kt_cizim_sonrasi, kt_izle|—|x86|
|kt_kod|kd_ayar_sistem_uygula, kl_aygit_degisti, ks_birak, ks_oturum_temizle, ksv_tus_kuyruk, kt_izle|kt_cizim_sonrasi, kt_hazir, kt_izle, kt_yinele|—|x86|
|kt_mod|kt_izle|kt_yinele|—|x86|
|kt_sonraki|kt_cizim_sonrasi, kt_izle, kt_yinele|kt_hazir|—|x86|
|kt_unicode|kt_izle|kt_yinele|—|x86|
|kv_ayar_sira|kd_ayar_dizin|kd_ayar_komut, kd_yol, ks_dis_ortam, ksv_masa_ayar_yaz, ksv_masa_gop, ksv_sistem_olcum, kv_sistem_korumali|—|ARM64, x86|
|kv_ev_sira|av_ayir, av_kok_sec, kd_ev_bagla|kd_yol, ki_yol|—|ARM64, x86|
|kx_sis_vekil|kxs_bir_dilim|kx_syscall_dagit|—|x86|
|kxs_alt|kxs_bir_dilim, kzs_hizmet|ksv_yurutulebilir, kxs_aralik, kxs_dize_boyu|—|x86|
|kxs_ana_cr3|kxs_bir_dilim, kzs_hizmet|kxs_hazirla|—|x86|
|kxs_cikis_eslendi|ks_adim|kxs_hizmet|—|x86|
|kxs_cikis_kodu|kxs_bir_dilim, kxs_hizmet, kzs_hizmet|kxs_bir_dilim, kzs_hizmet|—|x86|
|kxs_cr3|kxs_bir_dilim, kzs_hizmet|kxs_bir_dilim, kzs_hizmet|—|x86|
|kxs_durum|kxs_beklet, kxs_bir_dilim, kxs_hizmet, kzs_hizmet|kxs_bir_dilim, kzs_hizmet|—|x86|
|kxs_ek_vekil|ks_adim|kxs_hizmet|—|x86|
|kxs_etkin_kayit|kxs_bir_dilim, kzs_hizmet|kxs_beklet, kxs_hazirla|kb_tek_komut|x86|
|kxs_havuz_dolu|kxs_yuva_ayir, kxs_yuva_serbest|ks_etkin_mi, ks_kapanis, ks_masa_bos, kxs_bellek_bayti, kxs_yuva_ayir, kxs_yuva_serbest|—|x86|
|kxs_heap_cikis|kxs_heap_iz|kxs_heap_olcum_oku|—|x86|
|kxs_heap_giris|kxs_heap_iz|kxs_heap_olcum_oku|—|x86|
|kxs_on_pid|kabuk, kb_calistir, kb_guncelle, kb_komut_tek, kb_tek_komut, ks_argv_komut, ks_masa_baslat, ksv_baslat_argv, ksv_bekle|kb_guncelle, ks_birak, ks_grafik_pid, ksv_baslat, ksv_bekle, kxs_hizmet, kxs_konsol_yaz, sk_hazir|—|x86|
|kxs_pid|kxs_bir_dilim, kzs_hizmet|ksv_baslat, ksv_baslat_argv, ksv_bekle, ksv_dagit, ksv_ekran_isle, ksv_gop_parlaklik, ksv_kilitle, ksv_masa_ayar_yaz, ksv_masa_donanim, ksv_masa_durum, ksv_masa_gop, ksv_masa_guc, ksv_masa_hazir, ksv_masa_kilit, ksv_masa_kisisel, ksv_masa_ses, ksv_olay, ksv_paket_hedef, ksv_sinyal_gonder, ksv_tus_al, ksv_usb_cikar, kxs_arka_yaz, kxs_bir_dilim, kxs_hizmet, kxs_konsol_yaz, kxs_terminal_yaz, kzs_hizmet, kzs_kaynak, kzs_yakinlik, sk_hazir|kb_tek_komut|x86|
|kxs_pid_son|kxs_hazirla|kb_zaman, kxs_hazirla, kxs_yuva_ayir|—|x86|
|kxs_pt|kxs_bir_dilim, kzs_hizmet|ksv_yurutulebilir, kxs_aralik|—|x86|
|kxs_sistem_cevrim|kxs_bir_dilim, kxs_hizmet_olc|kxs_bir_dilim, kxs_hizmet_olc|—|x86|
|kxs_terminal_boyutlari|kxs_terminal_yaz|kxs_hizmet, kxs_terminal_yaz, kxs_yuva_ayir|—|x86|
|kxs_tss_var|kxs_hazirla|kxs_hazirla|—|x86|
|kxs_ust|kxs_bir_dilim, kzs_hizmet|kxs_aralik, kxs_dize_boyu|—|x86|
|p9x_bildirim|p9x_birak, p9x_kuyruk|p9x_ilet|—|x86|
|p9x_cfg|p9x_birak, p9x_kuyruk|p9x_birak, p9x_ilet|—|x86|
|p9x_dma|p9x_birak, p9x_kuyruk|kd_9p_bagla, p9x_birak, p9x_ilet|—|x86|
|p9x_oturum|kb_tek_komut, kd_9p_bagla, p9x_birak|kb_tek_komut, kd_9p_bagla, kd_9p_bilgi|—|x86|
|p9x_sira|p9x_ilet, p9x_kuyruk|p9x_ilet|—|x86|
|pat_olcum_acik|—|pat_gop_kur|—|x86|
|pci_bar_sayi|pci_bar_ekle|ag_pci_kur, ag_pci_pencere, bd_nvme_kesme, kd_9p_bagla, kd_ag_acilis_biti, kd_pci_rapor_ayrinti, kd_pci_tani, kd_pci_uart_kur, pci_bar_ekle, uefi_pci_esle|—|x86|
|pci_bar_tablo|uefi_pci_esle|ag_pci_kur, ag_pci_pencere, bd_nvme_kesme, kd_9p_bagla, kd_ag_acilis_biti, kd_pci_rapor_ayrinti, kd_pci_tani, kd_pci_uart_kur, pci_bar_ekle, uefi_pci_esle|—|x86|
|pci_ecam_yollari|uefi_ecam_kur|kem_ecam_yolu|—|x86|
|ps2_irq_acik|ps2_kesme_kur|ps2_kesme_etkin|—|x86|
|ps2_oztest|ps2_kur|kd_donanim_satirlari, ps2_kur|—|x86|
|ps2_paket_kimligi|ps2_kesme_kur|ps2_teker_var|—|x86|
|ps2_port1|ps2_kur|kd_donanim_satirlari, ps2_kur|—|x86|
|ps2_port2|ps2_kur|kd_donanim_satirlari, ps2_kesme_kur|—|x86|
|ses_ac97_pci|ks_ses_kesfet|kd_ilk_risk, kd_pci_bag_durum|—|x86|
|ses_hda_hata|ks_ses_kesfet|hda_rapor, kd_pci_bag_durum|—|x86|
|ses_hda_pci|ks_ses_kesfet|kd_ilk_risk, kd_pci_bag_durum, kd_pci_rapor_ayrinti|—|x86|
|sk_alan|sk_kur|kd_sistem_durum, sk_ag_kayit, sk_birak, sk_gelen_tcp, sk_kur, sk_port_bul, sk_siradaki, sk_yeni|—|x86|
|sk_gecici|sk_port_sec|sk_port_sec|—|x86|
|smp_acilis_izin|main|uefi_apic_kur|—|x86|
|smp_birden_cok|uefi_apic_esle|uefi_apic_kur, uefi_bellek_kur_ic|—|x86|
|smp_bsp_kimligi|uefi_apic_kur|—|uefi_apic_kur|x86|
|smp_deney_alani|smp_baslat|smp_baslat|—|x86|
|surucu_init_kara|kd_esp_gunluk, surucu_init_durdur|kd_acilis_surucu_esp, kd_esp_gunluk, surucu_init_durdur, surucu_init_engel|—|x86|
|uefi_surec_ayirici|uefi_bellek_kur_ic|ks_baslat, ksv_sistem_olcum, uefi_apic_kur, uefi_ayirici_al|—|x86|
|vnet_dma|kem_platform_kur, uefi_bellek_kur_ic|ag_ecm_tanit, vnet_al, vnet_gonder, vnet_kur, vnet_rx_iade, vnet_rx_oku, vnet_tx_checksum, vnet_tx_yaz|—|ARM64, x86|
|vnet_ozellik|vnet_kur|vnet_bagli, vnet_kur|—|ARM64, x86|
|vnet_rx_gorulen|vnet_al, vnet_kur|vnet_al|—|ARM64, x86|
|vnet_rx_id|vnet_al|arm_ag_oku, vnet_rx_oku|—|ARM64, x86|
|vnet_tx_asim|vnet_gonder|vnet_gonder|—|ARM64, x86|
|vnet_tx_kilitli|vnet_gonder, vnet_kur|vnet_gonder, vnet_tx_yaz|—|ARM64, x86|
