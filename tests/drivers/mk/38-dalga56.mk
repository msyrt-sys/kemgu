
.PHONY: dalga56-korpus _dalga56-korpus
test-drivers: dalga56-korpus
dalga56-korpus:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga56-korpus
_dalga56-korpus: $(X86_KAHIN_ON) $(BUILD)/kdl_runtime.o
	@KEMGU_ELF_ONBELLEK=1 bash tests/drivers/dalga54.sh korpus 56

.PHONY: dalga56-sinir _dalga56-sinir
test-drivers: dalga56-sinir
dalga56-sinir:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga56-sinir
_dalga56-sinir: $(X86_KAHIN_ON) $(BUILD)/kdl_runtime.o
	@KEMGU_ELF_ONBELLEK=1 bash tests/drivers/dalga54.sh sinir 56

.PHONY: dalga56-bolge _dalga56-bolge
test-drivers: dalga56-bolge
dalga56-bolge:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga56-bolge
_dalga56-bolge: $(X86_KAHIN_ON)
	@KEMGU_ELF_ONBELLEK=1 bash tests/drivers/dalga54.sh bolge 56

.PHONY: dalga56-arm _dalga56-arm
test-drivers: dalga56-arm
dalga56-arm:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga56-arm
_dalga56-arm: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@for d in kemgu codegen; do \
	  python3 -B tests/qemu/dalga53_arm_llvm.py build/$$d --ir || exit $$?; \
	done

.PHONY: dalga56-yazmac _dalga56-yazmac
test-drivers: dalga56-yazmac
dalga56-yazmac:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga56-yazmac
_dalga56-yazmac: $(X86_KAHIN_ON) $(BUILD)/kdl_runtime.o
	@KEMGU_ELF_ONBELLEK=1 bash tests/drivers/dalga54.sh yazmac 56

.PHONY: dalga56-oz _dalga56-oz
test-drivers: dalga56-oz
dalga56-oz:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga56-oz
_dalga56-oz: $(X86_KAHIN_ON) $(BUILD)/kdl_runtime.o
	@python3 -B tools/codex/dalga56_oz.py
	@KEMGU_ELF_ONBELLEK=1 bash tests/drivers/dalga54.sh oz_konuk 56
