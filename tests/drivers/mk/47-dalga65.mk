
.PHONY: test-dalga65 dalga65-ses _dalga65-ses
test-dalga65: dalga65-ses
dalga65-ses:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga65-ses
_dalga65-ses: $(X86_KAHIN_ON)
	@for d in kemgu codegen; do python3 -B tests/drivers/ses/dalga65.py build/$$d || exit $$?; done

.PHONY: dalga65-seri _dalga65-seri
test-dalga65: dalga65-seri
dalga65-seri:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga65-seri
_dalga65-seri: $(X86_KAHIN_ON)
	@for d in kemgu codegen; do python3 -B tests/drivers/uart/dalga65_seri.py build/$$d || exit $$?; done

.PHONY: dalga65-sol
test-dalga65: dalga65-sol
dalga65-sol:
	@python3 -B tests/qemu/dalga65_sol_test.py -v

.PHONY: dalga65-okuyucu _dalga65-okuyucu dalga65-konak
test-dalga65: dalga65-konak dalga65-okuyucu
dalga65-konak:
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/uygulama/t6_*_test.kem
DALGA65_KIP ?= duzen alan odak
dalga65-okuyucu:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _$@
_dalga65-okuyucu: $(X86_KAHIN_ON)
	@for kip in $(DALGA65_KIP); do for d in kemgu codegen; do KEMGU_ELF_ONBELLEK=1 python3 -B tools/kapi/konak.py x86_64 tests/qemu tests/drivers/disk tests/drivers/ag tools -- tests/qemu/okuyucu65.py build/$$d $$kip $(DALGA65_ORNEK) || exit $$?; done; done

test-dalga65: dalga44-kayit
