ifndef HTTP249_DAHIL
HTTP249_DAHIL := 1
.PHONY: calistir_http249
calistir_dalga35_arm_parite: calistir_http249
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_http249: private export KEMGU_ELF_ONBELLEK := 1
calistir_http249: $(X86_KAHIN_ON) $(BUILD)/kdl_runtime.o $(BUILD)/kdl_runtime_mmio.o \
        $(wildcard tests/http249/*) drivers/ag/http.kem test/kullanici/sunucu.kem \
        tests/ag196/boz.py tests/onbellek197/imaj197.py tests/qemu/say115.c \
        tests/qemu/yas115.py tests/cekirdek207/olc207.py
	@$(D102_KONAK) yalniz:x86_64 $(D102_YOLLAR) -- tests/http249/kapi.py
else
calistir_http249:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
