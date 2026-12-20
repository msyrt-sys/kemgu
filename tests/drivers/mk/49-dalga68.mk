
.PHONY: test-dalga68 _dalga68
test-dalga68:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga68
_dalga68: $(X86_KAHIN_ON)
	@python3 -B tools/kapi/konak.py konak tests/qemu tests/drivers/disk tools/codex -- tests/qemu/dalga68.py $(BOLUM)
