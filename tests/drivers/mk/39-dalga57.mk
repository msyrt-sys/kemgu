
.PHONY: dalga57-korpus _dalga57-korpus
test-drivers: dalga57-korpus
dalga57-korpus:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga57-korpus
_dalga57-korpus: $(X86_KAHIN_ON) $(BUILD)/kdl_runtime.o
	@KEMGU_ELF_ONBELLEK=1 bash tests/drivers/dalga54.sh korpus 57

.PHONY: dalga57-arm-oz _dalga57-arm-oz
test-drivers: dalga57-arm-oz
dalga57-arm-oz:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga57-arm-oz
_dalga57-arm-oz: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@for d in kemgu codegen; do python3 -B tests/qemu/dalga57_arm_oz.py build/$$d || exit $$?; done

.PHONY: dalga57-derle _dalga57-derle
test-drivers: dalga57-derle
dalga57-derle:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga57-derle
_dalga57-derle: $(X86_KAHIN_ON) $(BUILD)/kdl_runtime.o
	@KEMGU_ELF_ONBELLEK=1 bash tests/drivers/dalga54.sh derle 57

.PHONY: dalga57-ayikla _dalga57-ayikla
test-drivers: dalga57-ayikla
dalga57-ayikla:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga57-ayikla
_dalga57-ayikla: $(X86_KAHIN_ON) $(BUILD)/kdl_runtime.o
	@KEMGU_ELF_ONBELLEK=1 bash tests/drivers/dalga54.sh ayikla 57
