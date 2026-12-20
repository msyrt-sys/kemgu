
.PHONY: test-dalga69 dalga69-birim
test-dalga69: dalga69-birim
dalga69-birim:
	+$(MAKE) $(KEMGU) build/codegen$(EXE) $(RT)
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/ag/mavlink_*_test.kem

.PHONY: dalga69-qemu _dalga69-qemu
test-dalga69: dalga69-qemu
dalga69-qemu: dalga69-birim
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga69-qemu
_dalga69-qemu: $(X86_KAHIN_ON) calistir_kem_os_arm
	@for d in kemgu codegen; do python3 -B tests/drivers/mavlink/takim.py build/$$d || exit $$?; done

.PHONY: dalga69-belge
test-dalga69: dalga69-belge
dalga69-belge:
	@python3 -B tests/drivers/mavlink/belge.py
