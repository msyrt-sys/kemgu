ifndef MASA218_DAHIL
MASA218_DAHIL := 1
.PHONY: calistir_masa218 masa218_pc masa218_boz
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_dalga35_arm_parite: calistir_masa218
calistir_seri_qmp: masa218_pc
calistir_masa218 masa218_pc masa218_boz: private export KEMGU_ELF_ONBELLEK := 1
calistir_masa218 masa218_pc masa218_boz: $(BUILD)/codegen$(EXE) $(wildcard tests/masa218/*) tests/cekirdek207/say207.c
calistir_masa218 masa218_boz: calistir_kem_os_arm
calistir_masa218: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o $(BUILD)/kdl_runtime_mmio.o
	@python3 -B -u -X utf8 tests/masa218/piksel.py
	@$(D102_ARM) tests/masa218/genis.py
	@$(D102_ARM) tests/masa218/kapi.py arm
masa218_pc: $(X86_KAHIN_ON)
	@$(D102_KONAK) yalniz:x86_64 $(D102_YOLLAR) -- tests/masa218/kapi.py pc
masa218_boz:
	@$(D102_ARM) tests/masa218/boz.py
else
calistir_masa218 masa218_pc masa218_boz:
	+$(MAKE) -f Makefile -f tests/drivers/mk/218-masa.mk $@
endif
endif
