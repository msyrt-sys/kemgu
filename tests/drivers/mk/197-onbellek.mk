ifndef ONBELLEK197_DAHIL
ONBELLEK197_DAHIL := 1
.PHONY: calistir_onbellek197
calistir_dalga35_arm_parite: calistir_onbellek197
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_onbellek197: calistir_kem_os_arm $(BUILD)/codegen$(EXE) tests/qemu/say115.c
	@$(D102_KONAK) yalniz:aarch64 $(D102_YOLLAR) tests/onbellek193 tests/hizos186 -- tests/onbellek197/baslat.py
else
calistir_onbellek197:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
