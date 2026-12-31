ifndef AYAR274_DAHIL
AYAR274_DAHIL := 1
.PHONY: calistir_ayar274
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_dalga35_arm_parite: calistir_ayar274
calistir_ayar274: private export KEMGU_ELF_ONBELLEK := 1
calistir_ayar274: private export KEMGU_HIZLANDIRICI := tcg
calistir_ayar274: calistir_kem_os_arm $(X86_KAHIN_ON) $(BUILD)/codegen$(EXE) tests/ayar274/ayar.py tests/ayar274/olay.kem.in tests/masa218/olc.py test/kullanici/masaustu.kem
	@timeout 180 $(D102_ARM) tests/ayar274/ayar.py
else
calistir_ayar274:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
