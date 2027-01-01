ifndef OLCEK270_DAHIL
OLCEK270_DAHIL := 1
.PHONY: calistir_olcek270
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_dalga35_arm_parite: calistir_olcek270
calistir_olcek270: private export KEMGU_ELF_ONBELLEK := 1
calistir_olcek270: private export KEMGU_HIZLANDIRICI := tcg
calistir_olcek270: calistir_kem_os_arm $(BUILD)/codegen$(EXE) tests/olcek270/olcek.py $(wildcard tests/olcek270/*.kem.in) tests/masa218/olc.py tools/kosucu/masa120.py
	@timeout 240 $(D102_ARM) tests/olcek270/olcek.py
else
calistir_olcek270:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
