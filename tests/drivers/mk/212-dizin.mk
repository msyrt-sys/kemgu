ifndef DIZIN212_DAHIL
DIZIN212_DAHIL := 1
.PHONY: calistir_dizin212
calistir_dalga35_arm_parite: calistir_dizin212
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
# Komut sayaci TCG ister, iki imaj da her konakta kurulur. Adimlar kosut.
calistir_dizin212: private export KEMGU_HIZLANDIRICI := tcg
calistir_dizin212: $(X86_KAHIN_ON) calistir_kem_os_arm $(BUILD)/kemgu$(EXE) $(BUILD)/codegen$(EXE) $(BUILD)/kdl_runtime.o \
        tests/qemu/say115.c $(wildcard tests/dizin212/*) $(wildcard tests/yazma209/*)
	@$(D102_KONAK) yalniz:aarch64 $(D102_YOLLAR) tests/onbellek193 tests/hizos186 tests/onbellek197 -- tests/dizin212/kapi.py
else
calistir_dizin212:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
