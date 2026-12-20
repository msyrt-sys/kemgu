
.PHONY: dalga46-m900 _dalga46-m900
dalga46-m900:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga46-m900
_dalga46-m900: $(X86_KAHIN_ON) $(RT)
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/pci/donanim_test.kem
	@PYTHONDONTWRITEBYTECODE=1 SUREC_KAHIN=dalga46_m900 bash test/bm_x86_surec_harness.sh

test-drivers: dalga46-m900

.PHONY: dalga46-i219 _dalga46-i219
dalga46-i219:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga46-i219
_dalga46-i219: $(BUILD)/kemgu$(EXE) $(BUILD)/codegen$(EXE) $(RT) $(RT_MMIO)
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/ag/i219_test.kem
	@python3 -B tests/drivers/ag/i219_kahin.py

test-drivers: dalga46-i219

.PHONY: dalga46-sol _dalga46-sol
dalga46-sol:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga46-sol
_dalga46-sol: $(X86_KAHIN_ON)
	@PYTHONDONTWRITEBYTECODE=1 SUREC_KAHIN=dalga46_sol bash test/bm_x86_surec_harness.sh

test-drivers: dalga46-sol

.PHONY: dalga46-hda _dalga46-hda
dalga46-hda:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga46-hda
_dalga46-hda: $(BUILD)/kemgu$(EXE) $(BUILD)/codegen$(EXE) $(RT) $(RT_MMIO)
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/uygulama/hda_analog_test.kem

test-drivers: dalga46-hda

.PHONY: m900-tiny.img _m900-tiny.img
m900-tiny.img:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _m900-tiny.img
_m900-tiny.img: kem_os_usb.img
	@PYTHONDONTWRITEBYTECODE=1 python3 tests/qemu/m900_usb_imaj.py build/kem_os_usb.img build/m900-tiny.img

.PHONY: dalga46-amt
dalga46-amt:
	@PYTHONPATH=tools/amt PYTHONDONTWRITEBYTECODE=1 python3 tests/drivers/uart/m900_amt_test.py

test-drivers: dalga46-amt

.PHONY: dalga46-kabuk-bolge
dalga46-kabuk-bolge:
	+@DALGA46_BOLGE=1 $(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga43-yuk DALGA43_SURE=155 DALGA43_ARALIK=25 DALGA43_DURAK=0.8

.PHONY: dalga46-kabuk-yuk dalga46-kabuk-dort-saat
dalga46-kabuk-yuk:
	+@DALGA46_BOLGE=1 DALGA46_EN_AZ_YUK=100 DALGA46_BLOK_SINIR=2 $(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga43-yuk DALGA43_SURE=155 DALGA43_ARALIK=25 DALGA43_DURAK=0.1

dalga46-kabuk-dort-saat:
	+@DALGA46_BOLGE=1 DALGA46_CEKIRDEK_SINIR=50000 DALGA43_MASA_SINIR=50000 $(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga43-yuk DALGA43_SURE=14400 DALGA43_ARALIK=300 DALGA43_DURAK=30

.PHONY: dalga46-esp-gunluk _dalga46-esp-gunluk
dalga46-esp-gunluk:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga46-esp-gunluk
_dalga46-esp-gunluk: $(X86_KAHIN_ON) $(RT)
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/fs/acilis_gunluk_test.kem
	@bash tests/drivers/fs/dalga46_esp.sh

test-drivers: dalga46-esp-gunluk dalga46-kabuk-yuk

.PHONY: dalga46-panik _dalga46-panik
dalga46-panik:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga46-panik
_dalga46-panik: $(X86_KAHIN_ON) $(RT)
	@bash tests/drivers/fs/dalga46_panik.sh

test-drivers: dalga46-panik

.PHONY: dalga46-udp-gunluk _dalga46-udp-gunluk
dalga46-udp-gunluk:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga46-udp-gunluk
_dalga46-udp-gunluk: $(X86_KAHIN_ON)
	@bash tests/drivers/fs/dalga46_esp.sh udp_gunluk

test-drivers: dalga46-udp-gunluk

.PHONY: dalga46-acilis-menu _dalga46-acilis-menu
dalga46-acilis-menu:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga46-acilis-menu
_dalga46-acilis-menu: $(X86_KAHIN_ON)
	@bash tests/drivers/fs/dalga46_esp.sh acilis_menu

test-drivers: dalga46-acilis-menu

.PHONY: dalga46-kara-liste _dalga46-kara-liste
dalga46-kara-liste:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga46-kara-liste
_dalga46-kara-liste: $(X86_KAHIN_ON)
	@bash tests/drivers/fs/dalga46_esp.sh kara_liste

test-drivers: dalga46-kara-liste

.PHONY: dalga46-m900-kurulu _dalga46-m900-kurulu
dalga46-m900-kurulu:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga46-m900-kurulu
_dalga46-m900-kurulu: $(X86_KAHIN_ON)
	@bash tests/drivers/fs/dalga46_esp.sh m900_kurulu

test-drivers: dalga46-m900-kurulu

.PHONY: dalga46-kur-onay _dalga46-kur-onay
dalga46-kur-onay:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga46-kur-onay
_dalga46-kur-onay: $(X86_KAHIN_ON)
	@bash tests/drivers/fs/dalga46_esp.sh kur_onay

test-drivers: dalga46-kur-onay

.PHONY: dalga46-arm-tani _dalga46-arm-tani
dalga46-arm-tani:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga46-arm-tani
_dalga46-arm-tani: calistir_kem_os_arm $(X86_KAHIN_ON)
	@bash tests/drivers/fs/dalga46_arm_tani.sh

test-drivers: dalga46-arm-tani

.PHONY: dalga46-acilis-olcum _dalga46-acilis-olcum
dalga46-acilis-olcum:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga46-acilis-olcum
_dalga46-acilis-olcum: $(X86_KAHIN_ON)
	@bash tests/drivers/fs/dalga46_acilis_olcum.sh

.PHONY: dalga46-gunluk-uygulama _dalga46-gunluk-uygulama
dalga46-gunluk-uygulama:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga46-gunluk-uygulama
_dalga46-gunluk-uygulama: $(X86_KAHIN_ON)
	@bash tests/drivers/fs/dalga46_esp.sh gunluk_uygulama

test-drivers: dalga46-gunluk-uygulama

.PHONY: dalga46-log-duzey _dalga46-log-duzey
dalga46-log-duzey:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga46-log-duzey
_dalga46-log-duzey: $(X86_KAHIN_ON)
	@bash tests/drivers/fs/dalga46_esp.sh log_duzey

test-drivers: dalga46-log-duzey
