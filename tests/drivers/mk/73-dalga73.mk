.PHONY: test-dalga73 dalga73-pxe _dalga73-pxe
test-drivers: test-dalga73
test-dalga73: dalga73-pxe

dalga73-pxe:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga73-pxe

_dalga73-pxe: $(X86_KAHIN_ON)
	@python3 -B tests/drivers/uart/dalga73_imaj.py
	@python3 -B tests/drivers/uart/dalga73_pxe.py
