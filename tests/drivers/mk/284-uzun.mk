ifndef UZUN284_DAHIL
UZUN284_DAHIL := 1
.PHONY: calistir_uzun284
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_dalga35_arm_parite: calistir_uzun284
calistir_uzun284: private export KEMGU_ELF_ONBELLEK := 1
calistir_uzun284: private export KEMGU_HIZLANDIRICI := tcg
calistir_uzun284: calistir_kem_os_arm $(BUILD)/codegen$(EXE) test/kullanici/masaustu.kem \
        test/kullanici/indir.kem tests/uzun284/gun.py tests/uzun284/gun.kem.in \
        tests/uzun284/denetim.py tests/masa218/olc.py tests/qemu/cizim135.kem.in
	@timeout 180 $(D102_ARM) tests/uzun284/gun.py
else
calistir_uzun284:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
