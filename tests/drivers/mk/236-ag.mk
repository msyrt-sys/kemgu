ifndef AG236_DAHIL
AG236_DAHIL := 1
.PHONY: calistir_ag236
calistir_dalga35_arm_parite: calistir_ag236
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_ag236: private export KEMGU_ELF_ONBELLEK := 1
calistir_ag236: $(X86_KAHIN_ON) $(BUILD)/codegen$(EXE) $(BUILD)/kdl_runtime.o $(BUILD)/kdl_runtime_mmio.o \
        $(wildcard tests/ag236/*) tests/ag230/aktar230.py tests/aktarim213/olc213.py tests/ag196/boz.py \
        tests/onbellek197/imaj197.py tests/qemu/say115.c tests/qemu/yas115.py tests/cekirdek207/say207.c
	@$(D102_KONAK) yalniz:x86_64 $(D102_YOLLAR) -- tests/ag236/kapi.py
else
calistir_ag236:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
