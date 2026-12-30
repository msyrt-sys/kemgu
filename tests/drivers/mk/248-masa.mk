ifndef MASA248_DAHIL
MASA248_DAHIL := 1
.PHONY: calistir_masa248 masa248_pc
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_dalga35_arm_parite: calistir_masa248
calistir_seri_qmp: masa248_pc
calistir_masa248 masa248_pc: private export KEMGU_ELF_ONBELLEK := 1
calistir_masa248 masa248_pc: $(BUILD)/codegen$(EXE) $(wildcard tests/masa248/*) tests/masa218/olc.py tests/cekirdek207/say207.c
calistir_masa248: calistir_kem_os_arm
	@timeout 240 $(D102_ARM) tests/masa248/kapi.py arm
masa248_pc: $(X86_KAHIN_ON)
	@$(D102_KONAK) yalniz:x86_64 $(D102_YOLLAR) -- tests/masa248/kapi.py pc
else
calistir_masa248 masa248_pc:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
