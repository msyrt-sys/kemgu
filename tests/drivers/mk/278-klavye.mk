ifndef KLAVYE278_DAHIL
KLAVYE278_DAHIL := 1
.PHONY: calistir_klavye278
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_dalga35_arm_parite: calistir_klavye278
calistir_klavye278: private export KEMGU_ELF_ONBELLEK := 1
calistir_klavye278: private export KEMGU_HIZLANDIRICI := tcg
calistir_klavye278: calistir_kem_os_arm $(BUILD)/codegen$(EXE) tests/klavye278/klavye.py tests/masa218/olc.py test/kullanici/masaustu.kem
	@timeout 240 $(D102_ARM) tests/klavye278/klavye.py
else
calistir_klavye278:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
