ifndef AYGIT247_DAHIL
AYGIT247_DAHIL := 1
.PHONY: calistir_aygit247
calistir_usb_yuk: calistir_aygit247
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_aygit247: $(BUILD)/kemgu$(EXE) $(BUILD)/codegen$(EXE) $(BUILD)/kdl_runtime.o $(BUILD)/kdl_runtime_mmio.o \
        $(addprefix $(BUILD)/bm_x86_,start.o kesme.o gorev.o uart.o yazdir.o panik.o) \
        $(wildcard tests/aygit247/* tests/aygit238/*) drivers/virtio/blk_toplu.kem.in tests/cekirdek207/say207.c
	@timeout 300 python3 -B -u -X utf8 tools/kapi/konak.py yalniz:x86_64 tests/qemu -- tests/aygit247/dene.py
else
calistir_aygit247:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
