ifndef KAPI301_DAHIL
KAPI301_DAHIL := 1
.PHONY: calistir_kapi301
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_dalga35_arm_parite: calistir_kapi301
calistir_kapi301: private export KEMGU_ELF_ONBELLEK := 1
calistir_kapi301: private export KEMGU_HIZLANDIRICI := tcg
calistir_kapi301: calistir_kem_os_arm $(BUILD)/codegen$(EXE) tests/kapi301/kapi301.py tests/kapi301/kapi301.kem.in
	@timeout 180 $(D102_ARM) tests/kapi301/kapi301.py
else
calistir_kapi301:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
