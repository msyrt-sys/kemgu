ifndef BELGE268_DAHIL
BELGE268_DAHIL := 1
.PHONY: calistir_belge268
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_dalga35_arm_parite: calistir_belge268
calistir_belge268: private export KEMGU_ELF_ONBELLEK := 1
calistir_belge268: private export KEMGU_HIZLANDIRICI := tcg
calistir_belge268: calistir_kem_os_arm $(BUILD)/codegen$(EXE) test/kullanici/masaustu.kem \
        $(wildcard tests/belge268/*.py test/kullanici/tarayici/*.kem) tests/masa261/masa.py \
        tests/masa254/gunluk.py tests/masa248/olc248.py tests/masa248/bellek.kem.in \
        tests/masa218/olc.py tests/cekirdek207/say207.c tests/qemu/cizim135.kem.in
	@timeout 240 $(D102_ARM) tests/belge268/kapi.py
else
calistir_belge268:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
