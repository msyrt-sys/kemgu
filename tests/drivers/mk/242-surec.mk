ifndef SUREC242_DAHIL
SUREC242_DAHIL := 1
.PHONY: calistir_surec242
calistir_dalga35_arm_parite: calistir_surec242
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_surec242: private export KEMGU_HIZLANDIRICI := tcg
calistir_surec242: private export KEMGU_ELF_ONBELLEK := 1
calistir_surec242: $(X86_KAHIN_ON) calistir_kem_os_arm $(BUILD)/codegen$(EXE) \
        $(wildcard tests/surec242/*) tests/cekirdek207/olc207.py tests/cekirdek207/say207.c \
        tests/onbellek197/imaj197.py tests/hizos186/bos.kem.in tests/hizos186/is.kem.in tests/hizos186/es.kem.in
	@$(D102_KONAK) yalniz:aarch64 $(D102_YOLLAR) -- tests/surec242/kapi.py arm64
	@$(D102_KONAK) yalniz:x86_64 $(D102_YOLLAR) -- tests/surec242/kapi.py x86_64
else
calistir_surec242:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
