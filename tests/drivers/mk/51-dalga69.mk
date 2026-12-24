
.PHONY: test-dalga69 dalga69-birim
test-dalga69: dalga69-birim

.PHONY: dalga69-qemu _dalga69-qemu
test-dalga69: dalga69-qemu
dalga69-qemu: $(if $(D84_BITEN),,dalga69-birim)
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga69-qemu
_dalga69-qemu: $(X86_KAHIN_ON) calistir_kem_os_arm
	@python3 -B tests/drivers/mavlink/takim.py build/codegen$(EXE) || exit $$?

.PHONY: dalga69-belge
test-dalga69: dalga69-belge
dalga69-belge:
	@python3 -B tests/drivers/mavlink/belge.py
