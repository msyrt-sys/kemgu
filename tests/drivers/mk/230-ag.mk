ifndef AG230_DAHIL
AG230_DAHIL := 1
.PHONY: calistir_ag230
calistir_dalga35_arm_parite: calistir_ag230
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_ag230: private export KEMGU_ELF_ONBELLEK := 1
calistir_ag230: calistir_kem_os_arm $(BUILD)/codegen$(EXE) $(BUILD)/kdl_runtime.o $(BUILD)/kdl_runtime_mmio.o \
        $(wildcard tests/ag230/*) tests/ag227/olc227.py tests/cekirdek207/olc207.py tests/cekirdek207/say207.c tests/ag196/boz.py
	@$(D102_KONAK) yalniz:aarch64 $(D102_YOLLAR) -- tests/ag230/kapi.py
else
calistir_ag230:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
