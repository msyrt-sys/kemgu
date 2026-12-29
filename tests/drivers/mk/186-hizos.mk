ifndef HIZOS186_DAHIL
HIZOS186_DAHIL := 1
.PHONY: calistir_hizos186
# ARM alt yapımında kökün ürettiği imajı yeniden kullan.
calistir_dalga35_arm_parite: calistir_hizos186
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_hizos186: calistir_kem_os_arm $(BUILD)/codegen$(EXE) tests/qemu/say115.c $(wildcard tests/hizos186/*.kem.in)
	@$(D102_ARM) tests/hizos186/kapi.py
else
calistir_hizos186:
	+$(MAKE) -f Makefile -f tests/drivers/mk/186-hizos.mk $@
endif
endif
