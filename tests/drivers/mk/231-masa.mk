ifndef MASA231_DAHIL
MASA231_DAHIL := 1
.PHONY: calistir_masa231 masa231_pc
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_dalga35_arm_parite: calistir_masa231
calistir_seri_qmp: masa231_pc
calistir_masa231 masa231_pc: private export KEMGU_ELF_ONBELLEK := 1
calistir_masa231 masa231_pc: $(BUILD)/codegen$(EXE) $(wildcard tests/masa231/*) tests/masa218/olc.py tests/cekirdek207/say207.c
calistir_masa231: calistir_kem_os_arm $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o $(BUILD)/kdl_runtime_mmio.o
	@python3 -B -X utf8 tests/masa231/alan.py
	@$(D102_ARM) tests/masa231/kapi.py arm
masa231_pc: $(X86_KAHIN_ON)
	@$(D102_KONAK) yalniz:x86_64 $(D102_YOLLAR) -- tests/masa231/kapi.py pc
else
calistir_masa231 masa231_pc:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
