ifndef MASA254_DAHIL
MASA254_DAHIL := 1
.PHONY: calistir_masa254
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_dalga35_arm_parite: calistir_masa254
calistir_masa254: private export KEMGU_ELF_ONBELLEK := 1
calistir_masa254: private export KEMGU_HIZLANDIRICI := tcg
calistir_masa254: calistir_kem_os_arm $(BUILD)/codegen$(EXE) tests/masa254/gunluk.py tests/masa218/olc.py tests/qemu/cizim135.kem.in
	@timeout 240 $(D102_ARM) tests/masa254/gunluk.py
else
calistir_masa254:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
