ifndef CEKIRDEK200_DAHIL
CEKIRDEK200_DAHIL := 1
.PHONY: calistir_cekirdek200
calistir_dalga35_arm_parite: calistir_cekirdek200
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_cekirdek200: export KEMGU_HIZLANDIRICI := tcg
calistir_cekirdek200: $(X86_KAHIN_ON) calistir_kem_os_arm $(BUILD)/codegen$(EXE) $(wildcard tests/cekirdek200/*)
	@$(D102_KONAK) yalniz:aarch64 $(D102_YOLLAR) tests/hizos186 tests/onbellek197 -- tests/cekirdek200/kapi.py arm
	@$(D102_KONAK) yalniz:x86_64 $(D102_YOLLAR) tests/hizos186 tests/onbellek197 -- tests/cekirdek200/kapi.py pc
else
calistir_cekirdek200:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
