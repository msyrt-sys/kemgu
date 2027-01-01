ifndef HTML264_DAHIL
HTML264_DAHIL := 1
.PHONY: calistir_html264
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_dalga35_arm_parite: calistir_html264
calistir_html264: private export KEMGU_ELF_ONBELLEK := 1
calistir_html264: private export KEMGU_HIZLANDIRICI := tcg
calistir_html264: calistir_kem_os_arm $(BUILD)/codegen$(EXE) $(BUILD)/kdl_runtime.o $(BUILD)/kdl_runtime_mmio.o \
        $(wildcard tests/html264/* belgeler/kitaplik/*.html test/kullanici/tarayici/*.kem) \
        test/kullanici/masaustu.kem tests/masa261/masa.py tests/masa254/gunluk.py tests/masa218/olc.py tests/qemu/cizim135.kem.in
	@timeout 240 $(D102_ARM) tests/html264/calistir.py
else
calistir_html264:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
