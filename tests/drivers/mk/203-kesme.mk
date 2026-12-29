ifndef KESME203_DAHIL
KESME203_DAHIL := 1
.PHONY: calistir_kesme203
calistir_dalga35_arm_parite: calistir_kesme203
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_kesme203: private export KEMGU_HIZLANDIRICI := tcg
calistir_kesme203: $(X86_KAHIN_ON) calistir_kem_os_arm $(BUILD)/codegen$(EXE) $(wildcard tests/cekirdek203/* tests/cekirdek200/*) tests/qemu/kesme111.kem
	@$(D102_KONAK) yalniz:aarch64 $(D102_YOLLAR) tests/hizos186 tests/cekirdek200 -- tests/cekirdek203/kapi.py
	@$(D102_KONAK) yalniz:x86_64 $(D102_YOLLAR) tests/onbellek197 -- tests/cekirdek203/pc.py
else
calistir_kesme203:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
