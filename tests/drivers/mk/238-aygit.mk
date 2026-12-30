ifndef AYGIT238_DAHIL
AYGIT238_DAHIL := 1
.PHONY: calistir_aygit238
calistir_usb_yuk: calistir_aygit238
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_aygit238: $(BUILD)/kemgu$(EXE) $(BUILD)/codegen$(EXE) $(BUILD)/kdl_runtime.o $(BUILD)/kdl_runtime_mmio.o \
        $(addprefix $(BUILD)/bm_x86_,start.o kesme.o gorev.o uart.o yazdir.o panik.o) \
        $(wildcard tests/aygit238/*) tests/cekirdek207/say207.c
	@bash otomasyon/chatgpt/dogrula.sh tests/aygit238/sinir_test.kem
	@python3 -B -u -X utf8 tools/kapi/konak.py yalniz:x86_64 tests/qemu -- tests/aygit238/kapi.py
else
calistir_aygit238:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
