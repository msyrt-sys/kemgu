ifndef ONBELLEK197_DAHIL
ONBELLEK197_DAHIL := 1
.PHONY: calistir_onbellek197
calistir_dalga35_arm_parite: calistir_onbellek197
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
.PHONY: onbellek197_pc
onbellek197_pc: $(X86_KAHIN_ON)
	@UEFI_PC_URET=1 UEFI_PC_GECICI=1 python3 -B -X utf8 tests/onbellek197/imaj197.py $(BUILD)/onbellek197_pc
calistir_onbellek197: private export KEMGU_HIZLANDIRICI := tcg
calistir_onbellek197: $(X86_KAHIN_ON) calistir_kem_os_arm $(BUILD)/codegen$(EXE) tests/qemu/say115.c
	@$(D102_KONAK) yalniz:aarch64 $(D102_YOLLAR) tests/onbellek193 tests/hizos186 -- tests/onbellek197/baslat.py
	@$(D102_KONAK) yalniz:aarch64 $(D102_YOLLAR) tests/onbellek193 tests/hizos186 -- tests/onbellek197/arm.py
	@$(D102_KONAK) yalniz:aarch64 $(D102_YOLLAR) tests/onbellek193 -- tests/onbellek197/boz197.py
	@$(D102_KONAK) yalniz:x86_64 $(D102_YOLLAR) tests/hizos186 -- tests/onbellek197/pc.py
.PHONY: onbellek197_kenar
onbellek197_kenar: $(X86_KAHIN_ON) calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@$(D102_KONAK) yalniz:aarch64 $(D102_YOLLAR) tests/onbellek193 tests/hizos186 -- tests/onbellek197/kenar.py arm
	@$(D102_KONAK) yalniz:x86_64 $(D102_YOLLAR) tests/onbellek193 tests/hizos186 -- tests/onbellek197/kenar.py pc
else
calistir_onbellek197:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
