
.PHONY: test-dalga63 dalga63-pci _dalga63-pci
test-drivers: test-dalga63
test-dalga63: dalga63-pci calistir_dalga27_arm_nvme
.PHONY: dalga63-durum _dalga63-durum
test-dalga63: dalga63-durum
.PHONY: dalga63-buyuk _dalga63-buyuk
test-dalga63: dalga63-buyuk
.PHONY: dalga63-ahci _dalga63-ahci
.PHONY: dalga63-red _dalga63-red
test-dalga63: dalga63-ahci dalga63-red
.PHONY: dalga63-wav _dalga63-wav dalga63-akis _dalga63-akis dalga63-kodek _dalga63-kodek
test-dalga63: dalga63-wav dalga63-akis dalga63-kodek
dalga63-red dalga63-durum dalga63-buyuk dalga63-ahci dalga63-wav dalga63-kodek dalga63-akis dalga63-pci:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _$@
_dalga63-pci: dalga63-bar
.PHONY: dalga63-bar
dalga63-bar: $(X86_KAHIN_ON)
	@python3 -B tests/qemu/dalga63_bar.py
_dalga63-red _dalga63-durum _dalga63-buyuk _dalga63-ahci _dalga63-wav _dalga63-pci _dalga63-kodek _dalga63-akis: $(X86_KAHIN_ON)
	@for d in kemgu codegen; do python3 -B tools/kapi/konak.py x86_64 tests/qemu tests/drivers/disk tests/drivers/ag tools -- tests/qemu/dalga63.py build/$$d $(patsubst _dalga63-%,%,$@) || exit $$?; done

.PHONY: dalga63-konak dalga63-okuyucu _dalga63-okuyucu
test-dalga63: dalga63-konak dalga63-okuyucu
dalga63-konak:
	@python3 -B tools/kapi/guvensiz.py --derleyici build/codegen
	@python3 -B tests/drivers/tarayici/envanter.py
	@python3 -B tests/drivers/tarayici/belge.py
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/uygulama/t5_*_test.kem

DALGA63_KIP ?= kutu sekme onbellek indir hatalar ses
dalga63-okuyucu:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _$@
_dalga63-okuyucu: $(X86_KAHIN_ON)
	@for kip in $(DALGA63_KIP); do for d in kemgu codegen; do KEMGU_ELF_ONBELLEK=1 python3 -B tools/kapi/konak.py x86_64 tests/qemu tests/drivers/disk tests/drivers/ag tools -- tests/qemu/okuyucu63.py build/$$d $$kip $(DALGA63_ORNEK) || exit $$?; done; done
