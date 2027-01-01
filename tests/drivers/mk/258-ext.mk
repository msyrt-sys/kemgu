ifndef EXT258_DAHIL
EXT258_DAHIL := 1
.PHONY: calistir_ext258
calistir_dalga35_arm_parite: calistir_ext258
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_ext258: $(BUILD)/kemgu$(EXE) $(BUILD)/bm_a64_start.o $(BUILD)/bm_a64_mmu.o \
        $(wildcard tests/ext258/* tests/fs251/*) tests/cekirdek207/say207.c tests/aygit238/olc.py
	@timeout 300 python3 -B -u -X utf8 tools/kapi/konak.py yalniz:aarch64 tests/qemu -- tests/ext258/kapi.py
else
calistir_ext258:
	+$(MAKE) -f Makefile -f tests/drivers/mk/258-ext.mk $@
endif
endif
