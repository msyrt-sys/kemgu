.PHONY: test-dalga73 dalga73-pxe _dalga73-pxe
test-drivers: test-dalga73
test-dalga73: dalga73-pxe

dalga73-pxe:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga73-pxe

_dalga73-pxe: $(X86_KAHIN_ON)
	@python3 -B tests/drivers/uart/dalga73_imaj.py
	@python3 -B tests/drivers/uart/dalga73_yenile.py
	@python3 -B tests/drivers/uart/dalga73_pxe.py

.PHONY: dalga73-hat _dalga73-hat
test-dalga73: dalga73-hat
dalga73-hat:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga73-hat

_dalga73-hat: $(X86_KAHIN_ON) calistir_kem_os_arm
	@python3 -B tests/drivers/uart/dalga73_cift.py
	@python3 -B tests/drivers/uart/dalga73_muhur.py
	@for d in kemgu codegen; do python3 -B tests/drivers/gizli/ram73.py build/$$d || exit $$?; done
	@for d in kemgu codegen; do python3 -B tests/drivers/gizli/arm73.py build/$$d || exit $$?; done
