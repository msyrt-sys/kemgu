ifndef MASA261_DAHIL
MASA261_DAHIL := 1
.PHONY: calistir_masa261
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_dalga35_arm_parite: calistir_masa261
calistir_masa261: private export KEMGU_ELF_ONBELLEK := 1
calistir_masa261: private export KEMGU_HIZLANDIRICI := tcg
calistir_masa261: calistir_kem_os_arm $(BUILD)/codegen$(EXE) tests/masa261/masa.py tests/masa261/bekle.kem.in tests/masa254/gunluk.py tests/masa218/olc.py tests/qemu/cizim135.kem.in
	@timeout 240 $(D102_ARM) tests/masa261/masa.py
else
calistir_masa261:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
