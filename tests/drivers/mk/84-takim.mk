# Bu sabit listeler yalnız ölçülmüş hedefleri içerir. Yeni adı kayıt kapısı yakalar.
ifndef DALGA84_TAKIM_DAHIL
DALGA84_TAKIM_DAHIL := 1

D84_UZUN := dalga41-bosta dalga47-dayanik dalga45-bellek dalga43-yuk dalga46-kabuk-dort-saat \
	dalga48-dayanik dalga41-uzun dalga53-acilis-olcum dalga46-acilis-olcum

# TCG'de konuk TSC'si, vCPU'nun konakta sıra beklediği süreyi de görüyor.
# Soğuk açılış çiftlerini kısa kapıların yoğun evresinden sonra ölç.
ifeq ($(D84_BIRLIKTE),1)
ifneq ($(filter dalga48-dayanik,$(MAKECMDGOALS)),)
dalga53-acilis-olcum dalga46-acilis-olcum: | dalga48-dayanik
endif
endif

D84_TEMEL := calistir_blk_oku_test calistir_dalga25 calistir_dalga26_arm_acilis calistir_dalga26_arm_omur \
	calistir_dalga26_arm_ramfb calistir_dalga26_arm_usb calistir_dalga26_karisik \
	calistir_dalga26_pc calistir_dalga26_profil calistir_dalga26_uygulama calistir_dalga27_acilis \
	calistir_dalga27_acilis_ekran calistir_dalga27_arm_ag calistir_dalga27_arm_fat32 \
	calistir_dalga27_arm_nvme calistir_dalga27_istatistik calistir_dalga27_kabuk \
	calistir_dalga27_sohbet calistir_dalga27_tcp32 calistir_dalga28_arm_acilis \
	calistir_dalga28_arm_ext2 calistir_dalga28_arm_izleme calistir_dalga28_arsiv \
	calistir_dalga28_betik calistir_dalga28_daha calistir_dalga28_ext2 calistir_dalga28_ext2_dizin \
	calistir_dalga28_ext2_dolu calistir_dalga28_ext2_fsck calistir_dalga28_gzip \
	calistir_dalga28_gzip_yaz calistir_dalga28_ortam \
	calistir_dalga28_qmp_akisi calistir_dalga28_tablo calistir_dalga28_targz calistir_dalga29_alan \
	calistir_dalga29_arac calistir_dalga29_arm_ag calistir_dalga29_arm_dosya calistir_dalga29_bmp \
	calistir_dalga29_ciz calistir_dalga29_dns6 calistir_dalga29_durum calistir_dalga29_ext4 \
	calistir_dalga29_fare calistir_dalga29_fark_ara calistir_dalga29_fark_r calistir_dalga29_grup \
	calistir_dalga29_htree calistir_dalga29_ipv6 calistir_dalga29_kes_cevir \
	calistir_dalga29_ses calistir_dalga29_wav_cal calistir_dalga30_arm6 \
	calistir_dalga30_armmedya calistir_dalga30_x86 calistir_dalga31_arm calistir_dalga31_x86 \
	calistir_dalga32_arm calistir_dalga32_x86 calistir_dalga33_arm calistir_dalga33_x86 \
	calistir_dalga34_arm calistir_dalga34_x86 calistir_dalga35_ag_boru calistir_dalga35_arm_omur \
	calistir_dalga35_arm_parite calistir_dalga35_bag calistir_dalga35_bul calistir_dalga35_dns \
	calistir_dalga35_duzenle calistir_dalga35_gezgin calistir_dalga35_http calistir_dalga35_is \
	calistir_dalga35_izle calistir_dalga35_lfn calistir_dalga35_omur calistir_dalga35_resim \
	calistir_dalga35_tab calistir_dalga35_zip calistir_dalga36_ag_acilis calistir_dalga36_arm \
	calistir_dalga36_dhcp calistir_dalga36_donanim calistir_dalga36_donanim_paket \
	calistir_dalga36_egri calistir_dalga36_egri_arm calistir_dalga36_fare calistir_dalga36_guc \
	calistir_dalga36_intel calistir_dalga36_kripto calistir_dalga36_masaustu_donanim \
	calistir_dalga36_pty calistir_dalga36_rastgele calistir_dalga36_rndis calistir_dalga36_seri \
	calistir_dalga36_seri_dosya calistir_dalga36_sha512 calistir_dalga36_ssh \
	calistir_dalga36_terminal calistir_dalga36_tus calistir_dalga36_vt calistir_dalga37_canli \
	calistir_dalga37_kanal calistir_dalga37_kex calistir_dalga37_kimlik calistir_dalga37_konak \
	calistir_dalga37_kripto calistir_dalga37_masaustu calistir_dalga37_p256 \
	calistir_dalga37_p256_vektor calistir_dalga37_sftp calistir_dalga37_sftp_olcum \
	calistir_dalga37_sifre calistir_dalga37_sil calistir_dalga37_spark calistir_dalga37_ssh_arm \
	calistir_dalga37_tani calistir_dalga37_terminal calistir_dalga37_yeniden calistir_dalga37_yon \
	calistir_duzenle_pano calistir_ext2_buyuk calistir_ext2_meta calistir_ext2_vfs \
	calistir_mmio_mock_test calistir_tcp_kayip_pcap calistir_tcp_sack dalga39-arm-https-qemu \
	dalga39-der-x509 dalga39-derleyiciler dalga39-gcm dalga39-guven-qemu dalga39-https-olcum \
	dalga39-https-qemu dalga39-keyupdate-qemu dalga39-kripto-qemu dalga39-ocsp dalga39-ocsp-qemu \
	dalga39-pem dalga39-psk-qemu dalga39-rsa dalga39-sha384-p256 dalga39-tls-negatif-qemu \
	dalga39-tls-p256-qemu dalga39-tls-qemu dalga39-zincir dalga41-paket

# İç diske kurulum deneyleri. C84-001 yüzünden dışarıdaydılar, dalga 88 onardı (D-1121).
D84_KUR := dalga41-ag-kur dalga41-kur dalga41-kur-saglamlik dalga41-sifreli-kur dalga41-yayinci-esp \
	dalga44-cift-disk dalga46-kur-onay dalga54-m2
D84_MASA := $(D84_KUR) calistir_dalga28_kilavuz calistir_dalga29_kilavuz \
	dalga41-ab dalga41-ayar-duzenle dalga41-ayarlar dalga41-durum dalga41-guc-kes dalga41-guncelle \
	dalga41-kalici dalga41-kanal dalga41-kapanis dalga41-oturum dalga41-yedek \
	dalga42-acilis dalga42-arm dalga42-belgeler dalga42-bildirim dalga42-cizim dalga42-cubuk \
	dalga42-dose dalga42-dosyalar dalga42-duvar dalga42-ekran-goruntusu dalga42-erisim \
	dalga42-guncel-bildirim dalga42-imaj dalga42-islemler dalga42-kapilari dalga42-kilavuz \
	dalga42-menu dalga42-odak dalga42-pano dalga42-saglamlik dalga42-ssh dalga42-surukle \
	dalga42-takvim dalga42-uygulamalar dalga43-arama dalga43-arm dalga43-ayarlar dalga43-baski \
	dalga43-bildirim dalga43-cokme dalga43-cop dalga43-etki-olcum dalga43-etkiler dalga43-galeri \
	dalga43-envanter dalga43-kapilari dalga43-gop dalga43-gorev dalga43-kilavuz dalga43-kilit dalga43-kisayol dalga43-oturum \
	dalga43-profil dalga43-tarayici dalga44-ag-bag dalga44-donanim dalga44-e1000e dalga44-ekran \
	dalga44-envanter dalga44-guc dalga44-hda dalga44-igb dalga44-intel-onkosul dalga44-kayit dalga44-kilavuz \
	dalga44-masa-ses dalga44-pci dalga44-pcm dalga44-pil dalga44-psci dalga44-rtl8139 dalga44-usb \
	dalga44-uyku dalga44-yeniden dalga44-zaman dalga45-arayuz dalga45-arm dalga45-bellek-kisa \
	dalga45-bilimsel-hesap dalga45-doseme dalga45-goruntu-alma dalga45-gri-yazi dalga45-klavye \
	dalga45-masa-yardim dalga45-muzik dalga45-notlar-markdown dalga45-otomatik-tema \
	dalga45-pano-gecmis dalga45-pencere-gecisi dalga45-profil dalga45-saat-alarm dalga45-sanal-masa \
	dalga45-secim dalga45-simge-dose dalga45-takvim-not dalga45-tekrar dalga46-acilis-menu \
	dalga46-amt dalga46-arm-tani dalga46-esp-gunluk dalga46-gunluk-uygulama dalga46-i219 \
	dalga46-kabuk-bolge dalga46-kabuk-yuk dalga46-kara-liste dalga46-log-duzey dalga46-m900 \
	dalga46-m900-kurulu dalga46-panik dalga46-sol dalga46-udp-gunluk dalga47-dayanik-kisa \
	dalga47-esp-kopya dalga47-guc dalga47-karart dalga47-nvme dalga47-rapor dalga47-saat \
	dalga47-saglik dalga48-bekci dalga48-bildirim-paneli dalga48-dayanik-kisa dalga48-duzenle \
	dalga48-duzenle-buyuk dalga48-duzenle-kapanis dalga48-duzenle-renk dalga48-erken \
	dalga48-guvenli dalga48-http-ps2 dalga49-arama dalga49-arm-fs dalga49-arsiv dalga49-ayarlar \
	dalga49-cop-yas dalga49-giris dalga49-zip-yaz dalga50-ag-ayar dalga50-ag-durum dalga50-izin \
	dalga50-oturum dalga50-oturum-tercih dalga51-acpi dalga51-arm dalga51-bos dalga51-cpu \
	dalga51-cubuk dalga51-grafik dalga51-guc-ayari dalga51-guncel dalga51-kare dalga51-paket \
	dalga51-sure dalga51-tik dalga51-yuva dalga52-arama dalga52-baslangic dalga52-betik-iz \
	dalga52-betik-tab dalga52-denetle dalga52-png-pano dalga52-son-dosyalar dalga52-token \
	dalga52-yedek dalga52-zamanli-yedek dalga53-arm dalga53-duzenle-ir \
	dalga53-ilk-acilis dalga53-llvm dalga53-m900 dalga53-ondalik dalga54-arm dalga54-elf dalga54-g6 \
	dalga54-menu dalga54-model dalga54-olcum dalga54-sol dalga54-solmenu

D84_UYGULAMA := dalga55-cavs dalga55-f5 dalga55-ir dalga55-korpus dalga55-ornek dalga55-usb dalga56-arm \
	dalga56-bolge dalga56-korpus dalga56-oz dalga56-sinir dalga56-yazmac dalga57-arm-oz \
	dalga57-ayikla dalga57-derle dalga57-korpus dalga58-g6 dalga58-pxe dalga58-yuzey \
	dalga59-envanter dalga59-g6 dalga59-olcum dalga60-ag dalga60-ekran dalga60-envanter \
	dalga60-getir dalga60-masa dalga60-olcum dalga61-ek dalga61-envanter dalga61-qemu dalga62-belge \
	dalga62-duzen dalga62-etkilesim dalga62-konak dalga62-olcum dalga62-qemu dalga63-ahci \
	dalga63-akis dalga63-bar dalga63-buyuk dalga63-durum dalga63-kodek dalga63-konak \
	dalga63-okuyucu dalga63-pci dalga63-red dalga63-wav dalga65-okuyucu dalga65-seri dalga65-ses \
	dalga65-sol dalga66-belge dalga66-defter dalga66-hibrit dalga66-ilkel dalga66-qemu \
	dalga69-belge dalga69-qemu dalga73-hat dalga73-pxe

D84_KAPILAR := calistir_surucu84_uzun calistir_surucu84_temel calistir_surucu84_masa calistir_surucu84_uygulama
.PHONY: $(D84_KAPILAR)

# Kök önkoşul bütün ARM tüketicilerinden önce tamamlanır. Aynı dosyayı
# farklı alt make süreçlerinin yeniden yazmasına izin verme.
.PHONY: d84_ortam
d84_ortam:
	@command -v qemu-system-x86_64 >/dev/null
	@test -r /usr/share/OVMF/OVMF_CODE_4M.fd

$(D84_KAPILAR): d84_ortam $(X86_KAHIN_ON)
$(D84_KAPILAR): export KEMGU_ELF_ONBELLEK := 1
D84_ORTAK := D84_ARM_HAZIR=1 D84_BIRLIKTE=1
# Kısa şemsiyelerdeki karma kapılar, aynı make çağrısında köprünün
# sınadığı girdileri tekrar derlemez. Tek başlarına bütün girdileri sınarlar.
D84_KISA := $(filter-out calistir_surucu84_uzun,$(D84_KAPILAR))
$(D84_KISA): d84_kopru calistir_uretilenler calistir_kem_os_arm d84_arm_ortam
.PHONY: d84_arm_ortam
d84_arm_ortam:
	@command -v qemu-system-aarch64 >/dev/null
D84_KISA_ORTAK := $(D84_ORTAK) D84_KOPRU_HAZIR=1
calistir_surucu84_uzun:
	+@$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers D84_BIRLIKTE=1 $(D84_UZUN)
calistir_surucu84_temel:
	+@$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $(D84_KISA_ORTAK) $(D84_TEMEL)
calistir_surucu84_masa:
	+@$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $(D84_KISA_ORTAK) $(D84_MASA)
calistir_surucu84_uygulama:
	+@$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $(D84_KISA_ORTAK) $(D84_UYGULAMA)

# Önceden kökte ölçülmüş ancak zincire eklenmemiş deneyler.
D84_ARM := calistir_arm_kuyruk_hazir calistir_kem_os_dtb_arm
D84_CAPRAZ := calistir_panik_bare_metal calistir_uart_16550_bare_metal \
	calistir_uart_pl011_bare_metal calistir_yazdir_bare_bare_metal
D84_TEMEL += $(D84_ARM) $(D84_CAPRAZ) calistir_bm_x86_rtc_stres $(RTC_KAPILARI)
endif
