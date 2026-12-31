ifndef ACILIS223_DAHIL
ACILIS223_DAHIL := 1
.PHONY: calistir_acilis223
calistir_dalga35_arm_parite: calistir_acilis223
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
D223_KONAK := python3 -B -u -X utf8 tools/kapi/konak.py
D223_YOLLAR := tests/qemu tests/drivers/uart tests/drivers/disk tests/drivers/ag tools tools/codex
calistir_acilis223: private export KEMGU_ELF_ONBELLEK := 1
calistir_acilis223: $(X86_KAHIN_ON) calistir_kem_os_arm $(BUILD)/kdl_runtime.o \
        $(BUILD)/kdl_runtime_mmio.o $(wildcard tests/acilis223/*)
	@$(D223_KONAK) yalniz:aarch64 $(D223_YOLLAR) -- tests/acilis223/kapi.py arm
	@$(D223_KONAK) yalniz:x86_64 $(D223_YOLLAR) -- tests/acilis223/kapi.py pc
else
calistir_acilis223:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
