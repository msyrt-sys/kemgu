
.PHONY: test-dalga68 _dalga68
test-dalga68:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga68
_dalga68: $(X86_KAHIN_ON)
	@PYTHONPATH=tests/qemu:tests/drivers/disk:tools/codex python3 -B tests/qemu/dalga68.py $(BOLUM)
