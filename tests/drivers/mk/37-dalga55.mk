
.PHONY: dalga55-ir _dalga55-ir
test-drivers: dalga55-ir
dalga55-ir:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga55-ir
_dalga55-ir: $(X86_KAHIN_ON)
	@KEMGU_ELF_ONBELLEK=1 bash tests/drivers/dalga54.sh ir 55

.PHONY: dalga55-korpus _dalga55-korpus
test-drivers: dalga55-korpus
dalga55-korpus:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga55-korpus
_dalga55-korpus: $(X86_KAHIN_ON) $(BUILD)/kdl_runtime.o
	@KEMGU_ELF_ONBELLEK=1 bash tests/drivers/dalga54.sh korpus 55

.PHONY: dalga55-f5 _dalga55-f5
test-drivers: dalga55-f5
dalga55-f5:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga55-f5
_dalga55-f5: $(X86_KAHIN_ON)
	@for d in kemgu codegen; do KEMGU_ELF_ONBELLEK=1 python3 -B tools/kapi/konak.py x86_64 tests/qemu tests/drivers/disk -- tests/qemu/dalga52_duzenle.py build/$$d --f5 || exit $$?; done

.PHONY: dalga55-ornek _dalga55-ornek
test-drivers: dalga55-ornek
dalga55-ornek:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga55-ornek
_dalga55-ornek: $(X86_KAHIN_ON)
	@for d in kemgu codegen; do KEMGU_ELF_ONBELLEK=1 python3 -B tools/kapi/konak.py x86_64 tests/qemu tests/drivers/disk -- tests/qemu/dalga52_duzenle.py build/$$d --ornekler || exit $$?; done

.PHONY: dalga55-cavs _dalga55-cavs
test-drivers: dalga55-cavs
dalga55-cavs:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga55-cavs
_dalga55-cavs: $(X86_KAHIN_ON)
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/pci/donanim_test.kem
	@for d in kemgu codegen; do python3 -B tools/kapi/konak.py x86_64 tests/qemu tests/drivers/disk tools -- tests/qemu/dalga55_cavs.py build/$$d || exit $$?; done

.PHONY: dalga55-usb _dalga55-usb
test-drivers: dalga55-usb
dalga55-usb:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga55-usb
_dalga55-usb: $(X86_KAHIN_ON)
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/usb/xhci_kayit_test.kem tests/drivers/usb/xhci_port_bekleme_test.kem
	@bash tests/drivers/dalga54.sh usb 55
