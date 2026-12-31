ifndef VEKTOR205_DAHIL
VEKTOR205_DAHIL := 1
.PHONY: calistir_vektor205
calistir_dalga35_arm_parite: calistir_vektor205
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_vektor205: $(X86_KAHIN_ON) calistir_kem_os_arm $(BUILD)/codegen$(EXE) $(wildcard tests/vektor205/*)
	@$(D102_KONAK) konak $(D102_YOLLAR) -- tests/vektor205/ikili.py
	@$(D102_KONAK) yalniz:aarch64 $(D102_YOLLAR) tests/onbellek197 -- tests/vektor205/durum.py arm
	@$(D102_KONAK) yalniz:x86_64 $(D102_YOLLAR) tests/onbellek197 -- tests/vektor205/durum.py pc
else
calistir_vektor205:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
