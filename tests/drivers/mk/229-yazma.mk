ifndef YAZMA229_DAHIL
YAZMA229_DAHIL := 1
.PHONY: calistir_yazma229
calistir_dalga35_arm_parite: calistir_yazma229
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_yazma229: calistir_kem_os_arm $(BUILD)/kemgu$(EXE) $(BUILD)/codegen$(EXE) $(BUILD)/kdl_runtime.o tests/qemu/say115.c $(wildcard tests/yazma229/*)
	@$(D102_KONAK) yalniz:aarch64 $(D102_YOLLAR) tests/hizos186 tests/oshiz220 tests/yazma209 -- tests/yazma229/kapi229.py
else
calistir_yazma229:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
