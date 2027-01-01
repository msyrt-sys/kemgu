ifndef DOSYA281_DAHIL
DOSYA281_DAHIL := 1
.PHONY: calistir_dosya281
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_dalga35_arm_parite: calistir_dosya281
calistir_dosya281: private export KEMGU_ELF_ONBELLEK := 1
calistir_dosya281: private export KEMGU_HIZLANDIRICI := tcg
calistir_dosya281: calistir_kem_os_arm $(BUILD)/codegen$(EXE) test/kullanici/masaustu.kem \
        tests/dosya281/dosya.py tests/masa261/masa.py tests/masa254/gunluk.py tests/masa218/olc.py \
        tests/qemu/cizim135.kem.in tests/cekirdek207/say207.c
	@timeout 120 $(D102_ARM) tests/dosya281/dosya.py --olc
else
calistir_dosya281:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
