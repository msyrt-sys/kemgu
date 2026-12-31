ifndef AKTARIM213_DAHIL
AKTARIM213_DAHIL := 1
.PHONY: calistir_aktarim213
calistir_dalga35_arm_parite: calistir_aktarim213
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_aktarim213: private export KEMGU_HIZLANDIRICI := tcg
calistir_aktarim213: private export KEMGU_ELF_ONBELLEK := 1
calistir_aktarim213: $(X86_KAHIN_ON) $(BUILD)/kemgu$(EXE) $(BUILD)/codegen$(EXE) $(BUILD)/kdl_runtime.o \
        $(wildcard tests/aktarim213/*) $(wildcard tests/cekirdek207/*) tests/onbellek197/imaj197.py tests/ag196/boz.py
	@$(D102_KONAK) yalniz:aarch64 $(D102_YOLLAR) tests/onbellek197 tests/hizos186 -- tests/aktarim213/kapi.py
else
calistir_aktarim213:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
