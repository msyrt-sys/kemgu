
.PHONY: dalga54-model _dalga54-model
test-drivers: dalga54-model
dalga54-model:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga54-model
_dalga54-model: $(X86_KAHIN_ON) $(RT)
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/pci/donanim_test.kem
	@PYTHONPATH=tools python3 -B tests/qemu/dalga54_benzerlik.py
	@bash tests/drivers/dalga54.sh model

.PHONY: dalga54-g6 _dalga54-g6
test-drivers: dalga54-g6
dalga54-g6:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga54-g6
_dalga54-g6: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga54.sh g6

.PHONY: dalga54-sol _dalga54-sol
test-drivers: dalga54-sol
dalga54-sol:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga54-sol
_dalga54-sol: $(X86_KAHIN_ON) $(RT)
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/pci/donanim_test.kem
	@bash tests/drivers/dalga54.sh sol

.PHONY: dalga54-menu _dalga54-menu
test-drivers: dalga54-menu
dalga54-menu:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga54-menu
_dalga54-menu: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga54.sh menu

.PHONY: dalga54-elf _dalga54-elf
test-drivers: dalga54-elf
dalga54-elf:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga54-elf
_dalga54-elf: $(X86_KAHIN_ON)
	@KEMGU_ELF_ONBELLEK=1 bash tests/drivers/dalga54.sh elf

.PHONY: dalga54-arm _dalga54-arm
test-drivers: dalga54-arm
dalga54-arm:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga54-arm
_dalga54-arm: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@python3 -B tools/kapi/konak.py aarch64 tests/qemu tools -- tests/qemu/dalga54_arm.py

.PHONY: dalga54-olcum _dalga54-olcum
dalga54-olcum:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga54-olcum
_dalga54-olcum: $(X86_KAHIN_ON)
	@for d in kemgu codegen; do python3 -B tests/qemu/dalga54_olcum.py build/$$d || exit $$?; done

.PHONY: dalga54-solmenu _dalga54-solmenu
test-drivers: dalga54-solmenu
dalga54-solmenu:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga54-solmenu
_dalga54-solmenu: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga54.sh solmenu

.PHONY: dalga54-m2 _dalga54-m2
test-drivers: dalga54-m2
dalga54-m2:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga54-m2
_dalga54-m2: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga54.sh m2
