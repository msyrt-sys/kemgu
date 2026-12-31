ifndef ADIL300_DAHIL
ADIL300_DAHIL := 1
.PHONY: calistir_adil300
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_dalga35_arm_parite: calistir_adil300
calistir_adil300: private export KEMGU_ELF_ONBELLEK := 1
calistir_adil300: private export KEMGU_HIZLANDIRICI := tcg
calistir_adil300: calistir_kem_os_arm $(BUILD)/codegen$(EXE) tests/adil300/adil.py tests/adil300/adil.kem.in \
        tests/qemu/uygulama/masa170.kem
	@timeout 180 $(D102_ARM) tests/adil300/adil.py
else
calistir_adil300:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
