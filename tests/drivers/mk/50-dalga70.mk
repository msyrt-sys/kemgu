
.PHONY: test-dalga70
test-dalga70:
	+$(MAKE) -f Makefile build/kemgu$(EXE) build/codegen$(EXE) $(RT)
	@python3 -B tests/drivers/d70/kapi.py $(BOLUM)

.PHONY: qemu-dalga70 _qemu-dalga70
qemu-dalga70:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _qemu-dalga70
_qemu-dalga70: $(X86_KAHIN_ON) calistir_kem_os_arm
	@python3 -Bu tests/drivers/d70/iki.py build/codegen$(EXE) || exit $$?

.PHONY: olcum-dalga70 _olcum-dalga70
olcum-dalga70:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _olcum-dalga70
_olcum-dalga70: $(X86_KAHIN_ON) calistir_kem_os_arm
	@python3 -B tests/drivers/d70/yigin.py
	@python3 -Bu tests/drivers/d70/olcum.py build/codegen$(EXE) || exit $$?
